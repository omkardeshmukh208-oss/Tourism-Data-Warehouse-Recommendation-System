"""ETL pipeline for loading tourism CSV data into the MySQL star schema."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from database.mysql_connection import get_connection  # noqa: E402


DATASET_PATH = PROJECT_ROOT / "dataset" / "tourism_data.csv"
DESTINATION_STATES = {
    "Goa": "Goa",
    "Manali": "Himachal Pradesh",
    "Shimla": "Himachal Pradesh",
    "Jaipur": "Rajasthan",
    "Kashmir": "Jammu and Kashmir",
    "Mumbai": "Maharashtra",
    "Kerala": "Kerala",
    "Ooty": "Tamil Nadu",
    "Darjeeling": "West Bengal",
    "Agra": "Uttar Pradesh",
}


def load_csv(csv_path: Path = DATASET_PATH) -> pd.DataFrame:
    """Read the tourism CSV and return a DataFrame."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")
    return pd.read_csv(csv_path)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean missing values, types, duplicate rows, and invalid values."""
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()

    text_columns = [
        "tourist_id",
        "tourist_name",
        "gender",
        "city",
        "state",
        "country",
        "season",
        "travel_type",
        "destination",
    ]
    for column in text_columns:
        cleaned[column] = cleaned[column].fillna("Unknown").astype(str).str.strip()

    numeric_defaults = {
        "age": cleaned["age"].median(),
        "budget": cleaned["budget"].median(),
        "hotel_rating": cleaned["hotel_rating"].median(),
        "days_spent": cleaned["days_spent"].median(),
        "trip_rating": cleaned["trip_rating"].median(),
    }
    for column, default in numeric_defaults.items():
        cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce").fillna(default)

    cleaned["age"] = cleaned["age"].clip(1, 100).astype(int)
    cleaned["budget"] = cleaned["budget"].clip(lower=0).round(2)
    cleaned["hotel_rating"] = cleaned["hotel_rating"].clip(1, 5).round(1)
    cleaned["days_spent"] = cleaned["days_spent"].clip(1, 60).astype(int)
    cleaned["trip_rating"] = cleaned["trip_rating"].clip(1, 5).round(1)
    cleaned["travel_date"] = pd.to_datetime(cleaned["travel_date"], errors="coerce")
    cleaned["travel_date"] = cleaned["travel_date"].fillna(cleaned["travel_date"].median())

    return cleaned


def run_sql_script(schema_path: Path = PROJECT_ROOT / "database" / "schema.sql") -> None:
    """Execute schema.sql to create the tourism_dw database and tables."""
    connection = get_connection(database=None)
    cursor = connection.cursor()
    try:
        sql_script = schema_path.read_text(encoding="utf-8")
        for statement in [part.strip() for part in sql_script.split(";") if part.strip()]:
            executable_lines = [
                line for line in statement.splitlines() if line.strip() and not line.strip().startswith("--")
            ]
            executable_sql = "\n".join(executable_lines).strip()
            if not executable_sql or executable_sql.upper().startswith("SELECT"):
                continue
            cursor.execute(executable_sql)
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def insert_dimensions(cursor, df: pd.DataFrame) -> None:
    """Load dimension records using idempotent inserts."""
    tourist_rows = (
        df[["tourist_id", "tourist_name", "age", "gender", "city", "state", "country"]]
        .drop_duplicates("tourist_id")
        .itertuples(index=False, name=None)
    )
    cursor.executemany(
        """
        INSERT INTO DimTourist (tourist_id, tourist_name, age, gender, city, state, country)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            tourist_name = VALUES(tourist_name),
            age = VALUES(age),
            gender = VALUES(gender),
            city = VALUES(city),
            state = VALUES(state),
            country = VALUES(country)
        """,
        list(tourist_rows),
    )

    location_rows = [
        (destination, DESTINATION_STATES.get(destination, "India"), "India")
        for destination in sorted(df["destination"].unique())
    ]
    cursor.executemany(
        """
        INSERT INTO DimLocation (destination, destination_state, destination_country)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
            destination_state = VALUES(destination_state),
            destination_country = VALUES(destination_country)
        """,
        location_rows,
    )

    cursor.executemany(
        "INSERT IGNORE INTO DimSeason (season_name) VALUES (%s)",
        [(season,) for season in sorted(df["season"].unique())],
    )
    cursor.executemany(
        "INSERT IGNORE INTO DimTravelType (travel_type_name) VALUES (%s)",
        [(travel_type,) for travel_type in sorted(df["travel_type"].unique())],
    )

    unique_dates = pd.to_datetime(df["travel_date"]).drop_duplicates().sort_values()
    time_rows = [
        (
            travel_date.date(),
            int(travel_date.day),
            int(travel_date.month),
            travel_date.strftime("%B"),
            int((travel_date.month - 1) // 3 + 1),
            int(travel_date.year),
        )
        for travel_date in unique_dates
    ]
    cursor.executemany(
        """
        INSERT IGNORE INTO DimTime
        (full_date, day_number, month_number, month_name, quarter_number, year_number)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        time_rows,
    )


def fetch_key_maps(cursor) -> dict[str, dict[object, int]]:
    """Fetch warehouse surrogate keys for fact-table loading."""
    maps: dict[str, dict[object, int]] = {}

    cursor.execute("SELECT tourist_id, tourist_key FROM DimTourist")
    maps["tourists"] = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT destination, location_key FROM DimLocation")
    maps["locations"] = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT season_name, season_key FROM DimSeason")
    maps["seasons"] = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT travel_type_name, travel_type_key FROM DimTravelType")
    maps["travel_types"] = {row[0]: row[1] for row in cursor.fetchall()}

    cursor.execute("SELECT full_date, time_key FROM DimTime")
    maps["times"] = {row[0]: row[1] for row in cursor.fetchall()}

    return maps


def insert_facts(cursor, df: pd.DataFrame, key_maps: dict[str, dict[object, int]]) -> None:
    """Load visit measures into the fact table."""
    fact_rows = []
    for row in df.itertuples(index=False):
        travel_date = pd.Timestamp(row.travel_date).date()
        fact_rows.append(
            (
                key_maps["tourists"][row.tourist_id],
                key_maps["locations"][row.destination],
                key_maps["seasons"][row.season],
                key_maps["travel_types"][row.travel_type],
                key_maps["times"][travel_date],
                float(row.budget),
                float(row.hotel_rating),
                int(row.days_spent),
                float(row.trip_rating),
            )
        )

    cursor.execute("TRUNCATE TABLE FactTouristVisits")
    cursor.executemany(
        """
        INSERT INTO FactTouristVisits
        (tourist_key, location_key, season_key, travel_type_key, time_key,
         budget, hotel_rating, days_spent, trip_rating)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        fact_rows,
    )


def load_to_mysql(df: pd.DataFrame) -> None:
    """Load cleaned tourism data into MySQL warehouse tables."""
    connection = get_connection(database="tourism_dw")
    cursor = connection.cursor()
    try:
        insert_dimensions(cursor, df)
        connection.commit()
        key_maps = fetch_key_maps(cursor)
        insert_facts(cursor, df, key_maps)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def run_etl(recreate_schema: bool = False) -> pd.DataFrame:
    """Run the full extract, transform, and load workflow."""
    df = clean_data(load_csv())
    if recreate_schema:
        run_sql_script()
    load_to_mysql(df)
    return df


if __name__ == "__main__":
    try:
        loaded_df = run_etl(recreate_schema=True)
        print(f"ETL completed successfully. Loaded {len(loaded_df)} rows.")
    except Exception as exc:
        print(f"ETL failed: {exc}")
        raise

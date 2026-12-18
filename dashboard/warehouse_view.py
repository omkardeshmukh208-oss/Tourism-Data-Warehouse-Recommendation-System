"""Data warehouse documentation page for the Streamlit dashboard."""

from __future__ import annotations

import pandas as pd
import streamlit as st


OLAP_QUERIES = {
    "Top destinations by visit count": """
SELECT dl.destination, COUNT(*) AS total_visits, ROUND(AVG(f.trip_rating), 2) AS avg_rating
FROM FactTouristVisits f
JOIN DimLocation dl ON f.location_key = dl.location_key
GROUP BY dl.destination
ORDER BY total_visits DESC;
""",
    "Seasonal budget trend": """
SELECT ds.season_name, COUNT(*) AS visits, ROUND(AVG(f.budget), 2) AS avg_budget
FROM FactTouristVisits f
JOIN DimSeason ds ON f.season_key = ds.season_key
GROUP BY ds.season_name
ORDER BY visits DESC;
""",
    "Yearly destination performance": """
SELECT dt.year_number, dl.destination, COUNT(*) AS visits, ROUND(AVG(f.trip_rating), 2) AS avg_rating
FROM FactTouristVisits f
JOIN DimTime dt ON f.time_key = dt.time_key
JOIN DimLocation dl ON f.location_key = dl.location_key
GROUP BY dt.year_number, dl.destination
ORDER BY dt.year_number, visits DESC;
""",
}


def render(df: pd.DataFrame) -> None:
    """Render star schema explanation, tables, and OLAP examples."""
    st.subheader("Data Warehouse")
    st.markdown(
        """
The warehouse uses a star schema. `FactTouristVisits` stores measurable trip events, while
dimension tables provide descriptive context for tourists, destinations, seasons, travel types,
and dates.
"""
    )

    fact_columns = [
        "visit_key",
        "tourist_key",
        "location_key",
        "season_key",
        "travel_type_key",
        "time_key",
        "budget",
        "hotel_rating",
        "days_spent",
        "trip_rating",
    ]
    dimension_tables = {
        "DimTourist": ["tourist_key", "tourist_id", "tourist_name", "age", "gender", "city", "state", "country"],
        "DimLocation": ["location_key", "destination", "destination_state", "destination_country"],
        "DimSeason": ["season_key", "season_name"],
        "DimTravelType": ["travel_type_key", "travel_type_name"],
        "DimTime": ["time_key", "full_date", "day_number", "month_number", "month_name", "quarter_number", "year_number"],
    }

    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown("#### Fact Table")
        st.dataframe(pd.DataFrame({"FactTouristVisits": fact_columns}), use_container_width=True, hide_index=True)

    with col2:
        st.markdown("#### Dimension Tables")
        for table_name, columns in dimension_tables.items():
            with st.expander(table_name, expanded=table_name in ("DimTourist", "DimLocation")):
                st.write(", ".join(columns))

    st.markdown("#### Relationship Summary")
    st.table(
        pd.DataFrame(
            [
                ["FactTouristVisits.tourist_key", "DimTourist.tourist_key"],
                ["FactTouristVisits.location_key", "DimLocation.location_key"],
                ["FactTouristVisits.season_key", "DimSeason.season_key"],
                ["FactTouristVisits.travel_type_key", "DimTravelType.travel_type_key"],
                ["FactTouristVisits.time_key", "DimTime.time_key"],
            ],
            columns=["Foreign key", "Referenced primary key"],
        )
    )

    st.markdown("#### OLAP Query Examples")
    for title, query in OLAP_QUERIES.items():
        with st.expander(title):
            st.code(query.strip(), language="sql")

    st.markdown("#### Current Dataset Preview")
    st.dataframe(df.head(20), use_container_width=True, hide_index=True)

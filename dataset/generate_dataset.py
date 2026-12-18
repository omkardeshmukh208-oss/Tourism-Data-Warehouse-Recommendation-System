"""Generate a reproducible synthetic tourism dataset.

The generated CSV is intentionally rich enough for dashboard analytics,
Apriori destination-pattern mining, and collaborative filtering.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path


OUTPUT_FILE = Path(__file__).resolve().parent / "tourism_data.csv"
RANDOM_SEED = 42
TOTAL_RECORDS = 2400
TOTAL_TOURISTS = 480

DESTINATIONS = {
    "Goa": {"state": "Goa", "base_budget": 28000, "types": ["Beach", "Adventure", "Leisure"]},
    "Manali": {"state": "Himachal Pradesh", "base_budget": 24000, "types": ["Adventure", "Nature", "Family"]},
    "Shimla": {"state": "Himachal Pradesh", "base_budget": 22000, "types": ["Nature", "Family", "Leisure"]},
    "Jaipur": {"state": "Rajasthan", "base_budget": 21000, "types": ["Heritage", "Family", "Cultural"]},
    "Kashmir": {"state": "Jammu and Kashmir", "base_budget": 36000, "types": ["Nature", "Honeymoon", "Adventure"]},
    "Mumbai": {"state": "Maharashtra", "base_budget": 26000, "types": ["Business", "Leisure", "Cultural"]},
    "Kerala": {"state": "Kerala", "base_budget": 33000, "types": ["Nature", "Honeymoon", "Leisure"]},
    "Ooty": {"state": "Tamil Nadu", "base_budget": 23000, "types": ["Nature", "Family", "Leisure"]},
    "Darjeeling": {"state": "West Bengal", "base_budget": 25000, "types": ["Nature", "Family", "Adventure"]},
    "Agra": {"state": "Uttar Pradesh", "base_budget": 18000, "types": ["Heritage", "Cultural", "Family"]},
}

POPULAR_PATHS = [
    ["Goa", "Kerala", "Mumbai"],
    ["Manali", "Shimla", "Kashmir"],
    ["Jaipur", "Agra", "Mumbai"],
    ["Ooty", "Kerala", "Darjeeling"],
    ["Kashmir", "Manali", "Darjeeling"],
]

FIRST_NAMES = [
    "Aarav",
    "Vivaan",
    "Aditya",
    "Vihaan",
    "Arjun",
    "Sai",
    "Ishaan",
    "Ananya",
    "Diya",
    "Ira",
    "Aadhya",
    "Myra",
    "Saanvi",
    "Kiara",
    "Riya",
    "Kabir",
    "Neha",
    "Rahul",
    "Priya",
    "Karan",
]

LAST_NAMES = [
    "Sharma",
    "Patel",
    "Verma",
    "Gupta",
    "Iyer",
    "Reddy",
    "Nair",
    "Mehta",
    "Deshmukh",
    "Kapoor",
    "Chatterjee",
    "Khan",
]

HOME_LOCATIONS = [
    ("Pune", "Maharashtra", "India"),
    ("Mumbai", "Maharashtra", "India"),
    ("Bengaluru", "Karnataka", "India"),
    ("Delhi", "Delhi", "India"),
    ("Ahmedabad", "Gujarat", "India"),
    ("Chennai", "Tamil Nadu", "India"),
    ("Hyderabad", "Telangana", "India"),
    ("Kolkata", "West Bengal", "India"),
    ("Jaipur", "Rajasthan", "India"),
    ("Lucknow", "Uttar Pradesh", "India"),
    ("Kochi", "Kerala", "India"),
    ("Indore", "Madhya Pradesh", "India"),
]

SEASONS = ["Winter", "Summer", "Monsoon", "Spring", "Autumn"]
GENDERS = ["Male", "Female", "Other"]
TRAVEL_TYPES = ["Family", "Adventure", "Honeymoon", "Business", "Leisure", "Heritage", "Nature", "Cultural", "Beach"]


def season_for_month(month: int) -> str:
    """Map calendar months into simple Indian tourism seasons."""
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4):
        return "Spring"
    if month in (5, 6):
        return "Summer"
    if month in (7, 8, 9):
        return "Monsoon"
    return "Autumn"


def clamp(value: float, minimum: float, maximum: float) -> float:
    """Keep generated numeric values within realistic bounds."""
    return max(minimum, min(maximum, value))


def build_tourists() -> list[dict[str, object]]:
    """Create stable tourist profiles that can appear in multiple trips."""
    tourists: list[dict[str, object]] = []
    for tourist_number in range(1, TOTAL_TOURISTS + 1):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        city, state, country = random.choice(HOME_LOCATIONS)
        tourists.append(
            {
                "tourist_id": f"T{tourist_number:04d}",
                "tourist_name": f"{first} {last}",
                "age": random.randint(18, 68),
                "gender": random.choices(GENDERS, weights=[48, 48, 4], k=1)[0],
                "city": city,
                "state": state,
                "country": country,
                "preferred_path": random.choice(POPULAR_PATHS),
                "preferred_type": random.choice(TRAVEL_TYPES),
            }
        )
    return tourists


def choose_destination(tourist: dict[str, object], travel_type: str) -> str:
    """Select a destination with enough correlation for mining algorithms."""
    if random.random() < 0.62:
        return random.choice(tourist["preferred_path"])  # type: ignore[arg-type]

    matching_destinations = [
        destination
        for destination, profile in DESTINATIONS.items()
        if travel_type in profile["types"]
    ]
    if matching_destinations and random.random() < 0.8:
        return random.choice(matching_destinations)

    return random.choice(list(DESTINATIONS))


def generate_rows() -> list[dict[str, object]]:
    """Generate the full tourism dataset as a list of dictionaries."""
    random.seed(RANDOM_SEED)
    tourists = build_tourists()
    start_date = date(2021, 1, 1)
    end_date = date(2025, 12, 31)
    total_days = (end_date - start_date).days

    rows: list[dict[str, object]] = []
    for _ in range(TOTAL_RECORDS):
        tourist = random.choice(tourists)
        travel_date = start_date + timedelta(days=random.randint(0, total_days))
        season = season_for_month(travel_date.month)

        if random.random() < 0.55:
            travel_type = str(tourist["preferred_type"])
        else:
            travel_type = random.choice(TRAVEL_TYPES)

        destination = choose_destination(tourist, travel_type)
        profile = DESTINATIONS[destination]
        days_spent = random.randint(2, 12)
        hotel_rating = round(clamp(random.gauss(3.9, 0.65), 2.0, 5.0), 1)

        seasonal_multiplier = 1.15 if season in ("Winter", "Summer") else 0.95
        type_multiplier = 1.2 if travel_type in ("Honeymoon", "Business") else 1.0
        budget_noise = random.randint(-4500, 7000)
        budget = int((profile["base_budget"] + days_spent * 1800 + budget_noise) * seasonal_multiplier * type_multiplier)
        budget = max(9000, budget)

        destination_boost = {
            "Goa": 0.15,
            "Kerala": 0.22,
            "Kashmir": 0.20,
            "Jaipur": 0.10,
            "Agra": 0.05,
        }.get(destination, 0.0)
        trip_rating = round(clamp(random.gauss(3.7 + destination_boost, 0.7), 1.0, 5.0), 1)

        rows.append(
            {
                "tourist_id": tourist["tourist_id"],
                "tourist_name": tourist["tourist_name"],
                "age": tourist["age"],
                "gender": tourist["gender"],
                "city": tourist["city"],
                "state": tourist["state"],
                "country": tourist["country"],
                "season": season,
                "travel_type": travel_type,
                "destination": destination,
                "budget": budget,
                "hotel_rating": hotel_rating,
                "travel_date": travel_date.isoformat(),
                "days_spent": days_spent,
                "trip_rating": trip_rating,
            }
        )

    return rows


def main() -> None:
    """Write the generated data to dataset/tourism_data.csv."""
    rows = generate_rows()
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} records at {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

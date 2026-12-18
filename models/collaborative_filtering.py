"""Collaborative filtering recommendation model for tourist destinations."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "dataset" / "tourism_data.csv"
MODEL_DIR = PROJECT_ROOT / "models" / "saved_models"


def load_data(csv_path: Path = DATASET_PATH) -> pd.DataFrame:
    """Load tourism data for collaborative filtering."""
    return pd.read_csv(csv_path)


def create_user_item_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Create a tourist-destination matrix using average trip ratings."""
    matrix = df.pivot_table(
        index="tourist_id",
        columns="destination",
        values="trip_rating",
        aggfunc="mean",
        fill_value=0,
    )
    return matrix


def train_collaborative_model(df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Build and save an item-item cosine similarity matrix."""
    tourism_df = load_data() if df is None else df.copy()
    user_item_matrix = create_user_item_matrix(tourism_df)

    similarity = cosine_similarity(user_item_matrix.T)
    similarity_df = pd.DataFrame(
        similarity,
        index=user_item_matrix.columns,
        columns=user_item_matrix.columns,
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    similarity_df.to_csv(MODEL_DIR / "destination_similarity.csv")
    joblib.dump({"matrix": user_item_matrix, "similarity": similarity_df}, MODEL_DIR / "collaborative_model.pkl")

    return similarity_df


def recommend_similar_destinations(
    destination: str,
    similarity_df: pd.DataFrame | None = None,
    top_n: int = 5,
) -> pd.DataFrame:
    """Return destinations most similar to the selected destination."""
    if similarity_df is None:
        similarity_df = train_collaborative_model()

    if destination not in similarity_df.index:
        return pd.DataFrame(columns=["destination", "similarity_score"])

    scores = similarity_df[destination].drop(labels=[destination]).sort_values(ascending=False)
    result = scores.head(top_n).reset_index()
    result.columns = ["destination", "similarity_score"]
    result["similarity_score"] = result["similarity_score"].round(3)
    return result


def recommend_by_travel_type(df: pd.DataFrame, travel_type: str, top_n: int = 5) -> pd.DataFrame:
    """Recommend highly rated destinations for a selected travel type."""
    subset = df[df["travel_type"] == travel_type].copy()
    if subset.empty:
        return pd.DataFrame(columns=["destination", "average_rating", "visits", "confidence_score"])

    summary = (
        subset.groupby("destination")
        .agg(average_rating=("trip_rating", "mean"), visits=("destination", "size"), average_budget=("budget", "mean"))
        .reset_index()
    )
    max_visits = max(summary["visits"].max(), 1)
    summary["confidence_score"] = ((summary["average_rating"] / 5) * 0.72) + ((summary["visits"] / max_visits) * 0.28)
    summary["average_rating"] = summary["average_rating"].round(2)
    summary["average_budget"] = summary["average_budget"].round(0).astype(int)
    summary["confidence_score"] = summary["confidence_score"].round(3)
    return summary.sort_values(["confidence_score", "average_rating"], ascending=False).head(top_n)


if __name__ == "__main__":
    model = train_collaborative_model()
    print("Collaborative filtering model saved.")
    print(model.round(2))

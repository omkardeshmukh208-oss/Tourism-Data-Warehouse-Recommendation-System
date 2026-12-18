"""Apriori-based destination recommendation model."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "dataset" / "tourism_data.csv"
MODEL_DIR = PROJECT_ROOT / "models" / "saved_models"


def load_data(csv_path: Path = DATASET_PATH) -> pd.DataFrame:
    """Load tourism data for association-rule mining."""
    return pd.read_csv(csv_path)


def build_transactions(df: pd.DataFrame) -> list[list[str]]:
    """Group destinations by tourist to create Apriori transactions."""
    transactions = (
        df.groupby("tourist_id")["destination"]
        .apply(lambda destinations: sorted(set(destinations.dropna().astype(str))))
        .tolist()
    )
    return [items for items in transactions if len(items) >= 2]


def train_apriori_model(
    df: pd.DataFrame | None = None,
    min_support: float = 0.08,
    min_confidence: float = 0.35,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train Apriori itemsets and association rules from tourist trips."""
    tourism_df = load_data() if df is None else df.copy()
    transactions = build_transactions(tourism_df)
    if not transactions:
        return pd.DataFrame(), pd.DataFrame()

    encoder = TransactionEncoder()
    encoded_array = encoder.fit(transactions).transform(transactions)
    basket = pd.DataFrame(encoded_array, columns=encoder.columns_)

    frequent_itemsets = apriori(basket, min_support=min_support, use_colnames=True)
    if frequent_itemsets.empty:
        return frequent_itemsets, pd.DataFrame()

    try:
        rules = association_rules(frequent_itemsets, metric="confidence", min_threshold=min_confidence)
    except TypeError as exc:
        if "num_itemsets" not in str(exc):
            raise
        rules = association_rules(
            frequent_itemsets,
            num_itemsets=len(basket),
            metric="confidence",
            min_threshold=min_confidence,
        )
    if not rules.empty:
        rules = rules.sort_values(["confidence", "lift", "support"], ascending=False).reset_index(drop=True)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    frequent_itemsets.assign(itemsets=frequent_itemsets["itemsets"].astype(str)).to_csv(
        MODEL_DIR / "frequent_itemsets.csv",
        index=False,
    )
    serializable_rules = rules.copy()
    if not serializable_rules.empty:
        serializable_rules["antecedents"] = serializable_rules["antecedents"].apply(lambda items: ", ".join(sorted(items)))
        serializable_rules["consequents"] = serializable_rules["consequents"].apply(lambda items: ", ".join(sorted(items)))
    serializable_rules.to_csv(MODEL_DIR / "association_rules.csv", index=False)

    return frequent_itemsets, rules


def recommend_from_destination(
    destination: str,
    rules: pd.DataFrame | None = None,
    top_n: int = 5,
) -> pd.DataFrame:
    """Recommend destinations frequently visited after the selected destination."""
    if rules is None:
        _, rules = train_apriori_model()

    if rules.empty:
        return pd.DataFrame(columns=["destination", "confidence", "lift", "support"])

    matches = rules[rules["antecedents"].apply(lambda values: destination in values)].copy()
    recommendations: list[dict[str, object]] = []
    for _, rule in matches.iterrows():
        for consequent in sorted(rule["consequents"]):
            if consequent != destination:
                recommendations.append(
                    {
                        "destination": consequent,
                        "confidence": round(float(rule["confidence"]), 3),
                        "lift": round(float(rule["lift"]), 3),
                        "support": round(float(rule["support"]), 3),
                    }
                )

    if not recommendations:
        return pd.DataFrame(columns=["destination", "confidence", "lift", "support"])

    result = pd.DataFrame(recommendations)
    result = (
        result.groupby("destination", as_index=False)
        .agg({"confidence": "max", "lift": "max", "support": "max"})
        .sort_values(["confidence", "lift"], ascending=False)
        .head(top_n)
    )
    return result


if __name__ == "__main__":
    itemsets, generated_rules = train_apriori_model()
    print(f"Frequent itemsets: {len(itemsets)}")
    print(f"Association rules: {len(generated_rules)}")

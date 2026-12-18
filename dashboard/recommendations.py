"""Recommendation page combining Apriori and collaborative filtering."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from models.apriori_model import recommend_from_destination, train_apriori_model  # noqa: E402
from models.collaborative_filtering import (  # noqa: E402
    recommend_by_travel_type,
    recommend_similar_destinations,
    train_collaborative_model,
)


@st.cache_data(show_spinner=False)
def get_apriori_rules(df: pd.DataFrame) -> pd.DataFrame:
    """Cache Apriori rules for the selected dataset."""
    _, rules = train_apriori_model(df)
    return rules


@st.cache_data(show_spinner=False)
def get_similarity_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Cache item similarity scores for collaborative filtering."""
    return train_collaborative_model(df)


def render(df: pd.DataFrame) -> None:
    """Render recommendation controls and results."""
    st.subheader("Recommendation System")

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    mode = st.radio("Recommendation input", ["Destination", "Travel type"], horizontal=True)

    try:
        rules = get_apriori_rules(df)
        similarity_df = get_similarity_matrix(df)
    except Exception as exc:
        st.error(f"Recommendation model could not be trained: {exc}")
        return

    if mode == "Destination":
        destination = st.selectbox("Select destination", sorted(df["destination"].unique()))
        apriori_recs = recommend_from_destination(destination, rules=rules, top_n=5)
        similar_recs = recommend_similar_destinations(destination, similarity_df=similarity_df, top_n=5)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Apriori Association Rules")
            if apriori_recs.empty:
                st.info("No strong association rules found for this destination.")
            else:
                st.dataframe(apriori_recs, use_container_width=True, hide_index=True)

        with col2:
            st.markdown("#### Collaborative Filtering")
            if similar_recs.empty:
                st.info("No similar destinations found.")
            else:
                st.dataframe(similar_recs, use_container_width=True, hide_index=True)

        combined = similar_recs.rename(columns={"similarity_score": "confidence_score"})
        if not combined.empty:
            st.markdown("#### Recommended Tourist Places")
            for row in combined.itertuples(index=False):
                st.progress(float(row.confidence_score), text=f"{row.destination}: {row.confidence_score:.3f}")

    else:
        travel_type = st.selectbox("Select travel type", sorted(df["travel_type"].unique()))
        type_recs = recommend_by_travel_type(df, travel_type=travel_type, top_n=7)
        st.markdown("#### Recommended Tourist Places")
        if type_recs.empty:
            st.info("No recommendations found for this travel type.")
        else:
            st.dataframe(type_recs, use_container_width=True, hide_index=True)
            top_pick = type_recs.iloc[0]
            st.success(
                f"Top recommendation for {travel_type}: {top_pick['destination']} "
                f"with confidence {top_pick['confidence_score']:.3f}."
            )

    with st.expander("View generated association rules"):
        if rules.empty:
            st.write("No rules generated for the current filter selection.")
        else:
            display_rules = rules.copy()
            display_rules["antecedents"] = display_rules["antecedents"].apply(lambda items: ", ".join(sorted(items)))
            display_rules["consequents"] = display_rules["consequents"].apply(lambda items: ", ".join(sorted(items)))
            st.dataframe(
                display_rules[["antecedents", "consequents", "support", "confidence", "lift"]].head(25),
                use_container_width=True,
                hide_index=True,
            )

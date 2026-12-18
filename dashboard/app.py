"""Main Streamlit app for the Tourism Data Warehouse project."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

import analytics  # noqa: E402
import recommendations  # noqa: E402
import reports  # noqa: E402
import theme  # noqa: E402
import warehouse_view  # noqa: E402


DATASET_PATH = PROJECT_ROOT / "dataset" / "tourism_data.csv"


st.set_page_config(
    page_title="Tourism DW & Recommendation Engine",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)


CUSTOM_CSS = f"""
<style>
    .stApp {{
        background: {theme.PALETTE["background"]};
        color: {theme.PALETTE["ink"]};
    }}
    .main .block-container {{
        padding-top: 1.6rem;
        padding-bottom: 2rem;
        max-width: 1240px;
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: {theme.PALETTE["ink"]};
        letter-spacing: 0;
    }}
    .app-title {{
        font-size: 2.1rem;
        font-weight: 800;
        color: {theme.PALETTE["ink"]};
        margin-bottom: 0.15rem;
    }}
    .app-subtitle {{
        color: {theme.PALETTE["muted"]};
        font-size: 1rem;
        margin-bottom: 1rem;
    }}
    div[data-testid="stMetric"] {{
        background: {theme.PALETTE["surface"]};
        border: 1px solid {theme.PALETTE["border"]};
        border-top: 3px solid {theme.PALETTE["primary"]};
        border-radius: 8px;
        padding: 0.9rem 1rem;
        box-shadow: 0 8px 20px rgba(15, 118, 110, 0.08);
    }}
    section[data-testid="stSidebar"] {{
        background: {theme.PALETTE["sidebar"]};
        border-right: 1px solid {theme.PALETTE["border"]};
    }}
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {{
        color: {theme.PALETTE["ink"]};
    }}
    .stButton > button,
    .stDownloadButton > button {{
        border-color: {theme.PALETTE["primary"]};
        color: {theme.PALETTE["primary_dark"]};
        background: {theme.PALETTE["surface"]};
    }}
    .stButton > button:hover,
    .stDownloadButton > button:hover {{
        border-color: {theme.PALETTE["accent"]};
        color: {theme.PALETTE["accent"]};
        background: {theme.PALETTE["accent_soft"]};
    }}
    .insight-box {{
        background: linear-gradient(90deg, {theme.PALETTE["primary_soft"]}, {theme.PALETTE["amber_soft"]});
        border-left: 4px solid {theme.PALETTE["accent"]};
        padding: 0.85rem 1rem;
        border-radius: 6px;
        color: {theme.PALETTE["ink"]};
    }}
    div[data-testid="stAlert"] {{
        border-radius: 8px;
    }}
</style>
"""


@st.cache_data(show_spinner=False)
def load_data() -> pd.DataFrame:
    """Load tourism data with cached parsing for dashboard responsiveness."""
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH, parse_dates=["travel_date"])
    return df


def apply_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Apply global sidebar filters used by every dashboard page."""
    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Home", "Analytics Dashboard", "Recommendation System", "Data Warehouse", "Reports"],
    )
    st.session_state["page"] = page

    st.sidebar.header("Filters")
    seasons = st.sidebar.multiselect("Season", sorted(df["season"].unique()), default=sorted(df["season"].unique()))
    travel_types = st.sidebar.multiselect(
        "Travel type",
        sorted(df["travel_type"].unique()),
        default=sorted(df["travel_type"].unique()),
    )
    destinations = st.sidebar.multiselect(
        "Destination",
        sorted(df["destination"].unique()),
        default=sorted(df["destination"].unique()),
    )
    budget_min = int(df["budget"].min())
    budget_max = int(df["budget"].max())
    selected_budget = st.sidebar.slider("Budget range", budget_min, budget_max, (budget_min, budget_max))

    filtered = df[
        df["season"].isin(seasons)
        & df["travel_type"].isin(travel_types)
        & df["destination"].isin(destinations)
        & df["budget"].between(selected_budget[0], selected_budget[1])
    ].copy()
    return filtered


def metric_row(df: pd.DataFrame) -> None:
    """Display top-level KPI metrics."""
    if df.empty:
        st.warning("No data available for the selected filters.")
        return

    most_visited = df["destination"].mode().iloc[0]
    average_rating = df["trip_rating"].mean()
    average_budget = df["budget"].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total tourists", f"{df['tourist_id'].nunique():,}")
    col2.metric("Total visits", f"{len(df):,}")
    col3.metric("Most visited", most_visited)
    col4.metric("Avg rating", f"{average_rating:.2f}/5")

    st.caption(f"Average budget in current view: Rs. {average_budget:,.0f}")


def render_home(df: pd.DataFrame) -> None:
    """Render the home page with overview and quick KPIs."""
    st.markdown('<div class="app-title">Tourism Data Warehouse and Recommendation Engine</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="app-subtitle">A Python, MySQL, Streamlit, and data mining project for tourism analytics.</div>',
        unsafe_allow_html=True,
    )
    metric_row(df)

    if df.empty:
        return

    st.markdown("### Project Overview")
    st.markdown(
        """
This system stores tourism visit records in a star-schema warehouse and applies two data mining
methods: Apriori association rules for destination combinations and collaborative filtering for
similar-destination recommendations.
"""
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### High-Value Insights")
        top_destination = df["destination"].value_counts().idxmax()
        best_rated = df.groupby("destination")["trip_rating"].mean().idxmax()
        busiest_season = df["season"].value_counts().idxmax()
        st.markdown(
            f"""
<div class="insight-box">
Top traffic destination is <b>{top_destination}</b>. The best-rated destination is
<b>{best_rated}</b>, while <b>{busiest_season}</b> currently has the highest seasonal demand.
</div>
""",
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown("### Dataset Snapshot")
        st.dataframe(df.head(8), use_container_width=True, hide_index=True)


def main() -> None:
    """Route pages and handle top-level dashboard errors."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    try:
        df = load_data()
    except Exception as exc:
        st.error(f"Unable to load dataset: {exc}")
        return

    filtered_df = apply_sidebar_filters(df)
    page = st.session_state.get("page", "Home")

    if page == "Home":
        render_home(filtered_df)
    elif page == "Analytics Dashboard":
        analytics.render(filtered_df)
    elif page == "Recommendation System":
        recommendations.render(filtered_df)
    elif page == "Data Warehouse":
        warehouse_view.render(filtered_df)
    elif page == "Reports":
        reports.render(filtered_df)


if __name__ == "__main__":
    main()

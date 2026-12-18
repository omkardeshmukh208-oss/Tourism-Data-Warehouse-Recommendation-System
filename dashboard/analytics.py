"""Analytics page for the Tourism Data Warehouse dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

import theme


def render(df: pd.DataFrame) -> None:
    """Render analytics charts and filter-aware insights."""
    st.subheader("Analytics Dashboard")

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    left, right = st.columns(2)

    top_destinations = df["destination"].value_counts().reset_index()
    top_destinations.columns = ["destination", "visits"]
    with left:
        fig = px.bar(
            top_destinations.head(10),
            x="destination",
            y="visits",
            color="visits",
            color_continuous_scale=theme.CONTINUOUS_SCALE,
            title="Top Tourist Destinations",
        )
        theme.apply_chart_theme(fig, height=420, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    travel_type_counts = df["travel_type"].value_counts().reset_index()
    travel_type_counts.columns = ["travel_type", "visits"]
    with right:
        fig = px.pie(
            travel_type_counts,
            names="travel_type",
            values="visits",
            hole=0.45,
            color_discrete_sequence=theme.COLOR_SEQUENCE,
            title="Travel Type Share",
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        theme.apply_chart_theme(fig, height=420)
        st.plotly_chart(fig, use_container_width=True)

    trend_df = (
        df.assign(month=pd.to_datetime(df["travel_date"]).dt.to_period("M").astype(str))
        .groupby("month")
        .size()
        .reset_index(name="visits")
    )
    fig = px.line(trend_df, x="month", y="visits", markers=True, title="Monthly Visit Trend")
    fig.update_traces(line_color=theme.PALETTE["accent"], marker={"color": theme.PALETTE["primary"], "size": 8})
    theme.apply_chart_theme(fig, height=390)
    st.plotly_chart(fig, use_container_width=True)

    budget_df = (
        df.groupby("destination")
        .agg(average_budget=("budget", "mean"), average_rating=("trip_rating", "mean"))
        .reset_index()
        .sort_values("average_budget", ascending=False)
    )
    fig = px.scatter(
        budget_df,
        x="average_budget",
        y="average_rating",
        size="average_budget",
        color="destination",
        color_discrete_sequence=theme.COLOR_SEQUENCE,
        hover_name="destination",
        title="Budget vs Rating by Destination",
    )
    theme.apply_chart_theme(fig, height=420)
    st.plotly_chart(fig, use_container_width=True)

    heatmap_data = df.pivot_table(
        index="season",
        columns="destination",
        values="trip_rating",
        aggfunc="mean",
    ).round(2)
    fig = px.imshow(
        heatmap_data,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=theme.HEATMAP_SCALE,
        title="Average Rating Heatmap by Season and Destination",
    )
    theme.apply_chart_theme(fig, height=430)
    st.plotly_chart(fig, use_container_width=True)

    rating_counts = df["trip_rating"].round(0).astype(int).value_counts().sort_index().reset_index()
    rating_counts.columns = ["rating", "count"]
    fig = px.bar(rating_counts, x="rating", y="count", title="Trip Rating Distribution")
    fig.update_traces(marker_color=theme.PALETTE["amber"])
    theme.apply_chart_theme(fig, height=360)
    st.plotly_chart(fig, use_container_width=True)

    best_destination = top_destinations.iloc[0]["destination"]
    best_season = df["season"].value_counts().idxmax()
    avg_budget = df["budget"].mean()
    st.markdown("### Insights")
    st.info(
        f"{best_destination} leads the filtered visits, {best_season} is the busiest season, "
        f"and the average trip budget is Rs. {avg_budget:,.0f}."
    )

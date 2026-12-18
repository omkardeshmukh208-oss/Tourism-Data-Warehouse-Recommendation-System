"""Reports page with downloadable summaries and insights."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

import theme


def csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert a DataFrame into UTF-8 CSV bytes for downloads."""
    return df.to_csv(index=False).encode("utf-8")


def render(df: pd.DataFrame) -> None:
    """Render downloadable reports and summary charts."""
    st.subheader("Reports")

    if df.empty:
        st.warning("No records match the selected filters.")
        return

    destination_report = (
        df.groupby("destination")
        .agg(
            visits=("destination", "size"),
            unique_tourists=("tourist_id", "nunique"),
            average_budget=("budget", "mean"),
            average_rating=("trip_rating", "mean"),
            average_days=("days_spent", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("visits", ascending=False)
    )

    season_report = (
        df.groupby("season")
        .agg(visits=("season", "size"), average_budget=("budget", "mean"), average_rating=("trip_rating", "mean"))
        .round(2)
        .reset_index()
        .sort_values("visits", ascending=False)
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button("Download filtered data", csv_bytes(df), "filtered_tourism_data.csv", "text/csv")
    with col2:
        st.download_button(
            "Download destination report",
            csv_bytes(destination_report),
            "destination_report.csv",
            "text/csv",
        )
    with col3:
        st.download_button("Download season report", csv_bytes(season_report), "season_report.csv", "text/csv")

    st.markdown("#### Destination Report")
    st.dataframe(destination_report, use_container_width=True, hide_index=True)

    fig = px.bar(
        destination_report,
        x="destination",
        y="average_budget",
        color="average_rating",
        color_continuous_scale=theme.CONTINUOUS_SCALE,
        title="Average Budget and Rating by Destination",
    )
    theme.apply_chart_theme(fig, height=420)
    st.plotly_chart(fig, use_container_width=True)

    fig = px.line(
        season_report,
        x="season",
        y="visits",
        markers=True,
        title="Seasonal Visit Report",
    )
    fig.update_traces(line_color=theme.PALETTE["primary"], marker={"color": theme.PALETTE["accent"], "size": 8})
    theme.apply_chart_theme(fig, height=360)
    st.plotly_chart(fig, use_container_width=True)

    top_destination = destination_report.iloc[0]
    highest_rating = destination_report.sort_values("average_rating", ascending=False).iloc[0]
    best_value = destination_report.assign(value_score=destination_report["average_rating"] / destination_report["average_budget"])
    best_value_row = best_value.sort_values("value_score", ascending=False).iloc[0]

    st.markdown("#### Insights")
    st.write(
        f"- Highest visit volume: {top_destination['destination']} with {int(top_destination['visits'])} visits."
    )
    st.write(
        f"- Highest average rating: {highest_rating['destination']} at {highest_rating['average_rating']:.2f}."
    )
    st.write(
        f"- Best rating-to-budget value: {best_value_row['destination']} based on the filtered records."
    )

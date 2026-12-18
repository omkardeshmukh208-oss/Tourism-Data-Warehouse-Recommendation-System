"""Shared color palette and chart styling for the dashboard."""

from __future__ import annotations

import plotly.graph_objects as go


PALETTE = {
    "background": "#F8FAF7",
    "surface": "#FFFFFF",
    "sidebar": "#EEF5F2",
    "ink": "#17212B",
    "muted": "#596774",
    "border": "#D7E2DE",
    "primary": "#0F766E",
    "primary_dark": "#115E59",
    "primary_soft": "#DFF3EF",
    "accent": "#E05B39",
    "accent_soft": "#FCE8E1",
    "amber": "#D89B22",
    "amber_soft": "#FFF4D6",
    "sky": "#2F80ED",
}

COLOR_SEQUENCE = [
    PALETTE["primary"],
    PALETTE["accent"],
    PALETTE["amber"],
    PALETTE["sky"],
    "#7C3AED",
    "#16A34A",
    "#DB2777",
    "#64748B",
    "#DC2626",
    "#0891B2",
]

CONTINUOUS_SCALE = [
    [0.0, PALETTE["amber_soft"]],
    [0.35, PALETTE["amber"]],
    [0.72, PALETTE["primary"]],
    [1.0, PALETTE["sky"]],
]

HEATMAP_SCALE = [
    [0.0, "#FFF7E8"],
    [0.32, "#F6C85F"],
    [0.66, "#4CA3A3"],
    [1.0, "#176B87"],
]


def apply_chart_theme(fig: go.Figure, height: int, showlegend: bool | None = None) -> go.Figure:
    """Apply the dashboard palette to Plotly charts."""
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor=PALETTE["surface"],
        plot_bgcolor=PALETTE["background"],
        colorway=COLOR_SEQUENCE,
        font={"color": PALETTE["ink"], "family": "Arial, sans-serif"},
        title={"font": {"color": PALETTE["ink"], "size": 18}},
        margin={"l": 24, "r": 24, "t": 58, "b": 34},
        legend={"bgcolor": "rgba(255,255,255,0)", "font": {"color": PALETTE["muted"]}},
    )
    fig.update_xaxes(gridcolor=PALETTE["border"], zerolinecolor=PALETTE["border"], title_font_color=PALETTE["muted"])
    fig.update_yaxes(gridcolor=PALETTE["border"], zerolinecolor=PALETTE["border"], title_font_color=PALETTE["muted"])
    if showlegend is not None:
        fig.update_layout(showlegend=showlegend)
    return fig

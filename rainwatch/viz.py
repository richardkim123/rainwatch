"""Plotly figure builders for the dashboard."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from rainwatch.theme import (
    PLOT_GRID,
    PLOTLY_TEMPLATE,
    PLOT_PAPER,
    TEXT_PRIMARY,
    TRACE_GOLD,
    TRACE_MINT,
    TRACE_PINK,
    TRACE_REF,
    TRACE_SKY,
    TRACE_SLATE,
    TRACE_VIOLET,
)


def theme_layout(fig: go.Figure, height: int | None = 420) -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor=PLOT_PAPER,
        plot_bgcolor=PLOT_PAPER,
        font=dict(family="Outfit, system-ui, sans-serif", size=13, color="#cbd5e1"),
        margin=dict(l=48, r=24, t=48, b=48),
        hovermode="closest",
        height=height,
        title_font_color=TEXT_PRIMARY,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#cbd5e1", size=12),
        ),
    )
    fig.update_xaxes(
        gridcolor=PLOT_GRID,
        zerolinecolor=PLOT_GRID,
        linecolor=PLOT_GRID,
    )
    fig.update_yaxes(
        gridcolor=PLOT_GRID,
        zerolinecolor=PLOT_GRID,
        linecolor=PLOT_GRID,
    )
    return fig


def fig_roc(metrics: dict[str, Any]) -> go.Figure | None:
    roc = metrics.get("roc") or {}
    fpr, tpr = roc.get("fpr"), roc.get("tpr")
    if not fpr or not tpr:
        return None
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=fpr,
            y=tpr,
            mode="lines",
            name="Model",
            line=dict(width=2.5, color=TRACE_SKY),
            fill="tozeroy",
            fillcolor="rgba(56, 189, 248, 0.2)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="No skill",
            line=dict(dash="dash", color=TRACE_REF),
        )
    )
    fig.update_xaxes(title_text="False positive rate", range=[0, 1], constrain="domain")
    fig.update_yaxes(title_text="True positive rate", range=[0, 1])
    fig.update_layout(title="Ranking quality (ROC curve)")
    return theme_layout(fig)


def fig_pr(metrics: dict[str, Any]) -> go.Figure | None:
    pr = metrics.get("pr") or {}
    prec, rec = pr.get("precision"), pr.get("recall")
    if not prec or not rec:
        return None
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=rec,
            y=prec,
            mode="lines",
            name="Model",
            line=dict(width=2.5, color=TRACE_MINT),
        )
    )
    fig.update_xaxes(title_text="Recall (capture rainy days)", range=[0, 1])
    fig.update_yaxes(title_text="Precision (when it predicts rain)", range=[0, 1])
    fig.update_layout(title="Precision vs recall (rain is the “positive” class)")
    return theme_layout(fig)


def fig_calibration(metrics: dict[str, Any]) -> go.Figure | None:
    cal = metrics.get("calibration") or {}
    mx = cal.get("mean_predicted_value") or []
    my = cal.get("fraction_of_positives") or []
    if not mx or not my:
        return None
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=mx,
            y=my,
            mode="lines+markers",
            name="Model bins",
            line=dict(width=2.5, color=TRACE_VIOLET),
            marker=dict(size=9, color="#e9d5ff"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[0, 1],
            y=[0, 1],
            mode="lines",
            name="Perfect calibration",
            line=dict(dash="dash", color=TRACE_REF),
        )
    )
    fig.update_xaxes(title_text="Mean predicted chance of rain (within bin)")
    fig.update_yaxes(title_text="Actual fraction of rainy days (within bin)")
    fig.update_layout(title="Are the percentages trustworthy? (calibration)")
    return theme_layout(fig)


def fig_feature_importance(metrics: dict[str, Any]) -> go.Figure | None:
    rows = metrics.get("feature_importance")
    if not rows:
        return None
    labels = [r["label"] for r in rows][::-1]
    vals = [r["importance"] for r in rows][::-1]
    fig = go.Figure(
        go.Bar(
            x=vals,
            y=labels,
            orientation="h",
            marker_color=TRACE_MINT,
        )
    )
    fig.update_xaxes(title_text="Strength (model-specific scale)")
    fig.update_layout(title="Which inputs matter most?")
    return theme_layout(fig, height=min(520, 48 * len(labels) + 120))


def fig_confusion_counts(tn: int, fp: int, fn: int, tp: int) -> go.Figure:
    z = [[tn, fp], [fn, tp]]
    text = [
        [f"No rain predicted<br>Actual: no ({tn})", f"Rain predicted<br>Actual: no ({fp})"],
        [f"No rain predicted<br>Actual: rain ({fn})", f"Rain predicted<br>Actual: rain ({tp})"],
    ]
    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=["Predict: no rain", "Predict: rain"],
            y=["Actual: no rain", "Actual: rain"],
            colorscale=[
                [0, "#1e293b"],
                [0.45, "#0c4a6e"],
                [0.72, "#0369a1"],
                [1, TRACE_SKY],
            ],
            text=text,
            texttemplate="%{text}",
            textfont=dict(color="#f8fafc", size=11),
            hoverinfo="skip",
            showscale=False,
        )
    )
    fig.update_layout(title="Confusion matrix at chosen threshold")
    return theme_layout(fig, height=360)


def fig_probability_histogram(
    proba: np.ndarray, y_true: np.ndarray, bins: int = 40
) -> go.Figure:
    """Overlaid histograms of predicted probability by actual outcome."""
    p0 = proba[y_true == 0]
    p1 = proba[y_true == 1]
    fig = go.Figure()
    fig.add_trace(
        go.Histogram(
            x=p0,
            nbinsx=bins,
            name="Next day dry",
            marker_color=TRACE_SLATE,
            opacity=0.78,
        )
    )
    fig.add_trace(
        go.Histogram(
            x=p1,
            nbinsx=bins,
            name="Next day rain",
            marker_color=TRACE_SKY,
            opacity=0.72,
        )
    )
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(title_text="Predicted chance of rain tomorrow")
    fig.update_yaxes(title_text="Number of days (holdout)")
    fig.update_layout(title="How predictions spread out on held-out days")
    return theme_layout(fig)


def fig_monthly_rain_rate(test_df: pd.DataFrame, proba: np.ndarray) -> go.Figure:
    """Bar chart: actual rain rate by month on holdout + mean predicted prob."""
    df = test_df[["date", "rain_next_day"]].copy()
    df["p_rain"] = proba
    df["month"] = df["date"].dt.month
    g = df.groupby("month", sort=True).agg(
        rain_rate=("rain_next_day", "mean"),
        mean_p=("p_rain", "mean"),
        n=("rain_next_day", "size"),
    )
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=g.index.astype(str),
            y=g["rain_rate"],
            name="Actual: fraction rainy",
            marker_color=TRACE_SKY,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=g.index.astype(str),
            y=g["mean_p"],
            mode="lines+markers",
            name="Model: avg predicted chance",
            line=dict(color=TRACE_GOLD, width=2.5),
        ),
        secondary_y=True,
    )
    fig.update_xaxes(title_text="Month")
    fig.update_yaxes(title_text="Fraction of days with rain", secondary_y=False, range=[0, 1])
    fig.update_yaxes(title_text="Mean predicted probability", secondary_y=True, range=[0, 1])
    fig.update_layout(title="Seasonality check (holdout months)")
    fig = theme_layout(fig)
    fig.update_yaxes(gridcolor=PLOT_GRID, showgrid=True, secondary_y=True)
    return fig


def fig_precip_explorer(
    raw: pd.DataFrame,
    date_min: pd.Timestamp,
    date_max: pd.Timestamp,
    rolling: int | None,
) -> go.Figure:
    w = raw.loc[(raw["date"] >= date_min) & (raw["date"] <= date_max)].copy()
    w = w.rename(columns={"precipitation_sum": "precip_mm"})
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=w["date"],
            y=w["precip_mm"],
            mode="lines",
            name="Daily rain (mm)",
            line=dict(color=TRACE_SKY, width=1.4),
        )
    )
    if rolling and rolling > 1 and len(w) >= rolling:
        roll = w["precip_mm"].rolling(rolling, min_periods=1).mean()
        fig.add_trace(
            go.Scatter(
                x=w["date"],
                y=roll,
                mode="lines",
                name=f"{rolling}-day rolling mean",
                line=dict(color=TRACE_PINK, width=2),
            )
        )
    fig.update_xaxes(title_text="Date")
    fig.update_yaxes(title_text="mm")
    fig.update_layout(title="Daily precipitation", dragmode="zoom", hovermode="x unified")
    return theme_layout(fig, height=460)

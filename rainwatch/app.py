"""Streamlit dashboard for RainWatch — clear copy, interactive Plotly charts."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from rainwatch.calendar_map import (
    fig_calendar_heatmap,
    forecast_lookup_by_day,
    init_calendar_selection,
    make_forecast_table,
    month_navigation,
    render_calendar_buttons,
    show_map_panel,
)
from rainwatch.config import (
    DATA_PATH,
    DEFAULT_CITY_LABEL,
    DEFAULT_LATITUDE,
    DEFAULT_LONGITUDE,
    METRICS_PATH,
    MODEL_PATH,
)
from rainwatch.features import build_dataset, get_xy
from rainwatch.glossary import CAL_MAP_INTRO, GLOSSARY_MD, OVERVIEW_LEAD
from rainwatch.icons import Icon
from rainwatch.styles import inject_app_styles
from rainwatch.train import time_ordered_split
from rainwatch.viz import (
    fig_calibration,
    fig_confusion_counts,
    fig_feature_importance,
    fig_monthly_rain_rate,
    fig_precip_explorer,
    fig_pr,
    fig_probability_histogram,
    fig_roc,
)


def load_metrics(path: str):
    p = Path(path)
    if not p.exists():
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def load_artifact(path: str):
    p = Path(path)
    if not p.exists():
        return None
    return joblib.load(p)


@st.cache_data(show_spinner="Loading weather CSV…")
def cached_read_csv(csv_path: str) -> pd.DataFrame:
    return pd.read_csv(csv_path, parse_dates=["date"])


@st.cache_data(show_spinner="Computing daily rain chances…")
def cached_forecast_table(csv_path: str, model_path: str) -> pd.DataFrame:
    raw = pd.read_csv(csv_path, parse_dates=["date"])
    table = build_dataset(raw)
    art = load_artifact(model_path)
    if art is None:
        raise FileNotFoundError(model_path)
    return make_forecast_table(table, art["model"])


def main() -> None:
    st.set_page_config(
        page_title="RainWatch",
        page_icon="🌧️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_app_styles()

    with st.sidebar:
        st.markdown(f"### {Icon.BRAND} RainWatch")
        st.caption(f"{Icon.PIN} **{DEFAULT_CITY_LABEL}**")
        with st.expander("What do these terms mean?"):
            st.markdown(GLOSSARY_MD)
        st.divider()
        st.markdown(
            "**Source:** historical daily fields from Open-Meteo. "
            "**Target:** measurable rain the *next* calendar day (≥ 0.1 mm)."
        )

    st.markdown(
        f"""
<div class="rw-hero">
  <div class="rw-hero-inner">
    <span class="rw-hero-icon">{Icon.BRAND}</span>
    <div>
      <h1 class="rw-hero-title">RainWatch</h1>
      <p class="rw-hero-tag">{Icon.SPARK} Next-day rain probability · historical demo · Santa Barbara grid point</p>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
    st.markdown(OVERVIEW_LEAD)

    metrics = load_metrics(METRICS_PATH)
    artifact = load_artifact(MODEL_PATH)

    if metrics is None or artifact is None:
        st.warning(
            "Train the model first so this dashboard can load scores and charts.\n\n"
            "```bash\n"
            "python -m rainwatch.fetch_data\n"
            "python -m rainwatch.train\n"
            "```"
        )
        return

    tab_overview, tab_model, tab_data, tab_cal = st.tabs(
        [
            f"{Icon.OVERVIEW} Overview",
            f"{Icon.MODEL} Performance",
            f"{Icon.DATA} Data explorer",
            f"{Icon.CALENDAR} Calendar & map",
        ]
    )

    with tab_overview:
        st.subheader(f"{Icon.CHART} Scores on fresh dates (holdout)")
        st.caption(
            "These numbers use only the **most recent** slice of history — not used when fitting — "
            "so they mimic real-world forecasting more fairly than a random mix of past days."
        )
        c1, c2, c3, c4 = st.columns(4)
        c1.metric(
            label="Separating rainy vs dry days",
            value=f"{metrics['roc_auc']:.3f}",
            help="ROC-AUC: 1.0 is best ranking; 0.5 is no skill.",
        )
        brier = metrics.get("brier")
        if brier is not None:
            c2.metric(
                label="Probability accuracy (lower is better)",
                value=f"{brier:.3f}",
                help="Brier score: penalizes confident mistakes.",
            )
        ap = metrics.get("average_precision")
        if ap is not None:
            c3.metric(
                label="Precision–recall summary",
                value=f"{ap:.3f}",
                help="Average precision — higher helps when rainy days are rare.",
            )
        c4.metric(
            label="Rainy days in that test window",
            value=f"{metrics['rain_rate_test']:.1%}",
            help="How often it actually rained on the next day in the holdout period.",
        )

        st.divider()
        st.subheader(f"{Icon.RAIN} How predictions lined up with reality (holdout)")
        st.caption(
            "Blue bars: dry next days. Teal: rainy next days. Overlap shows where the model "
            "puts probability mass."
        )
        data_path = Path(DATA_PATH)
        if data_path.exists():
            raw_o = cached_read_csv(str(data_path))
            table_o = build_dataset(raw_o)
            _, test_df_o = time_ordered_split(table_o, test_fraction=0.2)
            X_te_o, y_te_o = get_xy(test_df_o)
            model_o = artifact["model"]
            proba_o = model_o.predict_proba(X_te_o)[:, 1]
            fig_h = fig_probability_histogram(proba_o, y_te_o.values)
            if fig_h:
                st.plotly_chart(fig_h, use_container_width=True)
            fig_season = fig_monthly_rain_rate(test_df_o, proba_o)
            st.plotly_chart(fig_season, use_container_width=True)

    with tab_model:
        st.markdown(
            f"{Icon.MICROSCOPE} **Technical names** show in axis titles where useful; each chart answers one plain question."
        )

        r1c1, r1c2 = st.columns(2)
        f_roc = fig_roc(metrics)
        f_pr = fig_pr(metrics)
        if f_roc:
            with r1c1:
                st.caption("**Does the model rank rainy days ahead of dry ones?** (ROC)")
                st.plotly_chart(f_roc, use_container_width=True)
        else:
            r1c1.info("Re-run training to add ROC points to `metrics.json`.")
        if f_pr:
            with r1c2:
                st.caption("**When rain is rare, precision vs recall trade-offs.** (PR curve)")
                st.plotly_chart(f_pr, use_container_width=True)
        else:
            r1c2.info("Re-run training to add PR curve data.")

        f_cal = fig_calibration(metrics)
        if f_cal:
            st.caption(
                "**When it says ~40%, do roughly 40% of those days rain?** Points near the dashed line "
                "mean well-calibrated probabilities."
            )
            st.plotly_chart(f_cal, use_container_width=True)

        f_imp = fig_feature_importance(metrics)
        if f_imp:
            st.caption(
                "**Which inputs drive the model?** For the tree model, bars show **permutation importance** "
                "(typical drop in score if that feature is shuffled on the holdout). For a logistic model, "
                "values are |coefficients| after scaling. Not causal importance — mainly for debugging."
            )
            st.plotly_chart(f_imp, use_container_width=True)

        st.subheader(f"{Icon.CHECK} Spot-check: labels vs probability")
        st.caption(
            "Adjust the decision cutoff to see how many **false alarms** (predict rain, day stays dry) vs "
            "**misses** (predict dry, it rains) — same probabilities, different operating point."
        )
        data_path = Path(DATA_PATH)
        if data_path.exists():
            raw_m = cached_read_csv(str(data_path))
            table_m = build_dataset(raw_m)
            _, test_df_m = time_ordered_split(table_m, test_fraction=0.2)
            X_te_m, y_te_m = get_xy(test_df_m)
            model_m = artifact["model"]
            proba_m = model_m.predict_proba(X_te_m)[:, 1]
            thr = st.slider(
                "Decision threshold (predict rain if chance ≥ this value)",
                min_value=0.05,
                max_value=0.95,
                value=0.5,
                step=0.05,
            )
            pred_m = (proba_m >= thr).astype(int)
            tn = int(np.sum((y_te_m.values == 0) & (pred_m == 0)))
            fp = int(np.sum((y_te_m.values == 0) & (pred_m == 1)))
            fn = int(np.sum((y_te_m.values == 1) & (pred_m == 0)))
            tp = int(np.sum((y_te_m.values == 1) & (pred_m == 1)))
            cm1, cm2 = st.columns([1, 2])
            with cm1:
                st.plotly_chart(
                    fig_confusion_counts(tn, fp, fn, tp),
                    use_container_width=True,
                )
            with cm2:
                st.markdown(
                    f"- **Correct dry calls:** {tn}\n"
                    f"- **False alarms (said rain, stayed dry):** {fp}\n"
                    f"- **Misses (said dry, rained):** {fn}\n"
                    f"- **Correct rain calls:** {tp}"
                )
                if tn + fp + fn + tp > 0:
                    acc = (tn + tp) / (tn + fp + fn + tp)
                    st.metric("Accuracy at this threshold", f"{acc:.1%}")

            filt = st.slider("Only show rows with predicted chance ≥", 0.0, 1.0, 0.0, 0.05)
            show = test_df_m[["date", "rain_next_day"]].copy()
            show["p_rain"] = proba_m
            show = show[show["p_rain"] >= filt].tail(40)
            st.dataframe(
                show.rename(
                    columns={
                        "date": "Date",
                        "rain_next_day": "Actually rained next day (1=yes)",
                        "p_rain": "Model chance of rain",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

    with tab_data:
        data_path = Path(DATA_PATH)
        if not data_path.exists():
            st.info("Run `python -m rainwatch.fetch_data` to download CSV.")
            return
        raw = cached_read_csv(str(data_path))
        dmin, dmax = raw["date"].min(), raw["date"].max()
        c1, c2, c3 = st.columns([2, 2, 2])
        with c1:
            start = st.date_input("From", value=dmin.date(), min_value=dmin.date(), max_value=dmax.date())
        with c2:
            end = st.date_input("To", value=dmax.date(), min_value=dmin.date(), max_value=dmax.date())
        with c3:
            roll = st.number_input("Rolling mean (days)", min_value=1, max_value=90, value=7, step=1)
        start_ts = pd.Timestamp(start)
        end_ts = pd.Timestamp(end)
        if start_ts > end_ts:
            st.error("Start date must be before end date.")
        else:
            fig_d = fig_precip_explorer(raw, start_ts, end_ts, int(roll))
            st.plotly_chart(fig_d, use_container_width=True)
            st.caption(
                "Drag to zoom; double-click chart to reset. Rolling mean smooths day-to-day noise."
            )

        st.subheader(f"{Icon.DATA} Dataset snapshot")
        st.write(
            f"**Rows:** {len(raw):,} | **Range:** {raw['date'].min().date()} → {raw['date'].max().date()}"
        )

    with tab_cal:
        st.markdown(CAL_MAP_INTRO)
        data_path = Path(DATA_PATH)
        if not data_path.exists():
            st.info("Run `python -m rainwatch.fetch_data` to download CSV, then train the model.")
        else:
            try:
                forecast_df = cached_forecast_table(str(data_path), MODEL_PATH)
            except FileNotFoundError:
                st.warning("Model file missing. Run `python -m rainwatch.train`.")
            else:
                lookup = forecast_lookup_by_day(forecast_df)
                if not lookup:
                    st.warning("No forecast rows available.")
                else:
                    state_p = "rw"
                    d_lo, d_hi = min(lookup.keys()), max(lookup.keys())
                    init_calendar_selection(state_p, lookup, None)
                    y, m = month_navigation(state_p)
                    selected = st.session_state.get(f"{state_p}_selected")
                    if selected is None:
                        selected = d_hi
                    c_date, c_legend = st.columns([1, 2])
                    with c_date:
                        picked = st.date_input(
                            "Focus date (or tap the calendar below)",
                            value=selected,
                            min_value=d_lo,
                            max_value=d_hi,
                            key=f"{state_p}_date_input",
                        )
                    with c_legend:
                        st.caption(
                            "The map uses one weather grid point (not a full city sweep). Circle size and "
                            "color reflect the model’s probability for that day at that pin."
                        )
                    if picked != selected:
                        st.session_state[f"{state_p}_selected"] = picked
                        st.session_state[f"{state_p}_ym"] = (picked.year, picked.month)
                        st.rerun()

                    sub = forecast_df[
                        pd.to_datetime(forecast_df["forecast_for"]).dt.date == picked
                    ]
                    if len(sub):
                        act = int(sub.iloc[0]["rained_next_day"])
                        st.caption(
                            f"**What happened on {picked}:** "
                            f"{'Measurable rain' if act else 'No measurable rain'} that day (from the dataset)."
                        )

                    c_left, c_right = st.columns([1.15, 1.0], gap="large")
                    with c_left:
                        with st.container(border=True):
                            st.subheader(f"{Icon.CALENDAR} Month at a glance")
                            st.plotly_chart(
                                fig_calendar_heatmap(y, m, lookup),
                                use_container_width=True,
                            )
                        with st.container(border=True):
                            st.subheader(f"{Icon.SPARK} Tap a day")
                            render_calendar_buttons(y, m, lookup, picked, state_p)
                    with c_right:
                        with st.container(border=True):
                            st.subheader(f"{Icon.MAP} Santa Barbara — forecast pin")
                            prob = lookup.get(picked)
                            show_map_panel(
                                lat=DEFAULT_LATITUDE,
                                lon=DEFAULT_LONGITUDE,
                                prob=prob,
                                picked=picked,
                                city_label=DEFAULT_CITY_LABEL,
                                map_key=f"folium_map_{picked}",
                            )


if __name__ == "__main__":
    main()

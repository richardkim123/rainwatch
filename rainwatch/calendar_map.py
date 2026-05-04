"""Interactive month calendar + Folium map for point-scale rain forecasts."""

from __future__ import annotations

import calendar
from datetime import date
from typing import Any

import folium
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from branca.colormap import LinearColormap
from streamlit_folium import st_folium

from rainwatch.theme import (
    CAL_HEATMAP,
    MAP_CMAP_STOPS,
    PLOT_PAPER,
    PLOTLY_TEMPLATE,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


def make_forecast_table(table: pd.DataFrame, model: Any) -> pd.DataFrame:
    """Each row: probability that `forecast_for` calendar day has ≥ threshold rain (see README)."""
    from rainwatch.features import get_xy

    X, y = get_xy(table)
    p = model.predict_proba(X)[:, 1]
    issue = pd.to_datetime(table["date"]).dt.normalize()
    return pd.DataFrame(
        {
            "issue_date": issue,
            "forecast_for": issue + pd.Timedelta(days=1),
            "p_rain": p.astype(float),
            "rained_next_day": y.values.astype(int),
        }
    )


def forecast_lookup_by_day(forecast_df: pd.DataFrame) -> dict[date, float]:
    """Map calendar date (the day being predicted) → model probability."""
    d: dict[date, float] = {}
    for _, row in forecast_df.iterrows():
        day = pd.Timestamp(row["forecast_for"]).date()
        d[day] = float(row["p_rain"])
    return d


_cmap_btn = LinearColormap(MAP_CMAP_STOPS, vmin=0.0, vmax=1.0)


def prob_fill_color(p: float | None) -> str:
    if p is None or (isinstance(p, float) and np.isnan(p)):
        return "#334155"
    raw = _cmap_btn(float(np.clip(p, 0, 1)))
    # branca may return #RRGGBBAA; folium prefers 6-digit hex
    if isinstance(raw, str) and len(raw) == 9 and raw.startswith("#"):
        return raw[:7]
    return raw


def fig_calendar_heatmap(
    year: int,
    month: int,
    lookup: dict[date, float],
) -> go.Figure:
    """Month grid heatmap with day number + percent labels."""
    cal = calendar.monthcalendar(year, month)
    z = []
    text = []
    hover = []
    customdata = []
    for week in cal:
        zr, tr, hr, cr = [], [], [], []
        for d in week:
            if d == 0:
                zr.append(np.nan)
                tr.append("")
                hr.append("")
                cr.append("")
            else:
                dd = date(year, month, d)
                pr = lookup.get(dd)
                zr.append(float(pr) if pr is not None else np.nan)
                if pr is not None:
                    tr.append(f"<b>{d}</b><br>{pr:.0%}")
                    hr.append(f"{dd.isoformat()}<br>Chance of rain: {pr:.0%}")
                else:
                    tr.append(f"<b>{d}</b>")
                    hr.append(f"{dd.isoformat()}<br>No model output")
                cr.append(dd.isoformat())
        z.append(zr)
        text.append(tr)
        hover.append(hr)
        customdata.append(cr)

    n_weeks = len(cal)
    weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    week_labels = [f"Week {i + 1}" for i in range(n_weeks)]

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            x=weekdays,
            y=week_labels,
            text=text,
            texttemplate="%{text}",
            textfont=dict(color="#f8fafc", size=11),
            hovertext=hover,
            hoverinfo="text",
            customdata=customdata,
            colorscale=CAL_HEATMAP,
            zmin=0,
            zmax=1,
            showscale=True,
            colorbar=dict(
                title=dict(text="Rain<br>chance", font=dict(color=TEXT_PRIMARY)),
                tickformat=".0%",
                tickfont=dict(color=TEXT_MUTED),
            ),
        )
    )
    fig.update_layout(
        title=dict(
            text=f"{calendar.month_name[month]} {year} — daily chance of measurable rain (≥0.1&nbsp;mm)",
            font=dict(size=15, color=TEXT_PRIMARY),
        ),
        template=PLOTLY_TEMPLATE,
        paper_bgcolor=PLOT_PAPER,
        plot_bgcolor=PLOT_PAPER,
        height=140 + 56 * n_weeks,
        margin=dict(l=72, r=36, t=68, b=40),
        xaxis=dict(side="top", gridcolor="rgba(148,163,184,0.12)", color=TEXT_MUTED),
        yaxis=dict(autorange="reversed", gridcolor="rgba(148,163,184,0.12)", color=TEXT_MUTED),
        font=dict(family="Outfit, system-ui, sans-serif", size=12, color="#e2e8f0"),
    )
    return fig


def render_calendar_buttons(
    year: int,
    month: int,
    lookup: dict[date, float],
    selected: date | None,
    state_prefix: str,
) -> None:
    """Clickable day cells; sets `st.session_state[f'{state_prefix}_selected']`."""
    key_sel = f"{state_prefix}_selected"
    st.caption(
        "Tap a day to update the map. **%** = model chance that **that calendar day** reaches at least "
        "**0.1 mm** rain (issued from the prior evening’s weather state)."
    )
    hdr = st.columns(7)
    for i, w in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        hdr[i].markdown(
            f"<div style='text-align:center;font-weight:600;color:#64748b;font-size:0.8rem'>{w}</div>",
            unsafe_allow_html=True,
        )

    cal = calendar.monthcalendar(year, month)
    for week in cal:
        cols = st.columns(7)
        for dow, d in enumerate(week):
            if d == 0:
                cols[dow].empty()
                continue
            dd = date(year, month, d)
            pr = lookup.get(dd)
            label = f"{d}\n{pr:.0%}" if pr is not None else f"{d}\n—"
            is_sel = selected == dd
            btn_type = "primary" if is_sel else "secondary"
            if cols[dow].button(
                label,
                key=f"{state_prefix}-btn-{year}-{month}-{d}",
                use_container_width=True,
                type=btn_type,
            ):
                st.session_state[key_sel] = dd
                st.rerun()


def month_navigation(state_prefix: str) -> tuple[int, int]:
    """Prev/next month + pick month/year. Returns (year, month).
    Call `init_calendar_selection` first so the visible month can align with the default pick."""
    key = f"{state_prefix}_ym"
    today = date.today()
    if key not in st.session_state:
        st.session_state[key] = (today.year, today.month)

    c1, c2, c3, c4 = st.columns([1, 2, 2, 1])
    with c1:
        if st.button("◀", key=f"{state_prefix}_prev", help="Previous month"):
            y, m = st.session_state[key]
            if m == 1:
                st.session_state[key] = (y - 1, 12)
            else:
                st.session_state[key] = (y, m - 1)
            st.rerun()
    with c4:
        if st.button("▶", key=f"{state_prefix}_next", help="Next month"):
            y, m = st.session_state[key]
            if m == 12:
                st.session_state[key] = (y + 1, 1)
            else:
                st.session_state[key] = (y, m + 1)
            st.rerun()

    y_cur, m_cur = st.session_state[key]
    with c2:
        m_pick = st.selectbox(
            "Month",
            list(range(1, 13)),
            format_func=lambda i: calendar.month_name[i],
            index=m_cur - 1,
            key=f"{state_prefix}_month_pick",
        )
    with c3:
        y_pick = st.number_input(
            "Year",
            min_value=1980,
            max_value=today.year + 1,
            value=y_cur,
            key=f"{state_prefix}_year_pick",
        )

    y_pick = int(y_pick)
    if (y_pick, m_pick) != (y_cur, m_cur):
        st.session_state[key] = (y_pick, m_pick)
        st.rerun()

    return st.session_state[key]


def build_folium_map(
    *,
    lat: float,
    lon: float,
    prob: float | None,
    picked: date | None,
    city_label: str,
) -> folium.Map:
    """Station marker + emphasis circle — model is one grid point, not a neighborhood forecast."""
    m = folium.Map(location=[lat, lon], zoom_start=11, tiles="CartoDB dark_matter")

    if prob is None:
        folium.Marker(
            [lat, lon],
            tooltip=city_label,
            popup=folium.Popup(
                "<div style='font-family:system-ui;padding:8px 10px;background:#0f172a;"
                "color:#e2e8f0;border-radius:8px;max-width:260px;'>"
                "<b>No forecast</b> for this date in the downloaded history.</div>",
                max_width=300,
            ),
            icon=folium.Icon(color="lightgray"),
        ).add_to(m)
        m.fit_bounds([[lat - 0.1, lon - 0.1], [lat + 0.1, lon + 0.1]])
        return m

    color = prob_fill_color(prob)
    radius_m = 450.0 + 14000.0 * float(np.clip(prob, 0, 1))
    folium.Circle(
        location=[lat, lon],
        radius=radius_m,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.2,
        weight=2,
    ).add_to(m)

    html_popup = f"""
    <div style="font-family:system-ui,sans-serif;min-width:220px;padding:12px 14px;
      background:linear-gradient(160deg,#0f172a 0%,#1e293b 100%);
      border:1px solid rgba(34,211,238,0.25);border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,0.45);">
      <div style="font-size:14px;font-weight:700;color:#f1f5f9;margin-bottom:6px;">🌧️ {city_label}</div>
      <div style="font-size:12px;color:#94a3b8;">Forecast for <b style="color:#cbd5e1;">{picked}</b></div>
      <div style="font-size:28px;font-weight:700;background:linear-gradient(90deg,#22d3ee,#818cf8);
        -webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:10px 0;">{prob:.0%}</div>
      <div style="font-size:11px;line-height:1.5;color:#64748b;">
        Single-location model at this pin — circle shows emphasis, not city-wide rain placement.
      </div>
    </div>
    """

    folium.Marker(
        [lat, lon],
        tooltip=f"{prob:.0%} chance of measurable rain",
        popup=folium.Popup(html_popup, max_width=340),
        icon=folium.Icon(color="lightblue"),
    ).add_to(m)

    m.fit_bounds([[lat - 0.11, lon - 0.11], [lat + 0.11, lon + 0.11]])
    return m


def show_map_panel(
    *,
    lat: float,
    lon: float,
    prob: float | None,
    picked: date | None,
    city_label: str,
    map_key: str,
) -> None:
    m = build_folium_map(
        lat=lat,
        lon=lon,
        prob=prob,
        picked=picked,
        city_label=city_label,
    )
    st_folium(m, width=None, height=460, returned_objects=[], key=map_key)


def init_calendar_selection(
    state_prefix: str,
    lookup: dict[date, float],
    default_day: date | None,
) -> None:
    key_sel = f"{state_prefix}_selected"
    key_ym = f"{state_prefix}_ym"
    if key_sel not in st.session_state:
        if default_day is not None and default_day in lookup:
            st.session_state[key_sel] = default_day
        elif lookup:
            st.session_state[key_sel] = max(lookup.keys())
    if key_sel in st.session_state and key_ym not in st.session_state:
        sd = st.session_state[key_sel]
        st.session_state[key_ym] = (sd.year, sd.month)

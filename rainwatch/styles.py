"""Inject refined dark UI — Pinterest-style moody depth, glass cards, pill tabs."""

import streamlit as st

from rainwatch.theme import ACCENT_CYAN, BG_DEEP, BORDER_SUBTLE, GLOW_CYAN, TEXT_MUTED, TEXT_PRIMARY


def inject_app_styles() -> None:
    st.markdown(
        f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

  :root {{
    --rw-bg0: {BG_DEEP};
    --rw-border: {BORDER_SUBTLE};
    --rw-text: {TEXT_PRIMARY};
    --rw-muted: {TEXT_MUTED};
    --rw-accent: {ACCENT_CYAN};
    --rw-glow: {GLOW_CYAN};
    --rw-radius: 14px;
    --rw-radius-pill: 999px;
    --rw-shadow: 0 16px 48px rgba(0, 0, 0, 0.5);
  }}

  html, body, .stApp {{
    font-family: "Outfit", "Segoe UI", system-ui, sans-serif !important;
  }}

  /* Layered “aurora” + deep base (editorial / dark-luxury) */
  .stApp {{
    background:
      radial-gradient(ellipse 90% 60% at 8% -5%, rgba(99, 102, 241, 0.14) 0%, transparent 55%),
      radial-gradient(ellipse 70% 50% at 100% 5%, rgba(34, 211, 238, 0.1) 0%, transparent 50%),
      radial-gradient(ellipse 50% 40% at 50% 100%, rgba(15, 118, 110, 0.06) 0%, transparent 45%),
      linear-gradient(175deg, #030508 0%, #060d18 38%, #070c14 72%, #030508 100%) fixed !important;
    color: #e2e8f0;
  }}

  .block-container {{
    padding-top: 1.35rem !important;
    max-width: 1160px !important;
  }}

  /* Hero — glass strip */
  .rw-hero {{
    margin: 0 0 1.65rem 0;
    padding: 1.35rem 1.65rem;
    border-radius: 18px;
    background: linear-gradient(
      145deg,
      rgba(15, 23, 42, 0.65) 0%,
      rgba(30, 27, 75, 0.25) 42%,
      rgba(15, 23, 42, 0.55) 100%
    );
    border: 1px solid rgba(34, 211, 238, 0.28);
    box-shadow:
      0 22px 56px rgba(0, 0, 0, 0.42),
      inset 0 1px 0 rgba(255, 255, 255, 0.06);
    backdrop-filter: blur(12px);
  }}

  @supports not (backdrop-filter: blur(12px)) {{
    .rw-hero {{ background: rgba(15, 23, 42, 0.92); }}
  }}

  .rw-hero-inner {{
    display: flex;
    align-items: center;
    gap: 1.15rem;
  }}
  .rw-hero-icon {{
    font-size: 3rem;
    line-height: 1;
    filter: drop-shadow(0 0 16px rgba(34, 211, 238, 0.42));
  }}
  .rw-hero-title {{
    margin: 0 !important;
    font-size: 2.25rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.045em !important;
    background: linear-gradient(92deg, #f0f9ff 0%, {ACCENT_CYAN} 38%, #c4b5fd 95%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }}
  .rw-hero-tag {{
    margin: 0.4rem 0 0 0 !important;
    font-size: 0.94rem !important;
    color: {TEXT_MUTED} !important;
    font-weight: 500;
    letter-spacing: 0.01em;
  }}

  h1, h2, h3 {{
    color: {TEXT_PRIMARY} !important;
    font-weight: 600 !important;
    letter-spacing: -0.025em !important;
  }}

  .stMarkdown a, a {{
    color: {ACCENT_CYAN} !important;
    text-decoration: none !important;
    border-bottom: 1px solid rgba(34, 211, 238, 0.35);
  }}
  .stMarkdown a:hover {{
    border-bottom-color: {ACCENT_CYAN};
  }}

  /* Metrics */
  div[data-testid="stMetric"] {{
    background: linear-gradient(
      155deg,
      rgba(15, 23, 42, 0.82) 0%,
      rgba(30, 41, 59, 0.45) 100%
    ) !important;
    border: 1px solid var(--rw-border) !important;
    border-radius: var(--rw-radius) !important;
    padding: 1rem 1.15rem !important;
    box-shadow: 0 10px 36px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255,255,255,0.04);
  }}
  div[data-testid="stMetric"] label {{
    font-size: 0.74rem !important;
    color: {TEXT_MUTED} !important;
    text-transform: uppercase;
    letter-spacing: 0.055em;
    font-weight: 600 !important;
  }}
  div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    font-family: "IBM Plex Mono", ui-monospace, monospace !important;
    font-size: 1.58rem !important;
    font-weight: 500 !important;
    color: #f8fafc !important;
    letter-spacing: -0.03em;
  }}

  /* Tabs — pill rail */
  div[data-testid="stTabs"] {{
    margin-bottom: 0.35rem;
  }}
  div[data-testid="stTabs"] [role="tablist"] {{
    background: rgba(15, 23, 42, 0.55) !important;
    padding: 5px !important;
    border-radius: 14px !important;
    border: 1px solid rgba(148, 163, 184, 0.12) !important;
    gap: 6px !important;
    flex-wrap: wrap !important;
  }}
  div[data-testid="stTabs"] [role="tab"] {{
    border-radius: 10px !important;
    border: none !important;
    padding: 0.45rem 0.85rem !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    color: {TEXT_MUTED} !important;
    background: transparent !important;
    transition: background 0.18s ease, color 0.18s ease, box-shadow 0.18s ease;
  }}
  div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
    background: linear-gradient(
      175deg,
      rgba(34, 211, 238, 0.22) 0%,
      rgba(15, 23, 42, 0.95) 100%
    ) !important;
    color: {TEXT_PRIMARY} !important;
    box-shadow: 0 0 24px {GLOW_CYAN};
  }}

  /* Sidebar */
  section[data-testid="stSidebar"] {{
    background: linear-gradient(185deg, #020408 0%, #0c1524 55%, #060a12 100%) !important;
    border-right: 1px solid rgba(34, 211, 238, 0.1) !important;
  }}
  section[data-testid="stSidebar"] .stMarkdown p,
  section[data-testid="stSidebar"] .stMarkdown li {{
    color: #cbd5e1 !important;
  }}
  section[data-testid="stSidebar"] .stMarkdown strong {{
    color: {TEXT_PRIMARY} !important;
  }}

  hr {{
    border: none !important;
    border-top: 1px solid rgba(148, 163, 184, 0.1) !important;
    margin: 1.25rem 0 !important;
  }}

  details {{
    background: rgba(15, 23, 42, 0.45) !important;
    border: 1px solid var(--rw-border) !important;
    border-radius: 12px !important;
  }}

  /* Bordered Streamlit containers */
  div[data-testid="stVerticalBlockBorderWrapper"] {{
    background: rgba(15, 23, 42, 0.35) !important;
    border: 1px solid rgba(148, 163, 184, 0.11) !important;
    border-radius: 16px !important;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.22);
  }}

  div[data-testid="stDataFrame"] {{
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.1);
  }}

  div[data-baseweb="select"] > div, div[data-baseweb="input"] input {{
    background-color: rgba(15, 23, 42, 0.85) !important;
    border-color: rgba(148, 163, 184, 0.18) !important;
    color: {TEXT_PRIMARY} !important;
    border-radius: 10px !important;
  }}

  /* Sliders */
  div[data-testid="stSlider"] [role="slider"] {{
    background-color: {ACCENT_CYAN} !important;
  }}

  /* Calendar grid buttons */
  div[data-testid="column"] .stButton button {{
    border-radius: 12px;
    min-height: 3.6rem;
    font-weight: 600;
    line-height: 1.25;
    padding: 0.45rem 0.35rem;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    background: rgba(15, 23, 42, 0.55) !important;
    color: #e2e8f0 !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease, transform 0.12s ease;
  }}
  div[data-testid="column"] .stButton button:hover {{
    border-color: rgba(34, 211, 238, 0.5) !important;
    box-shadow: 0 0 20px rgba(34, 211, 238, 0.14);
    background: rgba(30, 41, 59, 0.95) !important;
  }}
  div[data-testid="column"] .stButton button[pkind="primary"] {{
    background: linear-gradient(185deg, #0e7490 0%, #0891b2 55%, #155e75 100%) !important;
    color: #ffffff !important;
    border-color: rgba(34, 211, 238, 0.55) !important;
    box-shadow: 0 0 28px rgba(34, 211, 238, 0.28);
  }}

  div[data-testid="stAlert"] {{
    border-radius: 12px !important;
    border: 1px solid rgba(148, 163, 184, 0.12) !important;
  }}

  .stCaption, [data-testid="caption"] {{
    color: {TEXT_MUTED} !important;
  }}

  /* Plotly chart chrome inside Streamlit */
  .js-plotly-plot .plotly .modebar {{
    opacity: 0.85;
  }}
</style>
""",
        unsafe_allow_html=True,
    )

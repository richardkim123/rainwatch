"""Design tokens: dark UI, Plotly traces, and map tints (single source of truth)."""

# —— App / CSS (moody dark + cyan + soft violet) ——
BG_DEEP = "#040608"
BG_MID = "#0a1524"
BG_INK = "#0f172a"
ACCENT_CYAN = "#22d3ee"
ACCENT_ICE = "#7dd3fc"
ACCENT_VIOLET = "#a78bfa"
ACCENT_MINT = "#2dd4bf"
ACCENT_GOLD = "#fbbf24"
TEXT_PRIMARY = "#f1f5f9"
TEXT_BODY = "#cbd5e1"
TEXT_MUTED = "#94a3b8"
BORDER_SUBTLE = "rgba(148, 163, 184, 0.14)"
GLOW_CYAN = "rgba(34, 211, 238, 0.18)"

# —— Plotly (plotly_dark + panel tint) ——
PLOTLY_TEMPLATE = "plotly_dark"
PLOT_PAPER = "rgba(6, 10, 18, 0.88)"
PLOT_GRID = "rgba(100, 116, 139, 0.18)"

# Series (readable on dark; cohesive with app accent)
TRACE_SKY = "#38bdf8"
TRACE_MINT = "#34d399"
TRACE_VIOLET = "#c084fc"
TRACE_GOLD = "#fbbf24"
TRACE_PINK = "#e879f9"
TRACE_SLATE = "#64748b"
TRACE_REF = "#64748b"
TRACE_AXIS = "#94a3b8"

# —— Calendar heatmap (navy → cyan) ——
CAL_HEATMAP = [
    (0.0, "#0a0e18"),
    (0.2, "#0c4a6e"),
    (0.45, "#0e7490"),
    (0.65, "#0891b2"),
    (0.85, "#22d3ee"),
    (1.0, "#a5f3fc"),
]

# —— Branca / Folium circle (low → high rain emphasis) ——
MAP_CMAP_STOPS = ["#1e293b", "#0e7490", "#06b6d4", "#22d3ee", "#a5f3fc"]

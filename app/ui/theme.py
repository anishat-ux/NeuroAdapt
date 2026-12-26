"""Dark laboratory theme: one colour per model variable family, a Plotly template, and light CSS.

Design rule: styling never hides data. Gridlines stay visible, the Reference is always a grey dashed line, the altered
condition is the variable's solid colour, input pulses are a faint amber band, and every axis has a label.
"""
from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

BG = "#0B1117"
PANEL = "#111A23"
GRID = "#22303F"
TEXT = "#D6E2EE"
MUTED = "#8B9AAB"
ACCENT = "#38BDF8"
REFERENCE = "#9AA5B1"
PULSE = "rgba(255, 176, 0, 0.18)"
PULSE_LINE = "rgba(255, 176, 0, 0.45)"
CURSOR = "#F8FAFC"

#: One colour per variable FAMILY; every variable takes its family's colour (families are set in app/core/variables.py).
FAMILY_COLORS = {
    "dopamine": "#FFD166",    # gold
    "d1": "#FF9F1C",          # D1-type pathway: orange
    "d2": "#B388FF",          # D2-type pathway: violet
    "population": "#E2E8F0",  # population mean: near-white
    "glutamate": "#4ADE80",   # glutamate and uptake capacity: green
    "calcium": "#38BDF8",     # astrocytic calcium: sky blue
    "nucleotide": "#F472B6",  # nucleotide pool and nucleotide sensing: pink
    "adenosine": "#2DD4BF",   # adenosine and A1 occupancy: teal
    "microglia": "#FB7185",   # microglial reactivity / engagement: rose
    "cytokine": "#EF4444",    # cytokine: red
    "stress": "#F97316",      # stress: deep orange
    "reserve": "#60A5FA",     # repair reserve: blue
}


def _catalogue():
    from app.core.variables import VARS
    colors = {v.name: FAMILY_COLORS[v.family] for v in VARS}
    colors |= {"eps": FAMILY_COLORS["dopamine"], "u": FAMILY_COLORS["population"]}
    labels = {v.name: v.label for v in VARS} | {"eps": "Input pulse on/off", "u": "Cortical drive u"}
    return colors, labels


VAR_COLORS, LABELS = _catalogue()


def color(name: str) -> str:
    return VAR_COLORS.get(name, ACCENT)


def _template() -> go.layout.Template:
    t = go.layout.Template()
    t.layout = go.Layout(
        paper_bgcolor=PANEL, plot_bgcolor=BG,
        font=dict(family="Inter, 'Segoe UI', Roboto, sans-serif", size=13, color=TEXT),
        title=dict(font=dict(size=15, color=TEXT)),
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickcolor=MUTED, ticks="outside", exponentformat="e"),
        # exponentformat "e": SI prefixes such as "10µ" would suggest physical units for dimensionless variables
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID, tickcolor=MUTED, ticks="outside", exponentformat="e"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=TEXT)),
        hoverlabel=dict(bgcolor="#1B2733", font=dict(color=TEXT)),
        colorway=["#38BDF8", "#FF9F1C", "#B388FF", "#4ADE80", "#F472B6", "#2DD4BF", "#F87171", "#FFD166"],
    )
    return t


pio.templates["neuroadapt_dark"] = _template()
TEMPLATE = "neuroadapt_dark"

CSS = f"""
<style>
.na-section {{
  font-size: 0.78rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase;
  color: {ACCENT}; border-bottom: 1px solid {GRID}; padding-bottom: 0.25rem; margin: 1.1rem 0 0.5rem 0;
}}
.na-note {{ font-size: 0.84rem; color: {MUTED}; }}
.na-badge {{
  display: inline-block; padding: 0.1rem 0.55rem; border-radius: 0.6rem; font-size: 0.78rem; font-weight: 600;
  border: 1px solid {GRID}; margin-right: 0.35rem;
}}
.na-ref {{ color: {REFERENCE}; }}
.na-alt {{ color: #FFB000; }}
div[data-testid="stMetric"] {{
  background: {PANEL}; border: 1px solid {GRID}; border-radius: 0.5rem; padding: 0.5rem 0.75rem;
}}
div[data-testid="stMetricLabel"] p {{ color: {MUTED}; }}
</style>
"""


def apply_css() -> None:
    import streamlit as st
    st.markdown(CSS, unsafe_allow_html=True)


def section(title: str) -> None:
    import streamlit as st
    st.markdown(f'<div class="na-section">{title}</div>', unsafe_allow_html=True)

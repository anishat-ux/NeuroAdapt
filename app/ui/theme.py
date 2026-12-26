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

TECH = "#7D8CA0"  # technical annotations: subtle but legible on the dark panel (contrast ~5:1)
#: Typographic scale (one place, so pages cannot drift).
#:   page title (st.title)        2.4rem / 700      section heading (T.section)   1.6rem / 700, hairline rule
#:   subsection (st.subheader)    1.2rem / 600      parameter / widget label       0.95rem / 600
#:   body text and lists          1rem / 400        description (T.desc)           0.9rem / 400, muted
#:   caption                      0.88rem / 400     technical annotation (T.tech)  0.8rem / 400, subtle
#: Bold (<strong>, 600) is reserved for short terms and key numbers; sentences are never bold.
#: Vertical rhythm: 1.25rem between blocks; 2.6rem above a section heading (1.8rem in the sidebar); 1.0rem below it.
CSS = f"""
<style>
/* ---- page frame ---- */
div[data-testid="stMainBlockContainer"] {{ padding-top: 3.2rem; padding-bottom: 5rem; }}
div[data-testid="stMain"] div[data-testid="stVerticalBlock"] {{ gap: 1.25rem; }}
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {{ gap: 1.1rem; }}
/* ---- headings: title > section > subsection ---- */
div[data-testid="stHeading"] h1 {{ font-size: 2.4rem; font-weight: 700; letter-spacing: -0.01em; line-height: 1.2;
  padding: 0 0 0.35rem 0; margin: 0; }}
div[data-testid="stHeading"] h2 {{ font-size: 1.6rem; font-weight: 700; line-height: 1.3; padding: 1.6rem 0 0.4rem 0;
  margin: 0; border-bottom: 1px solid {GRID}; }}
div[data-testid="stHeading"] h3 {{ font-size: 1.2rem; font-weight: 600; line-height: 1.35; padding: 1.6rem 0 0.35rem 0;
  margin: 0; color: {TEXT}; }}
div[data-testid="stHeading"] h4 {{ font-size: 1.02rem; font-weight: 600; padding: 0.8rem 0 0.1rem 0; margin: 0; color: {TEXT}; }}
.na-section {{
  font-size: 1.6rem; font-weight: 700; line-height: 1.3; color: {TEXT}; border-bottom: 1px solid {GRID};
  padding: 2rem 0 0.5rem 0; margin: 0.8rem 0 0.7rem 0;
}}
.na-section::before {{ content: ""; display: inline-block; width: 0.28rem; height: 1.05em; background: {ACCENT};
  border-radius: 2px; margin-right: 0.6rem; vertical-align: -0.12em; }}
section[data-testid="stSidebar"] .na-section {{ font-size: 1.15rem; padding: 1.3rem 0 0.4rem 0; margin: 0.4rem 0 0.4rem 0; }}
.na-sub {{ font-size: 1.2rem; font-weight: 600; line-height: 1.35; color: {TEXT}; padding: 1.6rem 0 0.35rem 0; }}
section[data-testid="stSidebar"] .na-sub {{ font-size: 1.05rem; padding: 1rem 0 0.2rem 0; }}
/* ---- body text ---- */
div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li {{ font-weight: 400; }}
div[data-testid="stMarkdownContainer"] strong {{ font-weight: 600; }}
div[data-testid="stMarkdownContainer"] p {{ line-height: 1.65; margin-bottom: 0.8rem; }}
div[data-testid="stMarkdownContainer"] li {{ line-height: 1.6; margin-bottom: 0.4rem; }}
div[data-testid="stMarkdownContainer"] ul, div[data-testid="stMarkdownContainer"] ol {{ margin-bottom: 0.9rem; }}
div[data-testid="stCaptionContainer"] {{ line-height: 1.55; margin-top: 0.15rem; margin-bottom: 0.5rem; }}
div[data-testid="stCaptionContainer"] p {{ font-size: 0.88rem; color: {MUTED}; }}
.na-note {{ font-size: 0.86rem; color: {MUTED}; line-height: 1.55; margin: 0.15rem 0 0.9rem 0; }}
.na-desc {{ font-size: 0.9rem; font-weight: 400; color: {MUTED}; line-height: 1.55; margin: 0.1rem 0 0.15rem 0; }}
.na-tech {{ font-size: 0.8rem; font-weight: 400; color: {TECH}; line-height: 1.5; margin: 0 0 1.1rem 0; }}
.na-tech code, .na-desc code {{ font-weight: 400; font-size: 0.8rem; color: {TECH}; background: transparent; padding: 0; }}
/* ---- controls ---- */
div[data-testid="stWidgetLabel"] p {{ font-size: 0.95rem; font-weight: 600; margin-bottom: 0.35rem; }}
div[data-testid="stSlider"], div[data-testid="stSelectSlider"] {{ padding-bottom: 0.2rem; }}
div[data-testid="stRadio"] label p, div[data-testid="stCheckbox"] label p {{ font-weight: 400; }}
div[data-testid="stExpander"] {{ margin: 0; border-color: {GRID}; }}
div[data-testid="stElementContainer"]:has(> div[data-testid="stExpander"]) {{ margin-bottom: -0.55rem; }}
div[data-testid="stExpander"] summary {{ display: flex; align-items: center; min-height: 2.75rem; padding: 0.3rem 1rem; font-weight: 500; }}
div[data-testid="stExpander"] summary p {{ margin: 0; line-height: 1.4; }}
/* simulation timeline (custom component) and charts: clear separation from neighbouring content */
div[data-testid="stElementContainer"]:has(iframe[data-testid="stCustomComponentV1"]) {{ margin: 1.6rem 0 2.2rem 0; }}
div[data-testid="stElementContainer"]:has(div[data-testid="stSlider"]) + div[data-testid="stElementContainer"] {{ margin-top: 0.4rem; }}
div[data-testid="stExpander"] details[open] div[data-testid="stExpanderDetails"] {{ padding: 0.6rem 1rem 1.2rem 1rem; }}
/* multiselect chips: wrap onto several lines and show the full label instead of one clipped, scrolling row */
div[data-testid="stMultiSelectTagsContainer"] {{ flex-wrap: wrap; overflow: visible; height: auto; max-height: none; gap: 0.3rem; }}
div[data-testid="stMultiSelectTagsContainer"] span[data-tag] {{ flex-shrink: 0; max-width: 100%; height: auto; min-height: 1.75rem; overflow: visible; }}
div[data-testid="stMultiSelectTagsContainer"] span[data-tag] > span[title] {{ white-space: normal; overflow: visible; text-overflow: clip; line-height: 1.35; padding: 0.15rem 0; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ border-color: {GRID}; }}
div[data-testid="stAlert"] {{ margin: 0.3rem 0 0.6rem 0; }}
/* ---- figures, tables, badges ---- */
div[data-testid="stPlotlyChart"] {{ margin: 0.9rem 0 0.7rem 0; }}
div[data-testid="stDataFrame"] {{ margin: 0.4rem 0 0.4rem 0; }}
.na-badge {{
  display: inline-block; padding: 0.15rem 0.6rem; border-radius: 0.6rem; font-size: 0.8rem; font-weight: 600;
  border: 1px solid {GRID}; margin: 0.1rem 0.4rem 0.3rem 0;
}}
.na-ref {{ color: {REFERENCE}; }}
.na-alt {{ color: #FFB000; }}
div[data-testid="stMetric"] {{
  background: {PANEL}; border: 1px solid {GRID}; border-radius: 0.5rem; padding: 0.7rem 0.9rem;
}}
div[data-testid="stMetricLabel"] p {{ color: {MUTED}; font-size: 0.85rem; }}
</style>
"""
def apply_css() -> None:
    import streamlit as st
    st.markdown(CSS, unsafe_allow_html=True)


def section(title: str) -> None:
    """Section heading (second level of the hierarchy: page title > section > subsection)."""
    import streamlit as st
    st.markdown(f'<div class="na-section">{title}</div>', unsafe_allow_html=True)
def subsection(title: str) -> None:
    """Subsection heading, for places where `st.subheader` cannot be used (e.g. inside HTML blocks)."""
    import streamlit as st
    st.markdown(f'<div class="na-sub">{title}</div>', unsafe_allow_html=True)
def desc(text: str) -> None:
    """Secondary, readable description under a heading or control."""
    import streamlit as st
    st.markdown(f'<div class="na-desc">{text}</div>', unsafe_allow_html=True)
def tech(text: str) -> None:
    """Subtle technical annotation (unit, range, default, symbol)."""
    import streamlit as st
    st.markdown(f'<div class="na-tech">{text}</div>', unsafe_allow_html=True)

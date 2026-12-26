"""Central theme for NeuroAdapt: Dark and Light palettes, the Plotly templates, the single CSS sheet, and small HTML helpers.

HOW THEMING WORKS (one place, so pages cannot drift)
  * The selected mode ("dark" | "light") lives in `st.session_state["na_theme"]`, so it survives page navigation and
    simulation reruns. `init_theme()` and `theme_toggle()` (called once from `streamlit_app.py`) set it up.
  * Every colour is read from the palette of the CURRENT mode at call time. Module attributes such as `T.MUTED`,
    `T.REFERENCE`, `T.FAMILY_COLORS`, `T.TEMPLATE` are resolved by the module-level `__getattr__` below, so figure builders
    and pages always get the active mode's colour without passing a theme around.
  * One CSS sheet (`build_css`) is written once per rerun. Colours enter only through CSS variables (`--na-*`), so the same
    layout and widget rules serve both modes; only the variable block differs.
  * Plotly figures use the registered templates `neuroadapt_dark` / `neuroadapt_light`; the circuit canvas receives the
    mode's palette through `circuit_palette()`.
Design rules that hold in BOTH modes: styling never hides data; the Reference is always a grey dashed line; the altered
condition is the variable's solid family colour; input pulses are an amber band; every axis has a label. The light palette
is not an inversion: family colours are re-chosen darker so each keeps contrast against a white plot.
"""
from __future__ import annotations
import html as _html
import plotly.graph_objects as go
import plotly.io as pio

MODES = ("dark", "light")
DEFAULT_MODE = "dark"
STATE_KEY = "na_theme"

#: Neutral and semantic colours per mode.
PALETTES = {
    "dark": dict(
        BG="#0B1117", PANEL="#111A23", SIDEBAR="#111A23", GRID="#22303F", TEXT="#D6E2EE", MUTED="#8B9AAB", TECH="#7D8CA0",
        ACCENT="#38BDF8", ACCENT_TEXT="#38BDF8", REFERENCE="#9AA5B1", ALTERED_TEXT="#FFB000",
        PULSE="rgba(255, 176, 0, 0.18)", PULSE_LINE="rgba(255, 176, 0, 0.45)", PULSE_TEXT="#FFB000", CURSOR="#F8FAFC",
        INPUT="#111A23", NODE="#1B2733", HOVER="#1B2733", ACTIVE="#2A3A4C", PLOT_BG="#0B1117", ON_FILL="#0B1117",
        ALT_FRAME="#E2E8F0", ON_ACCENT="#06202E", HELP_ICON="rgba(214, 226, 238, 0.6)",
        INFO_BG="rgba(56, 189, 248, 0.12)", INFO_LINE="rgba(56, 189, 248, 0.45)",
        WARN_BG="rgba(255, 176, 0, 0.13)", WARN_LINE="rgba(255, 176, 0, 0.45)",
        OK_BG="rgba(74, 222, 128, 0.12)", OK_LINE="rgba(74, 222, 128, 0.45)",
        ERR_BG="rgba(239, 68, 68, 0.14)", ERR_LINE="rgba(239, 68, 68, 0.5)",
    ),
    "light": dict(
        BG="#F4F6FA", PANEL="#FFFFFF", SIDEBAR="#EAEFF6", GRID="#D3DBE6", TEXT="#1B2A3A", MUTED="#506174", TECH="#5F6F82",
        ACCENT="#0F7FB8", ACCENT_TEXT="#0B6C9E", REFERENCE="#5B6776", ALTERED_TEXT="#B45309",
        PULSE="rgba(217, 119, 6, 0.16)", PULSE_LINE="rgba(180, 83, 9, 0.50)", PULSE_TEXT="#B45309", CURSOR="#0F172A",
        INPUT="#FFFFFF", NODE="#EEF3F9", HOVER="#E1E8F2", ACTIVE="#D5E0EE", PLOT_BG="#FBFCFE", ON_FILL="#FFFFFF",
        ALT_FRAME="#1E293B", ON_ACCENT="#FFFFFF", HELP_ICON="#506174",
        INFO_BG="#E6F3FB", INFO_LINE="#9CCBE6", WARN_BG="#FFF3D6", WARN_LINE="#E3B94F",
        OK_BG="#E4F5EA", OK_LINE="#8CCB9F", ERR_BG="#FCE7E7", ERR_LINE="#E39A9A",
    ),
}

#: One colour per variable FAMILY (families are set in app/core/variables.py). The light set is re-chosen, not inverted.
FAMILY = {
    "dark": {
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
    },
    "light": {
        "dopamine": "#B8860B",    # dark gold
        "d1": "#CC6A00",          # orange
        "d2": "#7E4FD8",          # violet
        "population": "#475569",  # population mean: slate
        "glutamate": "#16A34A",   # green
        "calcium": "#0284C7",     # sky blue
        "nucleotide": "#D6336C",  # pink
        "adenosine": "#0D9488",   # teal
        "microglia": "#E11D48",   # rose
        "cytokine": "#B91C1C",    # red
        "stress": "#C2410C",      # burnt orange
        "reserve": "#2563EB",     # blue
    },
}
#: Colours for extra conditions in multi-condition plots (Experiments), per mode.
CONDITION_PALETTE = {
    "dark": ["#FF9F1C", "#B388FF", "#4ADE80", "#F472B6", "#38BDF8", "#FB7185"],
    "light": ["#CC6A00", "#7E4FD8", "#16A34A", "#D6336C", "#0284C7", "#E11D48"],
}
#: Module badge colours (Model Modules page), per mode.
STATUS_COLORS = {
    "dark": {"protocol": "#FFD166", "parameters": "#4ADE80", "observational": "#38BDF8", "always_on": "#B388FF"},
    "light": {"protocol": "#946200", "parameters": "#15803D", "observational": "#0369A1", "always_on": "#6D3FC4"},
}


# --------------------------------------------------------------------------------------------- current mode
def mode() -> str:
    """The active mode. Falls back to the default outside a running Streamlit session (e.g. plain imports in tests)."""
    try:
        import streamlit as st
        m = st.session_state.get(STATE_KEY, DEFAULT_MODE)
    except Exception:  # no session context
        return DEFAULT_MODE
    return m if m in MODES else DEFAULT_MODE


def palette(m: str | None = None) -> dict:
    return PALETTES[m or mode()]


def color(name: str) -> str:
    """Plot colour of a variable: its family's colour in the active mode."""
    fam = _VAR_FAMILY.get(name)
    return FAMILY[mode()][fam] if fam else palette()["ACCENT"]


def condition_color(i: int) -> str:
    pal = CONDITION_PALETTE[mode()]
    return pal[i % len(pal)]


def status_color(status: str) -> str:
    return STATUS_COLORS[mode()][status]


def circuit_palette() -> dict:
    """Colours handed to the circuit canvas (display only; it contains no model code)."""
    p = palette()
    return {"bg": p["BG"], "panel": p["PANEL"], "grid": p["GRID"], "text": p["TEXT"], "muted": p["MUTED"],
            "ref": p["REFERENCE"], "alt": p["ALT_FRAME"], "pulse": p["PULSE_TEXT"], "node": p["NODE"],
            "onFill": p["ON_FILL"]}


def __getattr__(name: str):
    """Module attributes resolved against the active mode: T.MUTED, T.REFERENCE, T.FAMILY_COLORS, T.TEMPLATE, ..."""
    if name in PALETTES["dark"]:
        return palette()[name]
    if name == "FAMILY_COLORS":
        return dict(FAMILY[mode()])
    if name == "VAR_COLORS":
        fam = FAMILY[mode()]
        return {n: fam[f] for n, f in _VAR_FAMILY.items()}
    if name == "TEMPLATE":
        return f"neuroadapt_{mode()}"
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def _catalogue():
    from app.core.variables import VARS
    fam = {v.name: v.family for v in VARS} | {"eps": "dopamine", "u": "population"}
    labels = {v.name: v.label for v in VARS} | {"eps": "Input pulse on/off", "u": "Cortical drive u"}
    return fam, labels


_VAR_FAMILY, LABELS = _catalogue()


# --------------------------------------------------------------------------------------------- Plotly templates
def _template(m: str | None = None) -> go.layout.Template:
    m = m or mode()
    p, fam = PALETTES[m], FAMILY[m]
    axis = dict(gridcolor=p["GRID"], zerolinecolor=p["GRID"], linecolor=p["GRID"], tickcolor=p["MUTED"], ticks="outside",
                exponentformat="e")  # "e": SI prefixes such as "10µ" would suggest physical units for dimensionless variables
    t = go.layout.Template()
    t.layout = go.Layout(
        paper_bgcolor=p["PANEL"], plot_bgcolor=p["PLOT_BG"],
        font=dict(family="Inter, 'Segoe UI', Roboto, sans-serif", size=13, color=p["TEXT"]),
        title=dict(font=dict(size=15, color=p["TEXT"])),
        xaxis=dict(axis), yaxis=dict(axis),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=p["TEXT"])),
        hoverlabel=dict(bgcolor=p["NODE"], font=dict(color=p["TEXT"]), bordercolor=p["GRID"]),
        colorway=[p["ACCENT"], fam["d1"], fam["d2"], fam["glutamate"], fam["nucleotide"], fam["adenosine"], fam["microglia"],
                  fam["dopamine"]],
    )
    return t


for _m in MODES:
    pio.templates[f"neuroadapt_{_m}"] = _template(_m)


# --------------------------------------------------------------------------------------------- CSS
#: Typographic scale (one place, so pages cannot drift).
#:   page title (st.title)        2.4rem / 700      section heading (T.section)   1.6rem / 700, hairline rule
#:   subsection (st.subheader)    1.2rem / 600      parameter / widget label       0.95rem / 600
#:   body text and lists          1rem / 400        description (T.desc)           0.9rem / 400, muted
#:   caption                      0.88rem / 400     technical annotation (T.tech)  0.8rem / 400, subtle
#: Bold (<strong>, 600) is reserved for short terms and key numbers; sentences are never bold.
#: Vertical rhythm: 1.25rem between blocks; 2.6rem above a section heading (1.8rem in the sidebar); 1.0rem below it.
def _vars_block(m: str) -> str:
    p = PALETTES[m]
    pairs = {"bg": "BG", "panel": "PANEL", "sidebar": "SIDEBAR", "grid": "GRID", "text": "TEXT", "muted": "MUTED",
             "tech": "TECH", "accent": "ACCENT", "accent-text": "ACCENT_TEXT", "ref": "REFERENCE", "alt": "ALTERED_TEXT",
             "input": "INPUT", "node": "NODE", "hover": "HOVER", "active": "ACTIVE", "on-accent": "ON_ACCENT", "help-icon": "HELP_ICON",
             "info-bg": "INFO_BG", "info-line": "INFO_LINE", "warn-bg": "WARN_BG", "warn-line": "WARN_LINE",
             "ok-bg": "OK_BG", "ok-line": "OK_LINE", "err-bg": "ERR_BG", "err-line": "ERR_LINE"}
    body = " ".join(f"--na-{k}: {p[v]};" for k, v in pairs.items())
    return f":root {{ color-scheme: {m}; {body} }}"


_CSS_RULES = """
/* ---- app frame (colours come only from the --na-* variables above) ---- */
.stApp, div[data-testid="stApp"] { background: var(--na-bg); color: var(--na-text); }
header[data-testid="stHeader"] { background: transparent; }
section[data-testid="stSidebar"], section[data-testid="stSidebar"] > div { background: var(--na-sidebar); }
section[data-testid="stSidebar"] { border-right: 1px solid var(--na-grid); }
div[data-testid="stMainBlockContainer"] { padding-top: 3.2rem; padding-bottom: 5rem; }
div[data-testid="stMain"] div[data-testid="stVerticalBlock"] { gap: 1.25rem; }
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] { gap: 1.1rem; }
/* ---- headings: title > section > subsection ---- */
div[data-testid="stHeading"] h1, div[data-testid="stHeading"] h2, div[data-testid="stHeading"] h3,
div[data-testid="stHeading"] h4 { color: var(--na-text); }
div[data-testid="stHeading"] h1 { font-size: 2.4rem; font-weight: 700; letter-spacing: -0.01em; line-height: 1.2;
  padding: 0 0 0.35rem 0; margin: 0; }
div[data-testid="stHeading"] h2 { font-size: 1.6rem; font-weight: 700; line-height: 1.3; padding: 1.6rem 0 0.4rem 0;
  margin: 0; border-bottom: 1px solid var(--na-grid); }
div[data-testid="stHeading"] h3 { font-size: 1.2rem; font-weight: 600; line-height: 1.35; padding: 1.6rem 0 0.35rem 0; margin: 0; }
div[data-testid="stHeading"] h4 { font-size: 1.02rem; font-weight: 600; padding: 0.8rem 0 0.1rem 0; margin: 0; }
.na-section { font-size: 1.6rem; font-weight: 700; line-height: 1.3; color: var(--na-text);
  border-bottom: 1px solid var(--na-grid); padding: 2rem 0 0.5rem 0; margin: 0.8rem 0 0.7rem 0; }
.na-section::before { content: ""; display: inline-block; width: 0.28rem; height: 1.05em; background: var(--na-accent);
  border-radius: 2px; margin-right: 0.6rem; vertical-align: -0.12em; }
section[data-testid="stSidebar"] .na-section { font-size: 1.15rem; padding: 1.3rem 0 0.4rem 0; margin: 0.4rem 0 0.4rem 0; }
.na-sub { font-size: 1.2rem; font-weight: 600; line-height: 1.35; color: var(--na-text); padding: 1.6rem 0 0.35rem 0; }
section[data-testid="stSidebar"] .na-sub { font-size: 1.05rem; padding: 1rem 0 0.2rem 0; }
/* ---- body text ---- */
div[data-testid="stMarkdownContainer"], div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li,
div[data-testid="stMarkdownContainer"] span { color: var(--na-text); }
div[data-testid="stMarkdownContainer"] p, div[data-testid="stMarkdownContainer"] li { font-weight: 400; }
div[data-testid="stMarkdownContainer"] strong { font-weight: 600; }
div[data-testid="stMarkdownContainer"] a { color: var(--na-accent-text); }
div[data-testid="stMarkdownContainer"] code { color: var(--na-accent-text); background: var(--na-node); }
div[data-testid="stMarkdownContainer"] p { line-height: 1.65; margin-bottom: 0.8rem; }
div[data-testid="stMarkdownContainer"] li { line-height: 1.6; margin-bottom: 0.4rem; }
div[data-testid="stMarkdownContainer"] ul, div[data-testid="stMarkdownContainer"] ol { margin-bottom: 0.9rem; }
div[data-testid="stCaptionContainer"] { line-height: 1.55; margin-top: 0.15rem; margin-bottom: 0.5rem; }
div[data-testid="stCaptionContainer"], div[data-testid="stCaptionContainer"] p, div[data-testid="stCaptionContainer"] span {
  font-size: 0.88rem; color: var(--na-muted); }
.na-note { font-size: 0.86rem; color: var(--na-muted); line-height: 1.55; margin: 0.15rem 0 0.9rem 0; }
.na-desc { font-size: 0.9rem; font-weight: 400; color: var(--na-muted); line-height: 1.55; margin: 0.1rem 0 0.15rem 0; }
.na-tech { font-size: 0.8rem; font-weight: 400; color: var(--na-tech); line-height: 1.5; margin: 0 0 1.1rem 0; }
.na-tech code, .na-desc code { font-weight: 400; font-size: 0.8rem; color: var(--na-tech); background: transparent; padding: 0; }
hr { border-color: var(--na-grid); }
/* ---- sidebar navigation ---- */
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] { color: var(--na-text); }
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] span { color: var(--na-text); }
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover { background: var(--na-hover); }
section[data-testid="stSidebar"] a[data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--na-active); }
div[data-testid="stSidebarNav"] { border-color: var(--na-grid); }
button[data-testid="stBaseButton-headerNoPadding"], button[data-testid="stSidebarCollapseButton"] { color: var(--na-muted); }
/* ---- controls ---- */
div[data-testid="stWidgetLabel"], div[data-testid="stWidgetLabel"] p, label[data-testid="stWidgetLabel"] p {
  font-size: 0.95rem; font-weight: 600; margin-bottom: 0.35rem; color: var(--na-text); }
div[data-testid="stSlider"], div[data-testid="stSelectSlider"] { padding-bottom: 0.2rem; }
div[data-testid="stRadio"] label p, div[data-testid="stCheckbox"] label p, div[data-testid="stToggle"] label p {
  font-weight: 400; color: var(--na-text); }
div[data-testid="stTooltipIcon"] svg, div[data-testid="stTooltipHoverTarget"] svg { color: var(--na-muted); }
div[data-baseweb="select"] > div, div[data-baseweb="input"], div[data-baseweb="base-input"],
div[data-baseweb="textarea"] { background: var(--na-input); border-color: var(--na-grid); color: var(--na-text); }
div[data-baseweb="select"] *, div[data-baseweb="input"] input { color: var(--na-text); }
div[data-baseweb="select"] svg { fill: var(--na-muted); }
div[data-baseweb="popover"] > div, div[data-baseweb="popover"] ul, div[data-baseweb="menu"] {
  background: var(--na-input); color: var(--na-text); border-color: var(--na-grid); }
div[data-baseweb="popover"] li, div[data-baseweb="popover"] li * { color: var(--na-text); }
div[data-testid="stSelectbox"] [role="group"], div[data-testid="stMultiSelect"] [role="group"] { background: var(--na-input);
  border: 1px solid var(--na-grid); border-radius: 0.5rem; color: var(--na-text); }
div[data-testid="stSelectbox"] input, div[data-testid="stMultiSelect"] input { color: var(--na-text); -webkit-text-fill-color: var(--na-text);
  background: transparent; }
div[data-testid="stSelectbox"] button, div[data-testid="stMultiSelect"] button { color: var(--na-muted); background: transparent; }
div[data-testid$="VirtualDropdown"], div[role="listbox"] { background: var(--na-input); color: var(--na-text); border-radius: 0.5rem; }
div[data-testid$="VirtualDropdown"] { border: 1px solid var(--na-grid); box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18); }
[role="option"], [role="option"] * { color: var(--na-text); }
[role="option"]:hover, [role="option"][data-focused="true"], [role="option"][data-selected="true"] { background: var(--na-hover); }
div[data-baseweb="popover"] li:hover, div[data-baseweb="popover"] li[aria-selected="true"] { background: var(--na-hover); }
div[data-testid="stPopoverBody"], div[data-testid="stTooltipContent"] { background: var(--na-input); color: var(--na-text);
  border: 1px solid var(--na-grid); }
div[data-testid="stPopoverBody"] p, div[data-testid="stPopoverBody"] span, div[data-testid="stTooltipContent"] * {
  color: var(--na-text); }
button[kind="secondary"], button[data-testid="stBaseButton-secondary"], button[data-testid="stBaseButton-secondaryFormSubmit"],
div[data-testid="stDownloadButton"] button { background: var(--na-input); color: var(--na-text); border: 1px solid var(--na-grid); }
button[data-testid="stBaseButton-secondary"] p, div[data-testid="stDownloadButton"] button p { color: var(--na-text); }
button[data-testid="stBaseButton-secondary"]:hover, div[data-testid="stDownloadButton"] button:hover {
  border-color: var(--na-accent); color: var(--na-accent-text); }
button[data-testid="stBaseButton-secondary"]:disabled { opacity: 0.5; }
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--na-accent); border: 1px solid var(--na-accent); }
button[data-testid="stBaseButton-primary"] p, button[data-testid="stBaseButton-primaryFormSubmit"] p { color: var(--na-on-accent); font-weight: 600; }
div[data-testid="stButtonGroup"] button { background: var(--na-input); color: var(--na-text); border-color: var(--na-grid); }
div[data-testid="stButtonGroup"] button p { color: var(--na-text); }
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] { background: var(--na-active);
  border-color: var(--na-accent); }
div[data-testid="stSliderThumbValue"], div[data-testid="stSliderTickBarMin"], div[data-testid="stSliderTickBarMax"] {
  color: var(--na-accent-text); }
div[data-testid="stExpander"] { margin: 0; border-color: var(--na-grid); background: transparent; }
div[data-testid="stExpander"] details { border-color: var(--na-grid); }
div[data-testid="stElementContainer"]:has(> div[data-testid="stExpander"]) { margin-bottom: -0.55rem; }
div[data-testid="stExpander"] summary { display: flex; align-items: center; min-height: 2.75rem; padding: 0.3rem 1rem;
  font-weight: 500; color: var(--na-text); }
div[data-testid="stExpander"] summary:hover { background: var(--na-hover); }
div[data-testid="stExpander"] summary p, div[data-testid="stExpander"] summary span { margin: 0; line-height: 1.4; color: var(--na-text); }
div[data-testid="stExpander"] summary svg { color: var(--na-muted); fill: var(--na-muted); }
/* simulation timeline (custom component) and charts: clear separation from neighbouring content */
div[data-testid="stElementContainer"]:has(iframe[data-testid="stCustomComponentV1"]) { margin: 1.6rem 0 2.2rem 0; }
div[data-testid="stElementContainer"]:has(div[data-testid="stSlider"]) + div[data-testid="stElementContainer"] { margin-top: 0.4rem; }
div[data-testid="stExpander"] details[open] div[data-testid="stExpanderDetails"] { padding: 0.6rem 1rem 1.2rem 1rem; }
/* multiselect chips: wrap onto several lines and show the full label instead of one clipped, scrolling row */
div[data-testid="stMultiSelectTagsContainer"] { flex-wrap: wrap; overflow: visible; height: auto; max-height: none; gap: 0.3rem; }
div[data-testid="stMultiSelectTagsContainer"] span[data-tag] { flex-shrink: 0; max-width: 100%; height: auto; min-height: 1.75rem; overflow: visible; }
div[data-testid="stMultiSelectTagsContainer"] span[data-tag] > span[title] { white-space: normal; overflow: visible;
  text-overflow: clip; line-height: 1.35; padding: 0.15rem 0; }
div[data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stForm"] { border-color: var(--na-grid); }
div[data-testid="stAlert"] { margin: 0.3rem 0 0.6rem 0; }
div[data-testid="stAlertContainer"] { border: 1px solid var(--na-grid); }
div[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: var(--na-info-bg); border-color: var(--na-info-line); }
div[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: var(--na-warn-bg); border-color: var(--na-warn-line); }
div[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: var(--na-ok-bg); border-color: var(--na-ok-line); }
div[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: var(--na-err-bg); border-color: var(--na-err-line); }
div[data-testid="stAlertContainer"] p, div[data-testid="stAlertContainer"] li, div[data-testid="stAlertContainer"] strong,
div[data-testid="stAlertContainer"] em { color: var(--na-text); }
label[data-testid="stRadioOption"]:not([data-selected="true"]) > div > div:first-child { background: var(--na-input) !important;
  border-color: var(--na-muted) !important; }
label[data-testid="stRadioOption"]:not([data-selected="true"]) > div > div:first-child > div { background: transparent !important; }
div[data-testid="stCheckbox"] label:not(:has(input:checked)) > div:first-of-type:not([data-testid]) { background: var(--na-input) !important;
  border: 1px solid var(--na-muted) !important; }
span[data-testid="stTooltipIcon"] *, div[data-testid="stTooltipIcon"] * { color: var(--na-muted); opacity: 1; }
[data-testid="stTooltipIcon"] svg { stroke: var(--na-help-icon) !important; }
[data-testid="stSidebarCollapseButton"] *, [data-testid="stSidebarCollapsedControl"] * { color: var(--na-muted); opacity: 1; }
div[data-testid="stSpinner"] * { color: var(--na-muted); }
/* ---- figures, tables, badges ---- */
div[data-testid="stPlotlyChart"] { margin: 0.9rem 0 0.7rem 0; }
.na-badge { display: inline-block; padding: 0.15rem 0.6rem; border-radius: 0.6rem; font-size: 0.8rem; font-weight: 600;
  border: 1px solid var(--na-grid); background: var(--na-panel); margin: 0.1rem 0.4rem 0.3rem 0; color: var(--na-text); }
.na-ref { color: var(--na-ref); }
.na-alt { color: var(--na-alt); }
div[data-testid="stMetric"] { background: var(--na-panel); border: 1px solid var(--na-grid); border-radius: 0.5rem;
  padding: 0.7rem 0.9rem; }
div[data-testid="stMetricLabel"] p { color: var(--na-muted); font-size: 0.85rem; }
div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] div { color: var(--na-text); }
div[data-testid="stMetricDelta"], div[data-testid="stMetricDelta"] div { color: var(--na-muted); }
.na-table-wrap { overflow: auto; border: 1px solid var(--na-grid); border-radius: 0.5rem; background: var(--na-panel); margin: 0.4rem 0; }
table.na-table { width: 100%; border-collapse: collapse; font-size: 0.86rem; color: var(--na-text); }
table.na-table th { position: sticky; top: 0; background: var(--na-node); color: var(--na-muted); font-weight: 600; text-align: left;
  padding: 0.5rem 0.7rem; border-bottom: 1px solid var(--na-grid); vertical-align: bottom; }
table.na-table td { padding: 0.45rem 0.7rem; border-bottom: 1px solid var(--na-grid); vertical-align: top; }
table.na-table tr:last-child td { border-bottom: none; }
table.na-table td.num, table.na-table th.num { text-align: right; font-variant-numeric: tabular-nums; }
pre.na-code { margin: 0.4rem 0; padding: 0.8rem 1rem; max-height: 22rem; overflow: auto; background: var(--na-panel);
  border: 1px solid var(--na-grid); border-radius: 0.5rem; color: var(--na-text); font-size: 0.8rem; line-height: 1.5; }
.na-toggle-label { font-size: 0.8rem; color: var(--na-muted); margin: 0 0 0.25rem 0; letter-spacing: 0.04em; text-transform: uppercase; }
"""


def build_css(m: str | None = None) -> str:
    m = m or mode()
    return f"<style>\n{_vars_block(m)}\n{_CSS_RULES}</style>"


def apply_css() -> None:
    """Write the single stylesheet for the active mode. Called once per rerun from `streamlit_app.py`."""
    import streamlit as st
    st.markdown(build_css(), unsafe_allow_html=True)


# --------------------------------------------------------------------------------------------- mode selection
def init_theme() -> str:
    """Set the session's mode once: an explicit `?theme=light|dark` link wins, otherwise Dark. Later reruns, page
    changes and simulation runs keep whatever is in session state."""
    import streamlit as st
    if st.session_state.get(STATE_KEY) not in MODES:
        want = None
        try:
            want = st.query_params.get("theme")
        except Exception:
            pass
        st.session_state[STATE_KEY] = want if want in MODES else DEFAULT_MODE
    return st.session_state[STATE_KEY]


def set_mode(m: str) -> None:
    import streamlit as st
    if m in MODES:
        st.session_state[STATE_KEY] = m
        try:
            st.query_params["theme"] = m  # lets a browser refresh or a shared link reopen in the same mode
        except Exception:
            pass


def _on_toggle() -> None:
    import streamlit as st
    choice = st.session_state.get("na_theme_choice")
    if choice:
        set_mode("light" if choice.endswith("Light") else "dark")


def theme_toggle() -> None:
    """The Light / Dark switch (sidebar, above every page's own controls)."""
    import streamlit as st
    cur = mode()
    st.markdown('<div class="na-toggle-label">Appearance</div>', unsafe_allow_html=True)
    options = ["\u263E Dark", "\u2600 Light"]
    st.segmented_control("Appearance", options, default=options[1] if cur == "light" else options[0], required=True,
                         key="na_theme_choice", on_change=_on_toggle, label_visibility="collapsed",
                         help="Switch between Dark and Light mode. The choice is kept while you move between pages and rerun simulations.")


# --------------------------------------------------------------------------------------------- small HTML helpers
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


def _cell(v, fmt: str) -> tuple[str, bool]:
    """(escaped text, is_numeric)."""
    if v is None:
        return "", False
    if isinstance(v, bool):
        return ("yes" if v else "no"), False
    if isinstance(v, int):
        return str(v), True
    if isinstance(v, float):
        return ("" if v != v else fmt.format(v)), True
    return _html.escape(str(v)), False


def table(df, fmt: str = "{:.6g}", max_height: str | None = None) -> None:
    """Theme-aware table. Replaces `st.dataframe`, whose canvas grid cannot follow the app's Light/Dark switch. Every
    column heading and cell is shown in full (wrapping), numbers are right-aligned, long tables scroll inside the box."""
    import streamlit as st
    cols = list(df.columns)
    numeric = {c: all(isinstance(v, (int, float)) and not isinstance(v, bool) or v is None for v in df[c]) and len(df) > 0
               for c in cols}
    head = "".join(f'<th class="{"num" if numeric[c] else ""}">{_html.escape(str(c))}</th>' for c in cols)
    body = []
    for row in df.itertuples(index=False):
        cells = []
        for c, v in zip(cols, row):
            txt, is_num = _cell(v, fmt)
            cells.append(f'<td class="{"num" if numeric[c] else ""}">{txt}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    style = f' style="max-height:{max_height}"' if max_height else ""
    st.html(f'<div class="na-table-wrap"{style}><table class="na-table"><thead><tr>{head}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table></div>')


def code_block(text: str) -> None:
    """Theme-aware preformatted block (replaces st.code / st.json for reproducibility records)."""
    import streamlit as st
    st.html(f'<pre class="na-code">{_html.escape(text)}</pre>')

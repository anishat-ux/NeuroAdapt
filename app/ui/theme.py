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
import re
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
                exponentformat="power")  # 10⁻⁸ as elsewhere in the app; never SI prefixes ("10µ" would suggest physical units)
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
    body += " " + " ".join(f"--na-f-{k}: {v};" for k, v in FAMILY[m].items())   # variable-family colours (architecture diagram)
    return f":root {{ color-scheme: {m}; {body} }}"


_CSS_RULES = """
/* ---- model architecture diagram (section A): colours only from --na-* variables ---- */
.na-arch-wrap { container-type: inline-size; width: 100%; margin: 0.4rem 0 1rem 0; }
.na-arch { position: relative; width: 100%; display: none; font-size: clamp(10px, 1.42cqw, 15px); line-height: 1.2; }
.na-arch.wide { display: block; }
@container (max-width: 700px) {
  .na-arch.wide { display: none; }
  .na-arch.tall { display: block; font-size: clamp(10.5px, 3.3cqw, 15px); }
}
.na-arch-hint { display: none; font-size: 0.84rem; color: var(--na-muted); margin: 0 0 0.5rem 0; padding: 0.4rem 0.6rem; border-left: 3px solid var(--na-accent); background: var(--na-info-bg); border-radius: 4px; }
@container (max-width: 700px) { .na-arch-hint { display: block; } }
.na-arch svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
.na-arch p { margin: 0; padding: 0; line-height: 1.15; }
.na-arch .pbg { fill: color-mix(in srgb, var(--c) 8%, var(--na-panel)); stroke: color-mix(in srgb, var(--c) 50%, transparent); stroke-width: 1.2; }
.na-arch .pnl.dim { opacity: 0.5; }
.na-arch .ill .proc { fill: none; stroke: var(--c); stroke-width: 2.4; stroke-linecap: round; opacity: 0.38; }
.na-arch .ill .proc.thin { stroke-width: 1.3; }
.na-arch .ill .cellbody { fill: color-mix(in srgb, var(--c) 30%, var(--na-panel)); stroke: var(--c); stroke-width: 1.4; opacity: 0.72; }
.na-arch .ill .dot { fill: var(--c); opacity: 0.5; }
.na-arch .ill .dot.k1 { opacity: 0.26; }
.na-arch .seg { fill: none; stroke: var(--c); stroke-width: 2.2; opacity: 0.8; }
.na-arch .seg.off { stroke-dasharray: 6 5; opacity: 0.9; }
.na-arch .seg.dim { opacity: 0.1; }
.na-arch .seg.hl { stroke-width: 3.8; opacity: 1; }
.na-arch .route { fill: none; stroke: var(--na-text); stroke-width: 2.6; stroke-linecap: round; stroke-dasharray: 1 6; opacity: 0.95; }
.na-arch .pt { position: absolute; font-weight: 600; font-size: 0.92em; color: color-mix(in srgb, var(--c) 62%, var(--na-text)); line-height: 1.15; }
.na-arch .nd { position: absolute; box-sizing: border-box; display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; border-radius: 10px; background: var(--na-panel); border: 1.8px solid var(--c); padding: 0.1em 0.2em; overflow: hidden; }
.na-arch .nd .katex { font-size: 1.2em; }
.na-arch .nd .cap { font-size: 0.74em; color: var(--na-muted); line-height: 1.1; margin-top: 0.1em; }
.na-arch .nd.hub { border: 4px double var(--c); border-radius: 16px; }
.na-arch .nd.hub .katex { font-size: 1.05em; }
.na-arch .nd.ext { border: 1.8px dashed var(--na-accent); border-radius: 999px; background: color-mix(in srgb, var(--na-accent) 8%, var(--na-panel)); }
.na-arch .dq { position: absolute; box-sizing: border-box; display: flex; align-items: center; justify-content: center; font-size: 0.9em;
  border: 1.4px dotted var(--c); border-radius: 999px; background: color-mix(in srgb, var(--c) 7%, var(--na-panel)); overflow: visible; padding-top: 0.12em; }
.na-arch .nd.dim, .na-arch .dq.dim, .na-arch .pt.dim, .na-arch .bd.dim { opacity: 0.4; }
.na-arch .nd.sel { box-shadow: 0 0 0 3px color-mix(in srgb, var(--na-accent) 60%, transparent); }
.na-arch .bd { position: absolute; box-sizing: border-box; z-index: 3; display: flex; flex-direction: column; align-items: center; justify-content: center;
  text-align: center; font-size: 0.7em; line-height: 1.1; border: 1.3px dashed var(--na-warn-line); border-radius: 8px;
  background: var(--na-panel); color: var(--na-text); padding: 0.1em 0.3em; }
.na-arch .bd .bt { font-weight: 600; color: var(--na-alt); }
.na-arch .bd .katex { font-size: 1em; }
.na-lg { display: flex; flex-wrap: wrap; gap: 0.5rem 1.4rem; margin: 0.2rem 0 0.8rem 0; font-size: 0.86rem; color: var(--na-muted); }
.na-lg .it { display: inline-flex; align-items: center; gap: 0.5rem; }
.na-lg .sw { display: inline-flex; align-items: center; justify-content: center; min-width: 2.4rem; height: 1.7rem; box-sizing: border-box; padding: 0 0.35rem; background: var(--na-panel); color: var(--na-text); }
.na-lg .sw p { margin: 0; }
.na-lg .sw.pn { border: 1.2px solid var(--na-grid); border-radius: 8px; background: color-mix(in srgb, var(--na-f-calcium) 12%, var(--na-panel)); }
.na-lg .sw.st { border: 1.8px solid var(--na-f-calcium); border-radius: 8px; }
.na-lg .sw.dv { border: 1.4px dotted var(--na-f-calcium); border-radius: 999px; }
.na-lg .sw.md { border: 4px double var(--na-f-d2); border-radius: 10px; }
.na-lg .sw.ex { border: 1.8px dashed var(--na-accent); border-radius: 999px; }
.na-lg svg { width: 2.6rem; height: 1rem; }
.na-lg svg path { fill: none; stroke: var(--na-text); stroke-width: 2.2; }
.na-lg svg path.off { stroke-dasharray: 6 5; }
.na-badge { display: inline-block; padding: 0.08rem 0.55rem; border-radius: 999px; font-size: 0.78rem; font-weight: 600; border: 1.2px solid var(--na-accent); color: var(--na-accent-text); background: color-mix(in srgb, var(--na-accent) 10%, transparent); margin-right: 0.4rem; }
.na-badge.obs { border-color: var(--na-warn-line); color: var(--na-alt); background: var(--na-warn-bg); }
.na-badge.off { border: 1.2px dashed var(--na-grid); color: var(--na-muted); background: transparent; }
.na-matrix-wrap { overflow-x: auto; max-width: 100%; margin: 0.3rem 0 0.4rem 0; }
.na-matrix { border-collapse: separate; border-spacing: 3px; margin: 0 auto; font-size: 0.9rem; width: auto !important; min-width: 0 !important; table-layout: auto; }  /* the generic wide-table min-width must not apply to this compact grid */
.na-matrix th { font-weight: 600; color: var(--na-muted); padding: 0.25rem 0.5rem; text-align: center; white-space: nowrap; }
.na-matrix th.corner { width: 1px; padding: 0; }
.na-matrix th.rowh { text-align: right; width: 1px; }
.na-matrix td.c { min-width: clamp(2rem, 4.5vw, 3.2rem); height: 2.1rem; padding: 0 0.2rem; text-align: center; border-radius: 6px; border: 1.2px solid var(--na-grid); color: var(--na-text); }
.na-matrix td.c.none { border-color: transparent; background: color-mix(in srgb, var(--na-grid) 25%, transparent); }
.na-matrix td.c.active { background: color-mix(in srgb, var(--na-accent) 26%, var(--na-panel)); border-color: var(--na-accent); font-weight: 600; }
.na-matrix td.c.mixed { background: color-mix(in srgb, var(--na-accent) 16%, var(--na-panel)); border: 1.6px dashed var(--na-accent); font-weight: 600; }
.na-matrix td.c.disabled { background: transparent; border: 1.6px dashed var(--na-muted); color: var(--na-muted); font-weight: 600; }
.na-matrix td.c.diag:not(.none) { box-shadow: inset 0 0 0 2px color-mix(in srgb, var(--na-text) 14%, transparent); }
.na-card { border: 1px solid var(--na-grid); border-radius: 10px; background: var(--na-panel); padding: 0.6rem 0.8rem; height: 100%; }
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
.na-section p, .na-sub p, .na-desc p, .na-tech p, .na-note p { margin: 0; font: inherit; line-height: inherit; }
/* the blank lines that let KaTeX render inside these blocks wrap the text in <p>: keep it inheriting the block's type */
div[data-testid="stMarkdownContainer"] :is(.na-section, .na-sub, .na-desc, .na-tech, .na-note) p {
  margin: 0; font: inherit; line-height: inherit; }
div[data-testid="stMarkdownContainer"] :is(.na-section, .na-sub) p { display: inline; font-weight: inherit; }
div[data-testid="stMarkdownContainer"] .na-section p, div[data-testid="stMarkdownContainer"] .na-sub p { color: var(--na-text); }
div[data-testid="stMarkdownContainer"] .na-desc p, div[data-testid="stMarkdownContainer"] .na-note p { color: var(--na-muted); }
div[data-testid="stMarkdownContainer"] .na-tech p { color: var(--na-tech); }
.katex { font-size: 1.05em; }
.na-tech .katex, .na-desc .katex { font-size: 1em; }
/* display equations: Streamlit typesets `$$...$$` as one unbreakable inline formula, so the wrapper scrolls it sideways
   on narrow screens instead of letting it run out of its container */
div[data-testid="stMarkdownContainer"] .na-eq { margin: 0.5rem 0 0.9rem 0; padding: 0.2rem 0 0.35rem 0; overflow-x: auto; overflow-y: hidden; max-width: 100%; }
div[data-testid="stMarkdownContainer"] .na-eq p { margin: 0; line-height: 1.5; white-space: nowrap; }
div[data-testid="stMarkdownContainer"] .na-eq .na-alias-note p { white-space: normal; font-size: 0.82rem; color: var(--na-muted); margin-top: 0.15rem; }
.katex { white-space: nowrap; }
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
/* an open expander's header: Streamlit paints it with a fixed dark colour that ignores Light mode; keep it on the theme */
div[data-testid="stExpander"] details[open] > summary { background: var(--na-panel); }
div[data-testid="stExpander"] details[open] > summary:hover { background: var(--na-hover); }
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
div[data-testid="stMarkdownContainer"] table { width: 100%; border-collapse: collapse; font-size: 0.86rem; color: var(--na-text);
  border: 1px solid var(--na-grid); border-radius: 0.5rem; background: var(--na-panel); margin: 0.4rem 0 0.8rem 0; }
div[data-testid="stMarkdownContainer"] table th { background: var(--na-node); color: var(--na-muted); font-weight: 600; text-align: left;
  padding: 0.5rem 0.7rem; border: 0; border-bottom: 1px solid var(--na-grid); vertical-align: bottom; }
div[data-testid="stMarkdownContainer"] table td { padding: 0.45rem 0.7rem; border: 0; border-bottom: 1px solid var(--na-grid);
  vertical-align: top; color: var(--na-text); }
div[data-testid="stMarkdownContainer"] table tr:last-child td { border-bottom: none; }
/* wide tables scroll sideways inside their own box instead of being crushed to one word per line or clipped */
div:has(> table) { overflow-x: auto; max-width: 100%; }
table:has(th:nth-child(4)) { min-width: 36rem; }
table:has(th:nth-child(6)) { min-width: 48rem; }
table:has(th:nth-child(8)) { min-width: 60rem; }
table th, table td { overflow-wrap: break-word; }
/* pills (e.g. the glial presets): wrap onto several lines and show the whole label instead of one clipped, scrolling row */
div[data-testid="stButtonGroup"] :has(> button[data-variant="pills"]) { flex-wrap: wrap; overflow: visible; gap: 0.4rem; }
button[data-variant="pills"] { white-space: normal; height: auto; min-height: 2rem; overflow: visible; text-align: left; max-width: 100%;
  flex: 0 1 auto; padding-top: 0.25rem; padding-bottom: 0.25rem; }
button[data-variant="pills"] div[data-testid="stMarkdownContainer"] p { white-space: normal; text-align: left; margin: 0; }
div[data-testid="stMarkdownContainer"] table td[style*="right"], div[data-testid="stMarkdownContainer"] table th[style*="right"] {
  font-variant-numeric: tabular-nums; }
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
_EXTRA_LABELS = {"eps": ("Input pulse $\\varepsilon$ on/off", "Input pulse <i>ε</i> on/off"),
                 "u": ("Cortical drive $u$", "Cortical drive <i>u</i>")}


def label(name: str) -> str:
    """Variable label with its symbol typeset as KaTeX (markdown, widget labels, pills, tables)."""
    from app.core.variables import BY_NAME
    v = BY_NAME.get(name)
    return v.math_label if v is not None else _EXTRA_LABELS.get(name, (name, name))[0]


def plotly_label(name: str) -> str:
    """Variable label for Plotly (italic symbol, subscripts, Greek letters)."""
    from app.core.variables import BY_NAME
    v = BY_NAME.get(name)
    return v.html_label if v is not None else _EXTRA_LABELS.get(name, (name, name))[1]


def _html_kw(rendered: str, kw: dict) -> dict:
    """A display equation travels in a `<div class="na-eq">` wrapper (see `MathText.render`), which markdown only keeps when
    HTML is allowed. The text is produced by this app (code, registry, run records), never typed by a visitor."""
    if 'class="na-eq"' in rendered:
        return {**kw, "unsafe_allow_html": True}
    return kw


def md(text: str, **kw) -> None:
    """`st.markdown` with the application's math rendering (`[[symbol]]` tokens, linked identifiers, KaTeX)."""
    import streamlit as st
    from app.core import mathtext as MT
    out = MT.render(text)
    st.markdown(out, **_html_kw(out, kw))


def caption(text: str, **kw) -> None:
    import streamlit as st
    from app.core import mathtext as MT
    out = MT.render(text)
    st.caption(out, **_html_kw(out, kw))


def subheader(text: str, **kw) -> None:
    import streamlit as st
    from app.core import mathtext as MT
    out = MT.render(text)
    st.subheader(out, **_html_kw(out, kw))


def _alert(kind: str, text: str, **kw) -> None:
    import streamlit as st
    from app.core import mathtext as MT
    out = MT.render(text)
    getattr(st, kind)(out, **_html_kw(out, kw))


def info(text: str, **kw) -> None:
    _alert("info", text, **kw)


def warning(text: str, **kw) -> None:
    _alert("warning", text, **kw)


def success(text: str, **kw) -> None:
    _alert("success", text, **kw)


def error(text: str, **kw) -> None:
    _alert("error", text, **kw)


def _block(cls: str, text: str) -> None:
    """Styled block whose text is real markdown (so KaTeX renders): the blank lines make the HTML wrapper a block and
    let the markdown inside be parsed."""
    import streamlit as st
    from app.core import mathtext as MT
    st.markdown(f'<div class="{cls}">\n\n{MT.render(text)}\n\n</div>', unsafe_allow_html=True)


def section(title: str) -> None:
    """Section heading (second level of the hierarchy: page title > section > subsection)."""
    _block("na-section", title)


def subsection(title: str) -> None:
    """Subsection heading, for places where `st.subheader` cannot be used (e.g. inside HTML blocks)."""
    _block("na-sub", title)


def desc(text: str) -> None:
    """Secondary, readable description under a heading or control."""
    _block("na-desc", text)


def tech(text: str) -> None:
    """Subtle technical annotation (unit, range, default, symbol)."""
    _block("na-tech", text)


def note(text: str) -> None:
    """Muted note under a control."""
    _block("na-note", text)


def _md_cell(v, fmt: str) -> tuple[str, bool]:
    """(markdown text, is_numeric). Pipes are escaped so they cannot split a cell; math (`$...$`) passes through."""
    from app.core import mathtext as MT
    if v is None:
        return "", False
    if isinstance(v, bool):
        return ("yes" if v else "no"), False
    if isinstance(v, int):
        return str(v), True
    if isinstance(v, float):
        if v != v:
            return "", True
        s = fmt.format(v)
        m = re.fullmatch(r"(-?[\d.]+)e([-+]?\d+)", s)                        # 4.938e-06 -> 4.938 × 10⁻⁶, typeset like the rest of the app
        return (f"${m.group(1)}\\times10^{{{int(m.group(2))}}}$" if m else s), True
    txt = MT.render(str(v), block=False).replace("\n", " ")
    return re.sub(r"(?<!\\)\|", r"\\|", txt), False


def table(df, fmt: str = "{:.6g}", max_height: str | None = None) -> None:
    """Theme-aware table rendered as a markdown table, so every cell and heading can contain KaTeX (symbols, units,
    equations). Replaces `st.dataframe`, whose canvas grid can neither follow the Light/Dark switch nor typeset math.
    Numbers are right-aligned; a long table scrolls inside a fixed-height box (`max_height`, in rem)."""
    import streamlit as st
    from app.core import mathtext as MT
    cols = list(df.columns)
    numeric = {c: len(df) > 0 and all(isinstance(v, (int, float)) and not isinstance(v, bool) or v is None for v in df[c])
               for c in cols}
    head = "| " + " | ".join(MT.render(str(c)).replace("|", r"\|") for c in cols) + " |"
    rule = "| " + " | ".join("---:" if numeric[c] else "---" for c in cols) + " |"
    body = ["| " + " | ".join(_md_cell(v, fmt)[0] for v in row) + " |" for row in df.itertuples(index=False)]
    md = "\n".join([head, rule] + body)
    if max_height:
        px = int(float(max_height.replace("rem", "")) * 16)
        with st.container(height=px, border=True):
            st.markdown(md)
    else:
        st.markdown(md)


def code_block(text: str) -> None:
    """Theme-aware preformatted block for DATA (JSON reproducibility records), not for mathematics: its content is shown
    literally on purpose."""
    import streamlit as st
    st.html(f'<pre class="na-code">{_html.escape(text)}</pre>')

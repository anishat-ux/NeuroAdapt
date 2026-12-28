"""Scientific visualizations (Stage 4 Task 3): groups A-E for one run, Reference vs hypothetical altered condition.

Every trace is an engine output returned by the bridge; this page only selects what to show.
"""
import pandas as pd
import streamlit as st

from app.core import controls as C
from app.core import engine_bridge as eb
from app.core import variables as V
from app.core import wording as W
from app.ui import param_ui as PU
from app.core import mathtext as MT
from app.ui import theme as T
from app.ui.plots import RECOVERY_VARS, group_figure, recovery_figure
from app.ui.state import run_cached

SS = st.session_state
st.title("Results & Visualizations")
T.caption(f"{W.MODEL_STATUS} Model variables are not clinical biomarkers.")

# ------------------------------------------------------------------------------ which run
T.section("1 · Run shown")
has_explore = "ex_req" in SS
src = st.radio("Source", ["Last Explore Mode run", "Documented protocol + glial preset"],
               index=0 if has_explore else 1, horizontal=True, disabled=not has_explore,
               help=None if has_explore else "Run something in Explore Mode to use it here.")
if src == "Last Explore Mode run" and has_explore:
    req = SS["ex_req"]
else:
    c1, c3 = st.columns(2)
    pk = c1.selectbox("Protocol", [p.key for p in eb.named_protocols()],
                      format_func=lambda k: f"{k} ({eb.protocol_by_key(k).role})", key="viz_proto")
    Mv = c3.select_slider(PU.slider_label("M"), options=C.M_OPTIONS, value=0.0, key="viz_M",
                          format_func=lambda v: f"{v:+.2f}")
    # the presets get a full-width row of their own: their labels are long, and the pills wrap instead of being clipped
    pre = st.pills("Hypothetical glial preset", ["none"] + list(C.GLIAL_PRESETS), selection_mode="single", default="none",
                   key="viz_preset", format_func=lambda k: "none (Reference glia)" if k == "none" else C.preset_label(k)) or "none"
    ov = tuple(sorted(C.preset_values(pre).items())) if pre != "none" else ()
    req = eb.RunRequest.from_named(pk, M=float(Mv), overrides=ov)

ref = run_cached(req.reference())
alt = None if req.is_reference else run_cached(req)
if not ref.ok:
    T.error("Reference run failed: " + "; ".join(ref.errors))
    st.stop()
if alt is not None and not alt.ok:
    T.error("The hypothetical altered condition could not be simulated, so only the Reference is shown: "
             + "; ".join(alt.errors))
    alt = None
shown = alt or ref
p = dict(req.protocol)
T.md('<span class="na-badge na-ref">Reference — grey dashed</span>'
            + (f'<span class="na-badge na-alt">{MT.condition_label(alt.record)} — solid colour</span>' if alt else "")
            + f'<span class="na-badge">protocol {req.protocol_label}</span>', unsafe_allow_html=True)
T.caption(PU.protocol_sentence(p) + ".")
if req.protocol_label == "B":
    T.info(W.PROTOCOL_B)

# ------------------------------------------------------------------------------ group
T.section("2 · Visualization group")
gkey = st.segmented_control("Group", [g.key for g in V.GROUPS], default="A", required=True, key="viz_group",
                            format_func=lambda k: V.BY_GROUP[k].title, label_visibility="collapsed")
g = V.BY_GROUP[gkey]
T.caption("Display only: the group chooses which variables are plotted; it does not change the simulation. "
           "See Model Modules for what each group of parameters does to the model.")
with st.container(border=True):
    T.subheader(g.title)
    if gkey == "B":
        T.md(f'<span class="na-badge" style="color:{T.ACCENT_TEXT}">Ca is observational: no downstream effect '
                    '([[rho_A]] $= 0$)</span>', unsafe_allow_html=True)
    T.md(f"**What it shows.** {g.what}\n\n**Why it is in the model.** {g.why}\n\n"
                f"**Increase / decrease.** {g.direction}\n\n**Limitations.** {g.limits}")

c1, c2 = st.columns([3, 2])
names = c1.pills("Variables", list(g.variables), selection_mode="multi", default=list(g.default), key=f"viz_vars_{gkey}",
                 format_func=lambda n: V.BY_NAME[n].math_label) or []
mode = c2.radio("View", ["overlay", "difference"], horizontal=True, key="viz_mode", disabled=alt is None,
                format_func=lambda m: "Overlay (Reference vs altered)" if m == "overlay" else "Difference (altered $-$ Reference)",
                help="Difference needs a hypothetical altered condition.")
if alt is None:
    mode = "overlay"
t_end = float(shown.series["t"][-1])
windows = {"Full run": (0.0, t_end),
           "Pulse train (+12 h)": (max(shown.pulses[0][0] - 2.0, 0.0), min(shown.pulses[-1][1] + 12.0, t_end)),
           "Recovery period": (shown.recovery["t_L"], t_end)}
wsel = st.radio("Time window", list(windows), horizontal=True, key="viz_window")
t_range = windows[wsel]
T.caption(f"Model time in hours; run length {t_end:.2f} h; pulses at "
           + ", ".join(f"{a:g}–{b:g} h" for a, b in shown.pulses)
           + ". Hover a panel for exact values (t to 3 decimals). Dotted grey line = this condition's own baseline.")

fig, issues = group_figure(shown, names, reference=ref if alt else None, mode=mode, t_range=t_range,
                           height_per=165 if len(names) > 3 else 200)
for m in issues:
    T.warning(m)
st.plotly_chart(fig, width="stretch", theme=None, key=f"viz_fig_{gkey}")

# ------------------------------------------------------------------------------ recovery (group E)
if gkey == "E":
    T.section("Recovery trajectory (engine recovery analysis)")
    T.caption("Each panel: deviation from the condition's own baseline divided by the engine's scale [[s_x]] (peak excursion), "
               "log axis. Dotted line = the engine's tolerance band; solid vertical line = the engine's recovery time for that "
               "variable; dash-dot lines = end of the last pulse and the censoring limit ([[T_rec]] $- 24$ h confirmation interval). "
               f"Overall recovery requires every variable ({', '.join(MT.inline(v) for v in RECOVERY_VARS)}) to stay inside its band for $24$ h. "
               "Values below $10^{-8}$ are drawn at $10^{-8}$.")
    rfig, rissues = recovery_figure(shown, reference=ref if alt else None, t_range=t_range)
    for m in rissues:
        T.warning(m)
    st.plotly_chart(rfig, width="stretch", theme=None, key="viz_recovery")

    def _rec_col(r):
        out = {}
        for v in RECOVERY_VARS:
            pv = r.recovery["per_variable"][v]
            out[MT.inline(v)] = "unperturbed" if pv["unperturbed"] else ("censored" if pv["censored"] else f"{pv['t_rec']:.1f}")
        o = r.recovery["overall"]
        out["overall"] = "censored" if o["censored"] else f"{o['t_rec']:.1f} (limiting: {MT.inline(o['limiting_variable'])})"
        out["end state"] = r.end_class.get("label", "?")
        return out

    table = {"Reference": _rec_col(ref)} | ({"Hypothetical altered": _rec_col(alt)} if alt else {})
    T.md("Recovery time after the last pulse (h), from the engine")
    T.table(pd.DataFrame(table).rename_axis("quantity").reset_index())

# ------------------------------------------------------------------------------ definitions
with st.expander("Variable definitions, normalization and data sources"):
    T.md("Time is model time in hours. Every other quantity is a dimensionless model variable: "
                "'x Reference baseline' means normalized so the Reference resting value is 1; 'fraction (0-1)' is an "
                "occupancy or bounded fraction; 'dimensionless index' has no physical unit. None is a measured clinical "
                "biomarker.")
    T.table(pd.DataFrame([{"variable": V.BY_NAME[n].math_label, "engine name (code)": f"`{n}`", "kind": V.BY_NAME[n].kind,
                           "scale": MT.unit(V.BY_NAME[n].scale), "meaning": V.BY_NAME[n].meaning,
                           "equation": f"${V.BY_NAME[n].latex}$", "data source": V.BY_NAME[n].source}
                          for n in g.variables]))

"""Model Modules: what each module is wired to in the equations, and a live Reference-vs-modified comparison.
The documentation comes from `app.core.modules` (traced against equations.py / algebra.py). The comparison runs the real
engine twice through the bridge (Reference and the module's controls scaled by the chosen ratio) and subtracts the
engine's own outputs. No equation, value or output is created or adjusted here.
"""
import pandas as pd
import streamlit as st
from app.core import controls as C
from app.core import engine_bridge as eb
from app.core import modules as M
from app.core import param_guide as PG
from app.core import wording as W
from app.ui import theme as T
from app.ui.plots import group_figure
from app.ui.state import run_cached

st.title("Model Modules")
st.caption(f"{W.MODEL_STATUS} {W.REFERENCE}")
st.markdown("The Model Modules page explains the biological and mathematical mechanisms represented in NeuroAdapt. It "
            "allows users to investigate how changes to model parameters affect simulated trajectories and outcomes "
            "through comparisons with a reference configuration.")
st.markdown("The page has three parts: an overview of every module, a detailed description of the selected module, and a "
            "live Reference-versus-modified comparison run on the real simulation engine.")
# ------------------------------------------------------------------------------ what a module is
T.section("What a module is in NeuroAdapt")
st.markdown(
    "NeuroAdapt is one closed system of 12 coupled equations (E1–E12). It has no switches that turn a module on or off. "
    "A *module* is a group of controls that act on one biological process. Changing a module's controls changes the "
    "equations' inputs, and the effect spreads to whichever variables read the changed quantity.")
st.info("**Display-only selectors.** The *Variables shown* selector on Explore the Model and the *Group* selector on "
        "Results & Visualizations choose which variables are plotted. They never change the simulation, so selecting a "
        "different group there changes the graph, not the model. To see what a module does to the model, use the live "
        "comparison on this page.")

summary = pd.DataFrame([{
    "Module": m.title, "What the implementation does": m.status_label,
    "Controls": M.param_names(m), "Variables it acts on most directly": ", ".join(m.primary)} for m in M.MODULES])
st.dataframe(summary, hide_index=True, width="stretch")
st.caption("Verified by tracing the equations and by running the engine with each module's controls changed "
           "(Reference vs modified, below).")

# ------------------------------------------------------------------------------ one module in detail
T.section("Module details")
key = st.segmented_control("Module", [m.key for m in M.MODULES], default=M.MODULES[0].key, required=True, key="mod_pick",
                           label_visibility="collapsed")
mod = M.BY_KEY[key]
badge = {"protocol": "#FFD166", "parameters": "#4ADE80", "observational": "#38BDF8", "always_on": "#B388FF"}[mod.status]
with st.container(border=True):
    st.subheader("1 · Biological mechanism")
    st.markdown(mod.mechanism)
    st.subheader("2 · Mathematical implementation")
    st.markdown(mod.function)
    st.subheader("3 · Parameters involved")
    if mod.params:
        st.dataframe(pd.DataFrame([{
            "Parameter": PG.GUIDE[p].name, "Symbol": p, "Unit": PG.GUIDE[p].unit, "Registry default": PG.GUIDE[p].default,
            "Allowed range": f"{PG.GUIDE[p].bounds[0]:g} to {PG.GUIDE[p].bounds[1]:g}"} for p in mod.params]),
            hide_index=True, width="stretch")
    else:
        st.markdown("None: this module has no adjustable parameter.")
    st.markdown(f"**Equations affected.** {mod.equations}")
    st.subheader("4 · Expected observable effects")
    st.markdown(mod.expected)
    st.markdown(f"**Biological interpretation.** {mod.interpretation}")
    st.subheader("5 · Actual implementation status")
    st.markdown(f'<span class="na-badge" style="color:{badge}">{mod.status_label}</span>', unsafe_allow_html=True)
    st.markdown(mod.trace)
# ------------------------------------------------------------------------------ live comparison
T.section("Reference vs modified comparison")
if not mod.params:
    st.info(f"{mod.title} has no adjustable control, so there is nothing to compare. Its variables respond to the "
            "other modules; pick one of them above to see S and R change.")
    st.stop()
st.warning("**Exploratory sensitivity analysis.** Scaling a parameter here is a mathematical perturbation used to see how "
           "the outputs depend on it. It is not an experimentally validated biological activation or inhibition, and the "
           "factors are not physiological magnitudes.")
st.markdown("Both runs are computed by the actual simulation engine on the same protocol: the Reference with every "
            "frozen default, and the modified setting with only the selected controls scaled. Nothing is simulated "
            "separately for display. The differences you see depend on the controls you select, the factor, the protocol "
            "and the model equations, so they describe this model and not a measured system.")
T.subsection("1 · Choose what to scale")
c1, c2, c3 = st.columns([2, 2, 3])
pkey = c1.selectbox("Protocol", [p.key for p in eb.named_protocols()], key="mod_proto",
                    format_func=lambda k: f"{k} ({eb.protocol_by_key(k).role})")
direction = c2.radio("Scale selected controls", ["increase", "decrease"], horizontal=True, key="mod_dir",
                     format_func=lambda d: "Multiply by the factor" if d == "increase" else "Divide by the factor")
ratio = c3.select_slider("Factor", options=[1.25, 1.5, 2.0], value=1.5, key="mod_ratio", format_func=lambda v: f"× {v:g}")
chosen = st.multiselect("Controls to change", list(mod.params), default=list(mod.params), key=f"mod_ctl_{mod.key}",
                        format_func=PG.display)
if not chosen:
    st.warning("Select at least one control.")
    st.stop()
changes = M.planned_changes(mod, pkey, direction, ratio, only=tuple(chosen))
ref_req, mod_req = M.build_requests(mod, pkey, changes)
ref, alt = run_cached(ref_req), run_cached(mod_req)
if not ref.ok:
    st.error("The Reference run failed: " + "; ".join(ref.errors))
    st.stop()
if not alt.ok:
    st.error("The modified setting could not be simulated by the engine (nothing is shown for it): "
             + "; ".join(alt.errors))
    st.stop()
for w in alt.warnings:
    st.warning(w)

T.subsection("2 · Settings compared")
st.dataframe(pd.DataFrame([{
    "Control": PG.display(c.param), "Reference value": c.reference, "Modified value": c.modified,
    "Unit": PG.GUIDE[c.param].unit,
    "Note": "moved to the edge of the allowed range" if c.clamped else ("unchanged (already at the limit)" if c.modified == c.reference else "")}
    for c in changes]), hide_index=True, width="stretch")
st.caption("Everything not listed stays at its frozen Reference value.")

var_rows = M.variable_differences(ref, alt)
out_rows = M.outcome_differences(ref, alt)
v = M.verdict(mod, var_rows, out_rows)

T.subsection("3 · What changed")
if not v["changed"] and not v["outcomes_changed"]:
    st.success("No variable and no outcome differs from the Reference beyond numerical noise (1e-6 relative).")
else:
    st.markdown(f"**Variables that changed ({len(v['changed'])} of {len(var_rows)}):** "
                + ", ".join(M.label(n) for n in v["changed"]))
    if v["downstream_changed"]:
        st.markdown("Of these, outside this module's own variables (downstream): "
                    + ", ".join(M.label(n) for n in v["downstream_changed"]))
    else:
        st.markdown("**Downstream effect:** none. Only this module's own variables changed.")
    if mod.status == "observational" and v["downstream_changed"]:
        st.error("Unexpected: this module is documented as observational but other variables changed.")
    st.markdown("**Outcomes that changed:** " + (", ".join(v["outcomes_changed"]) or "none"))

T.subsection("4 · Outcomes (Reference vs modified)")
def _cell(x):
    return "censored" if x is None else (x if isinstance(x, str) else f"{x:.4g}")
odf = pd.DataFrame([{"Outcome": r["outcome"], "Reference": _cell(r["Reference"]), "Modified": _cell(r["modified"]),
                     "Modified − Reference": r["difference"], "Changed": r["changed"]} for r in out_rows])
st.dataframe(odf, hide_index=True, width="stretch",
             column_config={"Modified − Reference": st.column_config.NumberColumn(format="%.4g")})
st.caption("Recovery time is empty when the engine could not confirm recovery within the run (censored). Differences "
           "come directly from the engine outputs of the two runs.")

T.subsection("5 · Every state variable")
vdf = pd.DataFrame([{
    "Variable": M.label(r["variable"]), "Reference peak": r["ref_peak"], "Modified peak": r["mod_peak"],
    "Reference final": r["ref_final"], "Modified final": r["mod_final"],
    "Max |difference| over time": r["max_abs_diff"], "Changed": r["changed"],
    "In this module": r["variable"] in mod.primary} for r in var_rows])
st.dataframe(vdf, hide_index=True, width="stretch", column_config={
    c: st.column_config.NumberColumn(format="%.4g") for c in vdf.columns if c not in ("Variable", "Changed", "In this module")})
if all(r["max_abs_diff"] is None for r in var_rows):
    st.caption("This module changes the pulse schedule, so the two runs have different time grids: changes are judged "
               "from peak and final values instead of a pointwise difference.")
st.caption("Changed = differs from the Reference by more than 1e-6 (relative to max(1, Reference peak)); smaller "
           "differences are adaptive-solver noise, not model effects. All values are dimensionless model quantities.")

T.subsection("6 · Trajectories")
names = list(mod.primary)
fig, issues = group_figure(alt, names, reference=ref, height_per=200,
                           title=f"{mod.title}: Reference (grey dashed) vs modified (solid)")
for m in issues:
    st.warning(m)
st.plotly_chart(fig, width="stretch", theme=None, key="mod_overlay")
st.caption("Grey dashed = Reference. Solid = modified setting. Amber bands = stimulation pulses of the modified run.")
if M._same_grid(ref, alt):
    dnames = list(dict.fromkeys(names + [n for n in v["downstream_changed"] if n not in names][:3]))
    dfig, dissues = group_figure(alt, dnames, reference=ref, mode="difference", height_per=170,
                                 title="Difference (modified − Reference)")
    st.plotly_chart(dfig, width="stretch", theme=None, key="mod_diff")
    st.caption("Difference plot of the module's own variables plus up to three changed downstream variables. A flat "
               "line at zero marked 'numerically zero' means the module has no effect on that variable.")
with st.expander("Reproducibility record of the two runs"):
    st.json({"reference": ref.record, "modified": alt.record})

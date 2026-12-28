"""The live Reference-versus-modified comparison of one module, as a reusable component.
It was written for the Model Modules page and is now shared with Section D of the Model Architecture page, so the two cannot
drift apart. It runs the real engine twice through the bridge (the Reference, and the module's selected controls scaled by a
factor) and subtracts the engine's own outputs. Nothing is simulated separately for display and no value is adjusted.
`prefix` namespaces the widget keys; the Model Modules page uses "mod_" so its keys are unchanged."""
from __future__ import annotations
import json
import pandas as pd
import streamlit as st
from app.core import engine_bridge as eb
from app.core import mathtext as MT
from app.core import modules as M
from app.core import param_guide as PG
from app.ui import theme as T
from app.ui.plots import group_figure
from app.ui.state import run_cached

EXPLORATORY_WARNING = ("**Exploratory sensitivity analysis.** Scaling a parameter here is a mathematical perturbation used to see how "
                       "the outputs depend on it. It is not an experimentally validated biological activation or inhibition, and the "
                       "factors are not physiological magnitudes.")
BOTH_RUNS = ("Both runs are computed by the actual simulation engine on the same protocol: the Reference with every "
             "frozen default, and the modified setting with only the selected controls scaled. Nothing is simulated "
             "separately for display. The differences you see depend on the controls you select, the factor, the protocol "
             "and the model equations, so they describe this model and not a measured system.")


def _cell(x):
    return "censored" if x is None else (x if isinstance(x, str) else f"{x:.4g}")


def render(mod: M.Module, prefix: str = "mod_") -> None:
    """Draw the comparison for `mod`. Returns early (never `st.stop()`), so content after it on the page still renders."""
    if not mod.params:
        T.info(f"{mod.title} has no adjustable control, so there is nothing to compare. Its variables respond to the "
               "other modules; pick one of them to see [[S]] and [[R]] change.")
        return
    T.warning(EXPLORATORY_WARNING)
    T.md(BOTH_RUNS)
    T.subsection("1 · Choose what to scale")
    c1, c2, c3 = st.columns([2, 2, 3])
    pkey = c1.selectbox("Protocol", [p.key for p in eb.named_protocols()], key=f"{prefix}proto",
                        format_func=lambda k: f"{k} ({eb.protocol_by_key(k).role})")
    direction = c2.radio("Scale selected controls", ["increase", "decrease"], horizontal=True, key=f"{prefix}dir",
                         format_func=lambda d: "Multiply by the factor" if d == "increase" else "Divide by the factor")
    ratio = c3.select_slider("Factor", options=[1.25, 1.5, 2.0], value=1.5, key=f"{prefix}ratio", format_func=lambda v: f"× {v:g}")
    chosen = st.pills("Controls to change", list(mod.params), selection_mode="multi", default=list(mod.params),
                      key=f"{prefix}ctl_{mod.key}", format_func=PG.display) or []
    if not chosen:
        T.warning("Select at least one control.")
        return
    changes = M.planned_changes(mod, pkey, direction, ratio, only=tuple(chosen))
    ref_req, mod_req = M.build_requests(mod, pkey, changes)
    ref, alt = run_cached(ref_req), run_cached(mod_req)
    if not ref.ok:
        T.error("The Reference run failed: " + "; ".join(ref.errors))
        return
    if not alt.ok:
        T.error("The modified setting could not be simulated by the engine (nothing is shown for it): "
                + "; ".join(alt.errors))
        return
    for w in alt.warnings:
        T.warning(w)
    T.subsection("2 · Settings compared")
    T.table(pd.DataFrame([{
        "Control": PG.display(c.param), "Reference value": c.reference, "Modified value": c.modified,
        "Unit": MT.unit(PG.GUIDE[c.param].unit),
        "Note": "moved to the edge of the allowed range" if c.clamped else ("unchanged (already at the limit)" if c.modified == c.reference else "")}
        for c in changes]))
    T.caption("Everything not listed stays at its frozen Reference value.")
    var_rows = M.variable_differences(ref, alt)
    out_rows = M.outcome_differences(ref, alt)
    v = M.verdict(mod, var_rows, out_rows)
    T.subsection("3 · What changed")
    if not v["changed"] and not v["outcomes_changed"]:
        T.success("No variable and no outcome differs from the Reference beyond numerical noise ($10^{-6}$ relative).")
    else:
        T.md(f"**Variables that changed ({len(v['changed'])} of {len(var_rows)}):** "
             + ", ".join(M.label(n) for n in v["changed"]))
        if v["downstream_changed"]:
            T.md("Of these, outside this module's own variables (downstream): "
                 + ", ".join(M.label(n) for n in v["downstream_changed"]))
        else:
            T.md("**Downstream effect:** none. Only this module's own variables changed.")
        if mod.status == "observational" and v["downstream_changed"]:
            T.error("Unexpected: this module is documented as observational but other variables changed.")
        T.md("**Outcomes that changed:** " + (", ".join(v["outcomes_changed"]) or "none"))
    T.subsection("4 · Outcomes (Reference vs modified)")
    odf = pd.DataFrame([{"Outcome": r["outcome"], "Reference": _cell(r["Reference"]), "Modified": _cell(r["modified"]),
                         "Modified $-$ Reference": r["difference"], "Changed": r["changed"]} for r in out_rows])
    T.table(odf, fmt="{:.4g}")
    T.caption("Recovery time is empty when the engine could not confirm recovery within the run (censored). Differences "
              "come directly from the engine outputs of the two runs.")
    T.subsection("5 · Every state variable")
    vdf = pd.DataFrame([{
        "Variable": M.label(r["variable"]), "Reference peak": r["ref_peak"], "Modified peak": r["mod_peak"],
        "Reference final": r["ref_final"], "Modified final": r["mod_final"],
        r"Max $\lvert\,\mathrm{modified} - \mathrm{Reference}\,\rvert$ over time": r["max_abs_diff"], "Changed": r["changed"],
        "In this module": r["variable"] in mod.primary} for r in var_rows])
    T.table(vdf, fmt="{:.4g}")
    if all(r["max_abs_diff"] is None for r in var_rows):
        T.caption("This module changes the pulse schedule, so the two runs have different time grids: changes are judged "
                  "from peak and final values instead of a pointwise difference.")
    T.caption("Changed = differs from the Reference by more than $10^{-6}$ (relative to $\\max(1, \\text{Reference peak})$); smaller "
              "differences are adaptive-solver noise, not model effects. All values are dimensionless model quantities.")
    T.subsection("6 · Trajectories")
    names = list(mod.primary)
    fig, issues = group_figure(alt, names, reference=ref, height_per=200,
                               title=f"{mod.title}: Reference (grey dashed) vs modified (solid)")
    for m in issues:
        T.warning(m)
    st.plotly_chart(fig, width="stretch", theme=None, key=f"{prefix}overlay")
    T.caption("Grey dashed = Reference. Solid = modified setting. Amber bands = stimulation pulses of the modified run.")
    if M._same_grid(ref, alt):
        dnames = list(dict.fromkeys(names + [n for n in v["downstream_changed"] if n not in names][:3]))
        dfig, dissues = group_figure(alt, dnames, reference=ref, mode="difference", height_per=170,
                                     title="Difference (modified − Reference)")
        st.plotly_chart(dfig, width="stretch", theme=None, key=f"{prefix}diff")
        T.caption("Difference plot of the module's own variables plus up to three changed downstream variables. A flat "
                  "line at zero marked 'numerically zero' means the module has no effect on that variable.")
    with st.expander("Reproducibility record of the two runs"):
        T.code_block(json.dumps({"reference": ref.record, "modified": alt.record}, indent=2))

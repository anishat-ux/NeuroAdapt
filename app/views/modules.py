"""Model Modules: what each module is wired to in the equations, and a live Reference-vs-modified comparison.
The documentation comes from `app.core.modules` (traced against equations.py / algebra.py). The comparison runs the real
engine twice through the bridge (Reference and the module's controls scaled by the chosen ratio) and subtracts the
engine's own outputs. No equation, value or output is created or adjusted here.
"""

import pandas as pd
import streamlit as st
from app.core import controls as C
from app.core import mathtext as MT
from app.core import engine_bridge as eb
from app.core import modules as M
from app.core import param_guide as PG
from app.core import wording as W
from app.ui import module_comparison as MC
from app.ui import theme as T

def render(as_page: bool = True) -> None:
    """Module overview, per-module detail, and a live Reference-vs-modified comparison on the real engine.
    `as_page=False` omits the top title so Neuroscience & Model Concepts can host it under a tab."""
    if as_page:
        st.title("Model Modules")
    T.caption(f"{W.MODEL_STATUS} {W.REFERENCE}")
    T.md("This section explains the biological and mathematical mechanisms represented in NeuroAdapt. It "
                "allows users to investigate how changes to model parameters affect simulated trajectories and outcomes "
                "through comparisons with a reference configuration.")
    T.md("It has three parts: an overview of every module, a detailed description of the selected module, and a "
                "live Reference-versus-modified comparison run on the real simulation engine.")
    # ------------------------------------------------------------------------------ what a module is
    T.section("What a module is in NeuroAdapt")
    T.md(
        "NeuroAdapt is one closed system of 12 coupled equations (E1–E12). It has no switches that turn a module on or off. "
        "A *module* is a group of controls that act on one biological process. Changing a module's controls changes the "
        "equations' inputs, and the effect spreads to whichever variables read the changed quantity.")
    T.info("**Display-only selectors.** The *Variables shown* selector on Explore the Model and the *Group* selector on "
            "Saved Results choose which variables are plotted. They never change the simulation, so selecting a "
            "different group there changes the graph, not the model. To see what a module does to the model, use the live "
            "comparison in this section.")

    summary = pd.DataFrame([{
        "Module": m.title, "What the implementation does": m.status_label,
        "Controls": M.param_names(m), "Variables it acts on most directly": ", ".join(MT.inline(v) for v in m.primary)} for m in M.MODULES])
    T.table(summary)
    T.caption("Verified by tracing the equations and by running the engine with each module's controls changed "
               "(Reference vs modified, below).")

    # ------------------------------------------------------------------------------ one module in detail
    T.section("Module details")
    key = st.segmented_control("Module", [m.key for m in M.MODULES], default=M.MODULES[0].key, required=True, key="mod_pick",
                               label_visibility="collapsed")
    mod = M.BY_KEY[key]
    badge = T.status_color(mod.status)
    with st.container(border=True):
        T.subheader("1 · Biological mechanism")
        T.md(mod.mechanism)
        T.subheader("2 · Mathematical implementation")
        T.md(mod.function)
        T.subheader("3 · Parameters involved")
        if mod.params:
            T.table(pd.DataFrame([{
                "Parameter": PG.GUIDE[p].name, "Symbol": PG.GUIDE[p].sym, "Unit": MT.unit(PG.GUIDE[p].unit), "Registry default": PG.GUIDE[p].default,
                "Allowed range": f"{PG.GUIDE[p].bounds[0]:g} to {PG.GUIDE[p].bounds[1]:g}"} for p in mod.params]))
        else:
            T.md("None: this module has no adjustable parameter.")
        T.md(f"**Equations affected.** {mod.equations}")
        T.subheader("4 · Expected observable effects")
        T.md(mod.expected)
        T.md(f"**Biological interpretation.** {mod.interpretation}")
        T.subheader("5 · Actual implementation status")
        T.md(f'<span class="na-badge" style="color:{badge}">{mod.status_label}</span>', unsafe_allow_html=True)
        T.md(mod.trace)
    # ------------------------------------------------------------------------------ live comparison
    T.section("Reference vs modified comparison")
    MC.render(mod, prefix="mod_")      # shared with the Model Architecture section (same engine runs, same keys here)


if __name__ == "__main__":   # run directly as a (hidden) st.Page; concepts.py imports render() instead
    render(as_page=True)

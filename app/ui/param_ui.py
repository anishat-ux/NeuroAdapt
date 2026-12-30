"""Rendering helpers for parameter labels, tooltips, and expandable explanations (Phase 2/3).
Pure presentation over `app.core.param_guide`. No model facts are defined here. Every symbol, unit and equation is typeset
by `app.core.mathtext` (KaTeX in markdown, widget labels and tooltips), so a slider reads
"Astrocytic glutamate uptake capacity ($V_G$, h⁻¹)" in the browser, never "V_G".
"""
from __future__ import annotations
import streamlit as st
from app.core import mathtext as MT
from app.core import param_guide as PG


def _unit(g) -> str:
    return MT.unit(g.unit)


#: Concise, group-level interpretation hints. These restate relationships already documented per parameter (the model's
#: own equations and the parameter limitations) so a user moving several sliders sees how they interact. Presentation only.
GROUP_HINTS = {
    "Astrocytic parameters": (
        "[[V_G]] and [[K_G]] are coupled: one relaxation curve fixes a combination of them, so they are best read "
        "together, not separately. Uptake strength depends on the product of [[V_G]] and the capacity state [[U]]. "
        "[[V_G]] and [[K_G]] also sit near an abrupt boundary — a small change can flip the run between recovery and a "
        "persistent high-stress state. Calcium ([[phi_Ca]], [[tau_Ca]]) is observational at the frozen default."
    ),
    "Purinergic signaling": (
        "Near the Reference, [[r7]] and [[k_X7]] have almost the same effect (locally near-degenerate), and both are "
        "nearly silent there, so changing them individually does little."
    ),
    "Synaptic plasticity": (
        "[[eta2]] and [[lambda2]] are structurally degenerate in the current configuration: only their product enters "
        "the equations, so two settings with the same product give identical results. [[eta1]] and [[kappa1]] affect "
        "mainly the [[W1]] trace and recovery time, not stress."
    ),
}


def group_hint(category: str) -> None:
    """Show the concise interpretation hint for a slider group, if one exists. Presentation only."""
    from app.ui import theme as T
    text = GROUP_HINTS.get(category)
    if text:
        T.caption(MT.render(text))


def tooltip(param: str) -> str:
    """Compact hover text shown on a control: name, symbol, unit, range, and the one-line 'represents'."""
    g = PG.get(param)
    if g is None:
        return ""
    lo, hi = g.bounds
    ref = MT.alias_reference(param)
    return MT.render(f"{g.name} ({g.sym}). " + (ref + " " if ref else "") + f"Unit: {_unit(g)}. Range ${lo:g}$–${hi:g}$, default ${g.default:g}$. "
                     f"{g.represents} Increasing: {g.increase} Decreasing: {g.decrease} "
                     f"Enters {g.equation}. " + (MT.alias_note(g.equation) + " " if MT.alias_note(g.equation) else "")
                     + f"Status: {PG.evidence_status(param)}.")


def slider_label(param: str) -> str:
    """Slider caption: scientific name first, symbol (and unit) typeset in parentheses."""
    g = PG.get(param)
    if g is None:
        return MT.render(f"[[{param}]]") if MT.known(param) else param
    unit = "" if g.unit == "dimensionless" else f", {_unit(g)}"
    return MT.glue(f"{g.name} ({g.sym}{unit})")


def _engine_definition(param: str) -> str:
    from neuroadapt_model.registry import REGISTRY
    spec = REGISTRY.get(param)
    return MT.render(MT.description(param)) if spec is not None else ""


def protocol_sentence(values) -> str:
    """Readable protocol description with scientific names: 'Number of stimulation pulses ($n$) = $4$; ...'."""
    parts = []
    for k in ("n", "A", "tau_p", "T_int", "T_rec"):
        if k in values:
            g = PG.GUIDE[k]
            unit = " h" if g.unit == "h" else (r" $\times$ baseline" if g.unit == "x baseline" else "")
            parts.append(f"{g.name} ({g.sym}) $= {float(values[k]):g}${unit}")
    return MT.glue("; ".join(parts))


def under_slider(param: str) -> None:
    """Concise description shown directly under a slider: what it represents (secondary text), its technical annotation
    (symbol, unit, default, range) and a popover with the direct effect of increasing / decreasing it."""
    from app.ui import theme as T
    g = PG.get(param)
    if g is None:
        return
    lo, hi = g.bounds
    T.desc(g.represents)
    T.tech(f"{g.sym} &middot; unit: {_unit(g)} &middot; default ${g.default:g}$ &middot; range ${lo:g}$–${hi:g}$")
    with st.popover("What changing it does", width="stretch"):
        T.md(f"**Increasing it.** {g.increase}\n\n**Decreasing it.** {g.decrease}\n\n"
             f"**Enters the model at.** {g.equation}" + (f"\n\n{MT.alias_note(g.equation)}" if MT.alias_note(g.equation) else ""))
        if g.limitation:
            T.caption("Limitation: " + g.limitation)


def explanation(param: str, current: float | None = None) -> None:
    """Full explanation card with every required field. Use inside an expander or container."""
    from app.ui import theme as T
    g = PG.get(param)
    if g is None:
        st.write(param)
        return
    lo, hi = g.bounds
    cur = g.default if current is None else current
    T.md(f"#### {g.name}")
    T.tech(f"{g.sym} &middot; unit: {_unit(g)} &middot; current ${cur:g}$ (default ${g.default:g}$; allowed ${lo:g}$–${hi:g}$)")
    if MT.alias_reference(param):
        T.md("**Display name.** " + MT.alias_reference(param))
    from neuroadapt_model.registry import REGISTRY
    defn = _engine_definition(g.param)
    T.md(
        f"**What it represents.** {g.represents}\n\n"
        f"**Increasing it.** {g.increase}\n\n"
        f"**Decreasing it.** {g.decrease}\n\n"
        f"**Where it enters the model.** {g.equation}\n\n"
        + (f"{MT.alias_note(g.equation)}\n\n" if MT.alias_note(g.equation) else "")
        + (f"**Engine definition** ({'registry, verbatim' if MT.description(g.param) == REGISTRY[g.param].description else 'registry, with display names'}): {defn}\n\n" if defn else "")
        + f"**Evidence status.** {PG.evidence_status(g.param)}"
        + (f"\n\n**Limitation.** {g.limitation}" if g.limitation else "")
    )


def display_name_rows(identifiers: bool = True) -> list:
    """Rows of the display-name reference: display name, original equation symbol, identifier used in data and exports,
    what it is, and its existing definition (engine registry description, or the plotted-variable meaning for G)."""
    from neuroadapt_model.registry import REGISTRY
    from app.core import display_names as DN
    from app.core import variables as V
    rows = []
    for a in DN.ALIASES:
        defn = MT.render(MT.description(a.canonical), block=False) if a.canonical in REGISTRY else V.BY_NAME[a.canonical].meaning
        row = {"Display name": MT.inline(a.canonical), "Equation symbol": MT.original_inline(a.canonical)}
        if identifiers:                     # the Model Architecture page shows no code identifiers
            row["Identifier in data and exports"] = f"`{a.canonical}`"
        rows.append({**row, "What it is": a.kind, "Definition": defn})
    return rows


def display_name_reference(identifiers: bool = True) -> None:
    """The display-name reference table with its explanation (Tutorial dictionary, Model Architecture page)."""
    import pandas as pd
    from app.ui import theme as T
    from app.core import display_names as DN
    T.caption("Six quantities are shown in the simulator under display names chosen for this app. A display name is only a "
              "label: the model, its equations, exported data (CSV columns, JSON keys) and reproducibility records all keep the "
              "original identifier, and equations are written with the original symbols. The display names are not "
              "scientific terms and add no meaning of their own.")
    T.table(pd.DataFrame(display_name_rows(identifiers)))
    T.caption("**pD and D.** " + DN.BY_CANONICAL["tau_p"].note)

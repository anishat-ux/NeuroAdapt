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


def tooltip(param: str) -> str:
    """Compact hover text shown on a control: name, symbol, unit, range, and the one-line 'represents'."""
    g = PG.get(param)
    if g is None:
        return ""
    lo, hi = g.bounds
    return MT.render(f"{g.name} ({g.sym}). Unit: {_unit(g)}. Range ${lo:g}$–${hi:g}$, default ${g.default:g}$. "
                     f"{g.represents} Increasing: {g.increase} Decreasing: {g.decrease} "
                     f"Enters {g.equation}. Status: {PG.evidence_status(param)}.")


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
    return MT.render(spec.description) if spec is not None else ""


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
             f"**Enters the model at.** {g.equation}")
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
    defn = _engine_definition(g.param)
    T.md(
        f"**What it represents.** {g.represents}\n\n"
        f"**Increasing it.** {g.increase}\n\n"
        f"**Decreasing it.** {g.decrease}\n\n"
        f"**Where it enters the model.** {g.equation}\n\n"
        + (f"**Engine definition** (registry, verbatim): {defn}\n\n" if defn else "")
        + f"**Evidence status.** {PG.evidence_status(g.param)}"
        + (f"\n\n**Limitation.** {g.limitation}" if g.limitation else "")
    )

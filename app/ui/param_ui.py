"""Rendering helpers for parameter labels, tooltips, and expandable explanations (Phase 2/3).

Pure presentation over `app.core.param_guide`. No model facts are defined here.
"""
from __future__ import annotations

import streamlit as st

from app.core import param_guide as PG


def tooltip(param: str) -> str:
    """Compact hover text shown on a control: name, symbol, unit, range, and the one-line 'represents'."""
    g = PG.get(param)
    if g is None:
        return ""
    lo, hi = g.bounds
    return (f"{g.name} ({g.symbol}). Unit: {g.unit}. Range {lo:g}–{hi:g}, default {g.default:g}. "
            f"{g.represents} Increasing: {g.increase} Decreasing: {g.decrease} "
            f"Enters {g.equation}. Status: {PG.evidence_status(param)}.")


def slider_label(param: str) -> str:
    """Plain-language slider caption with the symbol and unit kept visible."""
    g = PG.get(param)
    if g is None:
        return param
    unit = "" if g.unit == "dimensionless" else f", {g.unit}"
    return f"{g.name} ({g.symbol}{unit})"


def explanation(param: str, current: float | None = None) -> None:
    """Full expandable explanation with every required field. Use inside an expander or container."""
    g = PG.get(param)
    if g is None:
        st.write(param)
        return
    lo, hi = g.bounds
    cur = g.default if current is None else current
    st.markdown(
        f"**{g.name}**  ·  symbol `{g.symbol}`  ·  unit: {g.unit}\n\n"
        f"- **Current value:** {cur:g}  (default {g.default:g}; allowed {lo:g}–{hi:g})\n"
        f"- **Represents:** {g.represents}\n"
        f"- **Increasing it:** {g.increase}\n"
        f"- **Decreasing it:** {g.decrease}\n"
        f"- **Model equation:** {g.equation}\n"
        f"- **Evidence status:** {PG.evidence_status(g.param)}"
        + (f"\n- **Limitation:** {g.limitation}" if g.limitation else "")
    )

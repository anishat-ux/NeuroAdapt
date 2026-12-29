"""Plotly figure builders. Input: `RunResult`s from the engine bridge. No model calculations here.

Conventions (tested):
  * Reference condition: grey dashed line. Altered condition: solid line in the variable's family colour.
  * Input pulses: amber band from onset to offset, a thin onset line, and a pulse label ('Pulse k', or '#k' when n > 4) above the first panel.
  * x axis: model time in hours; hover shows t to 3 decimals. y axis: the variable's normalization (no physical units).
  * Builders never modify the result: the bridge returns read-only arrays and the builders only read them.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from app.core import mathtext as MT
from app.core.modules import NOISE_ABS  # noqa: F401  (single definition: |diff| <= this is labelled numerically zero)
from app.core.variables import BY_NAME

from . import theme as T

RECOVERY_VARS = ("G", "S", "U", "W1", "W2", "Mr", "Cy")  # = AnalysisSettings.required_recovery (tested)
_RECOVERY_YTITLE = MT.rich(r"$|x - x_{\mathrm{base}}| / s_x$")


def _pow10(x: float) -> str:
    """1e-06 as Plotly rich text: 10<sup>−6</sup> (a coefficient other than 1 is kept)."""
    m, e = f"{x:.0e}".split("e")
    return (f"{m}×" if m != "1" else "") + f"10<sup>{int(e)}</sup>".replace("-", "−")


LOG_FLOOR = 1e-8  # display floor for log-scale deviations (values below are drawn at the floor)


# ------------------------------------------------------------------------------ extraction
@dataclass
class Extracted:
    t: Optional[np.ndarray]
    data: Dict[str, np.ndarray] = field(default_factory=dict)
    issues: List[str] = field(default_factory=list)


def extract(result, names: Sequence[str]) -> Extracted:
    """Read the requested variables from a result, validating time and values. Returns copies; never raises."""
    if result is None or not getattr(result, "ok", False):
        reason = "; ".join(getattr(result, "errors", []) or ["no result"])
        return Extracted(None, {}, [f"run not available: {reason}"])
    s = result.series
    t = s.get("t")
    if t is None or len(t) < 2:
        return Extracted(None, {}, ["time vector missing"])
    t = np.array(t, dtype=float)
    if not (np.all(np.isfinite(t)) and np.all(np.diff(t) > 0)):
        return Extracted(None, {}, ["time vector is not finite and strictly increasing"])
    out = Extracted(t)
    for n in names:
        if n not in s:
            out.issues.append(f"{n}: not in the simulation output")
            continue
        y = np.array(s[n], dtype=float)
        if y.shape != t.shape:
            out.issues.append(f"{n}: length {y.size} does not match time ({t.size})")
            continue
        bad = ~np.isfinite(y)
        if bad.any():
            out.issues.append(f"{n}: {int(bad.sum())} non-finite value(s) shown as gaps")
            y[bad] = np.nan
        out.data[n] = y
    return out


# ------------------------------------------------------------------------------ helpers
def empty_figure(message: str, height: int = 240) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
                       font=dict(size=14, color=T.MUTED))
    fig.update_layout(template=T.TEMPLATE, height=height, xaxis=dict(visible=False), yaxis=dict(visible=False))
    return fig


def _hover(name: str) -> str:
    return "t = %{x:.3f} h<br>" + name + ": %{y:.5g}<extra></extra>"


def pulse_label(k: int, n: int) -> str:
    """Marker text for the k-th of n stimulation pulses: 'Pulse k', or the compact '#k' when many pulses would collide.
    (Not to be confused with the engine's internal algebraic drives named P1/P2, which are not pulses.)"""
    return f"Pulse {k}" if n <= 4 else f"#{k}"
def add_pulses(fig: go.Figure, pulses: Sequence[Tuple[float, float]], label_row_top: bool = True) -> None:
    for k, (a, b) in enumerate(pulses, start=1):
        fig.add_vrect(x0=a, x1=b, fillcolor=T.PULSE, line_width=0, layer="below")
        fig.add_vline(x=a, line=dict(color=T.PULSE_LINE, width=1), layer="below")
        if label_row_top:
            fig.add_annotation(x=a, y=1.0, xref="x", yref="paper", yanchor="bottom", text=pulse_label(k, len(pulses)), showarrow=False, yshift=26,
                               font=dict(size=10, color=T.PULSE_TEXT), name="pulse")


def _style(fig: go.Figure, n_rows: int, height_per: int, title: str) -> None:
    fig.update_xaxes(title_text="model time (h)", title_standoff=10, row=n_rows, col=1)
    fig.update_layout(template=T.TEMPLATE, height=height_per * n_rows + 110, title=title,
                      margin=dict(l=70, r=20, t=118, b=72),
                      legend=dict(orientation="h", yref="container", yanchor="top", y=0.995, x=1.0, xanchor="right",
                                  font=dict(size=12)),
                      hovermode="x unified")
    for ann in fig.layout.annotations:
        if ann.name not in ("pulse", "noise"):  # subplot titles
            ann.font = dict(size=13, color=T.TEXT)
            ann.x, ann.xanchor = 0.0, "left"


# ------------------------------------------------------------------------------ main builder
def group_figure(result, names: Sequence[str], reference=None, mode: str = "overlay",
                 t_range: Optional[Tuple[float, float]] = None, cursor: Optional[float] = None,
                 height_per: int = 170, title: str = "") -> Tuple[go.Figure, List[str]]:
    """Stacked panels, one per variable. Returns (figure, issues).

    result    : the run to show (altered condition, or the Reference itself for Reference-only views).
    reference : Reference run with the same protocol (drawn grey dashed). None or `result` itself = Reference-only view.
    mode      : 'overlay' (both conditions) or 'difference' (altered - Reference on the shared time grid).
    """
    names = list(names)
    if not names:
        return empty_figure("No variable selected."), []
    reference_only = reference is None or reference is result
    ex = extract(result, names)
    if ex.t is None:
        return empty_figure("No data: " + "; ".join(ex.issues)), ex.issues
    exr = None
    issues = list(ex.issues)
    if not reference_only:
        exr = extract(reference, names)
        issues += [f"Reference {m}" for m in exr.issues]
        if exr.t is None:
            exr = None
    if mode == "difference":
        if exr is None:
            return empty_figure("Difference view needs an altered condition and a valid Reference run."), issues
        if not np.array_equal(ex.t, exr.t):
            return empty_figure("Difference view unavailable: the two runs do not share a time grid."), \
                issues + ["time grids differ"]
    plot_names = [n for n in names if n in ex.data]
    if not plot_names:
        return empty_figure("No data for the selected variables."), issues
    fig = make_subplots(rows=len(plot_names), cols=1, shared_xaxes=True, vertical_spacing=0.05,
                        subplot_titles=[T.plotly_label(n) for n in plot_names])
    for i, n in enumerate(plot_names, start=1):
        v = BY_NAME.get(n)
        scale = v.scale if v else ""
        if mode == "difference":
            y = ex.data[n] - exr.data[n]
            fig.add_trace(go.Scatter(x=ex.t, y=y, mode="lines", name="altered − Reference",
                                     line=dict(width=1.9, color=T.color(n)), legendgroup="diff", showlegend=(i == 1),
                                     hovertemplate=_hover("altered − Reference")), row=i, col=1)
            fig.add_hline(y=0.0, line=dict(color=T.REFERENCE, width=1, dash="dash"), row=i, col=1)
            if np.nanmax(np.abs(y)) <= NOISE_ABS * max(1.0, float(np.nanmax(np.abs(exr.data[n])))):
                fig.add_annotation(text=f"|Δ| ≤ {_pow10(NOISE_ABS)}: numerically zero (adaptive-step solver noise, not a model effect)",
                                   x=0.99, y=0.95, xref="x domain", yref="y domain", xanchor="right", yanchor="top",
                                   showarrow=False, font=dict(size=11, color=T.MUTED), name="noise", row=i, col=1)
            ytitle = f"Δ ({MT.rich(MT.unit(scale))})"
        else:
            ref_ex = ex if reference_only else exr
            if ref_ex is not None and n in ref_ex.data:
                fig.add_trace(go.Scatter(x=ref_ex.t, y=ref_ex.data[n], mode="lines", name="Reference (grey dashed)",
                                         line=dict(width=1.6, dash="dash", color=T.REFERENCE), legendgroup="ref",
                                         showlegend=(i == 1), hovertemplate=_hover("Reference")), row=i, col=1)
            if not reference_only:
                fig.add_trace(go.Scatter(x=ex.t, y=ex.data[n], mode="lines", name="Hypothetical altered (solid)",
                                         line=dict(width=1.9, color=T.color(n)), legendgroup="alt", showlegend=(i == 1),
                                         hovertemplate=_hover("altered")), row=i, col=1)
            if n in result.baseline:
                fig.add_hline(y=result.baseline[n], line=dict(dash="dot", width=1, color=T.MUTED), row=i, col=1)
            ytitle = MT.rich(MT.unit(scale))
        fig.update_yaxes(title_text=ytitle, title_font=dict(size=11, color=T.MUTED), row=i, col=1)
    add_pulses(fig, result.pulses)
    if cursor is not None:
        fig.add_vline(x=cursor, line=dict(color=T.CURSOR, width=1.2, dash="dot"))
    if t_range is not None:
        fig.update_xaxes(range=list(t_range))
    _style(fig, len(plot_names), height_per, title)
    return fig, issues


def timeseries(result, names: Sequence[str] = ("S", "U", "G"), title: str = "", reference=None,
               cursor: Optional[float] = None, height_per: int = 190) -> go.Figure:
    """Compatibility wrapper used by the overview and Explore pages."""
    return group_figure(result, names, reference=reference, cursor=cursor, height_per=height_per, title=title)[0]


# ------------------------------------------------------------------------------ recovery
def recovery_figure(result, reference=None, t_range: Optional[Tuple[float, float]] = None) -> Tuple[go.Figure, List[str]]:
    """Small multiples of the engine's recovery analysis for each required variable.

    y = |x(t) - x_base| / s_x on a log axis (x_base = the condition's own baseline, s_x = the engine's scale), the
    engine's tolerance band tol / s_x (dotted), the engine's recovery time (solid marker), the last pulse offset t_L and
    the censoring limit t_L + T_rec - T_conf. All numbers come from `RunResult.recovery` and `RunResult.series`.
    """
    runs = ([("ref", reference)] if reference is not None and reference is not result else []) + [("alt", result)]
    issues: List[str] = []
    for tag, r in runs:
        if r is None or not r.ok or not r.recovery:
            return empty_figure("Recovery analysis not available for this run."), ["recovery data missing"]
    reference_only = len(runs) == 1
    fig = make_subplots(rows=4, cols=2, shared_xaxes=False, vertical_spacing=0.09, horizontal_spacing=0.08,
                        specs=[[{}, {}], [{}, {}], [{}, {}], [{}, None]],
                        subplot_titles=[T.plotly_label(v) for v in RECOVERY_VARS])
    for k, v in enumerate(RECOVERY_VARS):
        row, col = k // 2 + 1, k % 2 + 1
        for tag, r in runs:
            pv = r.recovery["per_variable"].get(v)
            ex = extract(r, [v])
            if pv is None or v not in ex.data or v not in r.baseline:
                issues.append(f"{v}: recovery data missing ({tag})")
                continue
            is_ref = tag == "ref" or reference_only
            sx = pv["s_x"] if pv["s_x"] and pv["s_x"] > 0 else 1.0
            y = np.maximum(np.abs(ex.data[v] - r.baseline[v]) / sx, LOG_FLOOR)
            style = dict(width=1.4, dash="dash", color=T.REFERENCE) if is_ref else dict(width=1.8, color=T.color(v))
            nm = "Reference (grey dashed)" if is_ref else "Hypothetical altered (solid)"
            fig.add_trace(go.Scatter(x=ex.t, y=y, mode="lines", name=nm, line=style, legendgroup=tag,
                                     showlegend=(k == 0), hovertemplate=_hover(f"|Δ{MT.html(v)}|/{MT.html('s_x')} ({'Ref' if is_ref else 'alt'})")),
                          row=row, col=col)
            fig.add_hline(y=max(pv["tol"] / sx, LOG_FLOOR), line=dict(color=style["color"], width=1, dash="dot"),
                          row=row, col=col)
            if not pv["censored"] and not pv["unperturbed"] and pv["t_rec"] is not None:
                fig.add_vline(x=r.recovery["t_L"] + pv["t_rec"], line=dict(color=style["color"], width=1.5),
                              row=row, col=col)
        fig.update_yaxes(type="log", title_text=_RECOVERY_YTITLE, title_font=dict(size=10, color=T.MUTED),
                         row=row, col=col)
    rec = result.recovery
    # The two dash-dot lines run through every panel; each label sits above the top panel of BOTH columns, at its
    # line (censoring limit ends at its line, so it stays inside its column), just above the subplot titles.
    # Two short lines each, so both labels fit side by side in a narrow (phone-width) column.
    for xv, lab, anchor in ((rec["t_L"], "last pulse<br>ends", "center"), (rec["censor_limit"], "censoring<br>limit", "right")):
        fig.add_vline(x=xv, line=dict(color=T.MUTED, width=1, dash="dashdot"))
        for xr in ("x", "x2"):
            fig.add_annotation(x=xv, y=1.0, xref=xr, yref="paper", yanchor="bottom", xanchor=anchor, text=lab,
                               showarrow=False, yshift=22, font=dict(size=10, color=T.MUTED), name="marker")
    fig.update_xaxes(title_text="model time (h)", title_font=dict(size=11, color=T.MUTED), title_standoff=10, row=4, col=1)
    fig.update_xaxes(title_text="model time (h)", title_font=dict(size=11, color=T.MUTED), title_standoff=10, row=3, col=2)
    if t_range is not None:
        fig.update_xaxes(range=list(t_range))
    # legend at the bottom-left of the figure: away from the Plotly toolbar (top-right) and the marker labels (top),
    # with room to wrap onto a second row on phone-width screens
    fig.update_layout(template=T.TEMPLATE, height=940, margin=dict(l=70, r=20, t=110, b=118),
                      legend=dict(orientation="h", yref="container", yanchor="bottom", y=0.0,
                                  xref="container", x=0.0, xanchor="left"))
    for ann in fig.layout.annotations:
        if ann.name not in ("pulse", "marker"):
            ann.font = dict(size=12, color=T.TEXT)
    return fig, issues


# ------------------------------------------------------------------------------ saved-experiment overlays (N conditions)
def same_pulses(runs: Sequence) -> bool:
    p0 = [tuple(map(float, p)) for p in runs[0].pulses]
    return all([tuple(map(float, p)) for p in r.pulses] == p0 for r in runs)


def _condition_styles(kinds: Sequence[str]) -> List[dict]:
    """Reference: grey dashed (drawn last, on top). Others: solid, one colour each, in the order given."""
    out, k = [], 0
    for kind in kinds:
        if kind == "reference":
            out.append(dict(width=2.2, dash="dash", color=T.REFERENCE))
        else:
            out.append(dict(width=2.0, color=T.condition_color(k)))
            k += 1
    return out


def condition_overlay(runs: Sequence, labels: Sequence[str], kinds: Sequence[str], names: Sequence[str],
                      t_range: Optional[Tuple[float, float]] = None, title: str = "",
                      height_per: int = 190) -> Tuple[go.Figure, List[str]]:
    """One panel per variable (so different scales never share an axis), every condition overlaid on the SAME time axis
    with the same stimulation markers. All runs must share the protocol (checked)."""
    names = list(names)
    if not runs:
        return empty_figure("No experiment selected."), []
    if not same_pulses(runs):
        return empty_figure("These experiments used different stimulation schedules; they are not overlaid."), ["different pulses"]
    styles = _condition_styles(kinds)
    order = [i for i, k in enumerate(kinds) if k != "reference"] + [i for i, k in enumerate(kinds) if k == "reference"]
    issues: List[str] = []
    exs = [extract(r, names) for r in runs]
    for lab, ex in zip(labels, exs):
        issues += [f"{lab}: {m}" for m in ex.issues]
    fig = make_subplots(rows=len(names), cols=1, shared_xaxes=True, vertical_spacing=0.06,
                        subplot_titles=[T.plotly_label(n) for n in names])
    for row, n in enumerate(names, start=1):
        for i in order:
            ex = exs[i]
            if ex.t is None or n not in ex.data:
                continue
            fig.add_trace(go.Scatter(x=ex.t, y=ex.data[n], mode="lines", name=labels[i], line=styles[i], legendgroup=str(i),
                                     showlegend=(row == 1), hovertemplate=_hover(labels[i])), row=row, col=1)
        v = BY_NAME.get(n)
        fig.update_yaxes(title_text=MT.rich(MT.unit(v.scale if v else "")), title_font=dict(size=11, color=T.MUTED), row=row, col=1)
    add_pulses(fig, runs[0].pulses)
    t_end = max(float(r.series["t"][-1]) for r in runs if r.ok)
    fig.update_xaxes(range=list(t_range) if t_range is not None else [0.0, t_end])
    _style(fig, len(names), height_per, title)
    # legend under the plot (bottom-left), away from the toolbar; one row per condition on narrow screens
    fig.update_layout(height=height_per * len(names) + 150 + 22 * len(runs),
                      margin=dict(l=70, r=20, t=118, b=78 + 22 * len(runs)),
                      legend=dict(orientation="h", yref="container", yanchor="bottom", y=0.0, xref="container", x=0.0,
                                  xanchor="left", font=dict(size=12)))
    return fig, issues


def recovery_overlay(runs: Sequence, labels: Sequence[str], kinds: Sequence[str], deviations: Sequence[Dict[str, tuple]],
                     t_range: Optional[Tuple[float, float]] = None, title: str = "") -> Tuple[go.Figure, List[str]]:
    """Recovery trajectories of every condition: |x - x_base| / s_x on a shared log axis per variable (each condition scaled
    by its OWN engine scale s_x and baseline, as in the engine's recovery analysis), each condition's tolerance band
    (dotted), the last-pulse line and the censoring limit. `deviations[i][v] = (t, y, tol)`."""
    if not runs:
        return empty_figure("No experiment selected."), []
    if not same_pulses(runs):
        return empty_figure("These experiments used different stimulation schedules; they are not overlaid."), ["different pulses"]
    styles = _condition_styles(kinds)
    order = [i for i, k in enumerate(kinds) if k != "reference"] + [i for i, k in enumerate(kinds) if k == "reference"]
    rows = (len(RECOVERY_VARS) + 1) // 2
    fig = make_subplots(rows=rows, cols=2, vertical_spacing=0.09, horizontal_spacing=0.08,
                        specs=[[{}, {}]] * (rows - 1) + [[{}, None]], subplot_titles=[T.plotly_label(v) for v in RECOVERY_VARS])
    for k, v in enumerate(RECOVERY_VARS):
        row, col = k // 2 + 1, k % 2 + 1
        for i in order:
            t, y, tol = deviations[i][v]
            fig.add_trace(go.Scatter(x=t, y=np.maximum(y, LOG_FLOOR), mode="lines", name=labels[i], line=styles[i],
                                     legendgroup=str(i), showlegend=(k == 0), hovertemplate=_hover(labels[i])), row=row, col=col)
            fig.add_hline(y=max(tol, LOG_FLOOR), line=dict(color=styles[i]["color"], width=1, dash="dot"), row=row, col=col)
        fig.update_yaxes(type="log", title_text=_RECOVERY_YTITLE, title_font=dict(size=10, color=T.MUTED), row=row, col=col)
    rec = runs[0].recovery
    for xv, lab, anchor in ((rec["t_L"], "last pulse<br>ends", "center"), (rec["censor_limit"], "censoring<br>limit", "right")):
        fig.add_vline(x=xv, line=dict(color=T.MUTED, width=1, dash="dashdot"))
        for xr in ("x", "x2"):
            fig.add_annotation(x=xv, y=1.0, xref=xr, yref="paper", yanchor="bottom", xanchor=anchor, text=lab, showarrow=False,
                               yshift=22, font=dict(size=10, color=T.MUTED), name="marker")
    t_end = max(float(r.series["t"][-1]) for r in runs)
    fig.update_xaxes(range=list(t_range) if t_range is not None else [0.0, t_end])
    fig.update_xaxes(title_text="model time (h)", title_font=dict(size=11, color=T.MUTED), title_standoff=10, row=rows, col=1)
    fig.update_xaxes(title_text="model time (h)", title_font=dict(size=11, color=T.MUTED), title_standoff=10, row=rows - 1, col=2)
    fig.update_layout(template=T.TEMPLATE, height=235 * rows + 230, title=title, margin=dict(l=70, r=20, t=110, b=72 + 24 * len(runs)),
                      legend=dict(orientation="h", yref="container", yanchor="bottom", y=0.0, xref="container", x=0.0, xanchor="left"))
    for ann in fig.layout.annotations:
        if ann.name not in ("pulse", "marker"):
            ann.font = dict(size=12, color=T.TEXT)
    return fig, []

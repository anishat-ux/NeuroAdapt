"""Controlled-experiment runner: the 2x2 design under a fixed protocol.

For each of the four cells (Reference/Altered M_bias x Reference/Altered glia) the SAME
protocol is run twice: a single standardized input (n = 1, horizon matched to the repeated
run) and the repeated identical input, each followed by recovery. Outcomes are computed
relative to each cell's OWN baseline and reported separately (never combined into a score).

No direction is imposed: the altered cells may recover faster, slower, equally, or enter a
persistent state. Everything is exploratory; nothing here represents human neural systems
or established bipolar-disorder profiles.
"""

from __future__ import annotations

from typing import Dict, Optional

from .equilibria import classify_end
from .outcomes import (
    OUTCOME_SPECS, classify_difference, compare_repeated_single, compute_outcomes, effects_2x2, flatten,
)
from .params import AnalysisSettings, SolverSettings
from .protocol import single_input_protocol
from .scenarios import CELLS, Scenario, build_2x2
from .simulate import simulate


def run_cell(cond, cal, protocol, solver: SolverSettings, an: AnalysisSettings, keep_outcomes: bool = False) -> dict:
    """Single and repeated runs for one condition. Returns a plain dict (picklable)."""
    r = cond.baseline_result
    out = {"name": cond.name, "M": cond.M, "baseline_status": r.status, "baseline_class": r.baseline_class,
           "baseline_notes": list(r.notes), "baseline_x": list(cond.baseline.x) if r.status == "ok" else None,
           "Mr_base": r.Mr_base}
    if r.status != "ok":
        return out
    ref_b = cal.baseline()
    for tag, proto in (("single", single_input_protocol(protocol)), ("repeated", protocol)):
        tr = simulate(cond.mp, cal.derived, cond.baseline, proto, solver)
        o = compute_outcomes(tr, cond.baseline, ref_b, an)
        out[tag] = flatten(o, an)
        out[f"end_{tag}"] = classify_end(cond.mp, cal.derived, cond.baseline, tr.X[-1])
        if keep_outcomes:
            out[f"outcomes_{tag}"] = o
            out[f"traj_{tag}"] = tr
    if keep_outcomes:
        out["comparison"] = compare_repeated_single(out["outcomes_repeated"], out["outcomes_single"],
                                                    out["traj_single"], cond.baseline, an)
    return out


def contrasts(cells: Dict[str, dict], mp_ref, an: AnalysisSettings, which: str = "repeated") -> dict:
    """Per-outcome classification of c10, c01, c11 against c00, plus 2x2 main effects.

    Raw differences are always included. Labels use the neutral band for each f in an.f_band_set.
    """
    out: dict = {"classification": {}, "effects": {}}
    c00 = cells["c00"]
    if c00.get("baseline_status") != "ok" or which not in c00:
        return out
    for name in OUTCOME_SPECS:
        y = {c: (cells[c].get(which, {}).get(name) if cells[c].get("baseline_status") == "ok" else None)
             for c in CELLS}
        missing = {c: cells[c].get("baseline_status") != "ok" for c in CELLS}
        out["effects"][name] = effects_2x2(y["c00"], y["c10"], y["c01"], y["c11"])
        for c in ("c10", "c01", "c11"):
            if missing[c]:
                out["classification"].setdefault(name, {})[c] = {"label": "no stable baseline (not comparable)"}
                continue
            out["classification"].setdefault(name, {})[c] = {
                f"{f:g}": classify_difference(name, y[c], y["c00"], mp_ref, an, f_band=f) for f in an.f_band_set}
    return out


def run_2x2(ref_mp, cal, M_alt: float, scenario: Scenario, protocol, solver: Optional[SolverSettings] = None,
            an: Optional[AnalysisSettings] = None, keep_outcomes: bool = False) -> dict:
    """Build the four cells and run them under one protocol."""
    solver = solver or SolverSettings()
    an = an or AnalysisSettings()
    conds = build_2x2(ref_mp, cal, M_alt, scenario)
    cells = {c: run_cell(conds[c], cal, protocol, solver, an, keep_outcomes) for c in CELLS}
    return {"cells": cells, "conditions": conds, "contrasts": contrasts(cells, ref_mp, an),
            "protocol": protocol, "scenario": scenario.describe(), "M_alt": M_alt}

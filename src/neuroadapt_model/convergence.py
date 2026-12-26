"""Solver convergence study at the level of SCIENTIFIC OUTCOMES.

A universal state-level threshold (e.g. 1e-6) is not imposed. Instead each outcome (peaks,
stress AUC, synaptic deviations, residuals, recovery times, censoring) is compared against
a tight-tolerance reference solution, with error measured relative to max(|reference|,
outcome floor). The acceptance rule is tied to the analysis resolution:

    acceptable if every outcome error <= 10% of the smallest neutral band tested (1%),
    i.e. <= 1e-3 relative (or within the outcome floor), AND censoring status agrees.

Recovery times are root-refined on the dense output, so their error is the integration
error, not an output-grid error.
"""

from __future__ import annotations

import time
from typing import Dict, Optional

import numpy as np

from .outcomes import OUTCOME_SPECS, compute_outcomes, flatten
from .params import AnalysisSettings, SolverSettings
from .simulate import simulate

DEFAULT_LADDER = (1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9, 1e-10)
ACCEPT_REL = 1e-3  # 10% of the smallest neutral band (1%)


def solver_for(method: str, rtol: float, atol_factor: float = 1e-2) -> SolverSettings:
    return SolverSettings(method=method, rtol=rtol, atol=rtol * atol_factor)


def run_flat(mp, dv, baseline, ref_baseline, protocol, solver: SolverSettings,
             an: Optional[AnalysisSettings] = None) -> dict:
    """Run one protocol and return {flat outcomes, wall time, nfev}."""
    an = an or AnalysisSettings()
    t0 = time.perf_counter()
    tr = simulate(mp, dv, baseline, protocol, solver)
    out = compute_outcomes(tr, baseline, ref_baseline, an)
    wall = time.perf_counter() - t0
    return {"flat": flatten(out, an), "wall": wall, "nfev": tr.nfev, "outcomes": out}


def compare_flat(flat: dict, flat_ref: dict, an: Optional[AnalysisSettings] = None) -> dict:
    """Per-outcome error relative to max(|ref|, floor); censoring mismatches are flagged."""
    an = an or AnalysisSettings()
    errs: Dict[str, float] = {}
    censor_mismatch = []
    for name, (kind, _conv, fk) in OUTCOME_SPECS.items():
        y, yr = flat[name], flat_ref[name]
        if (y is None) != (yr is None):
            censor_mismatch.append(name)
            errs[name] = float("inf")
            continue
        if y is None:
            continue
        floor = an.outcome_floors[fk]
        errs[name] = abs(y - yr) / max(abs(yr), floor)
    worst = max(errs, key=errs.get) if errs else None
    return {"errors": errs, "max_err": errs[worst] if worst else 0.0, "worst_outcome": worst,
            "censor_mismatch": censor_mismatch,
            "acceptable": (not censor_mismatch) and (errs[worst] <= ACCEPT_REL if worst else True)}

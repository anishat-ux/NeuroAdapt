"""Sobol analysis in a TRANSFORMED admissible parameter space (Decision 4, conditional approval).

Transformation (documented, applied only to two parameters):
    f_conv = f_lo + u_f (f_max - f_lo),   f_lo = 0.2,  f_max = min(0.9, k_E (1 + eps_M Mp0) / k_Ad)
             -> xi = f_conv k_Ad / [k_E (1 + eps_M Mp0)] <= 1 by construction.
    C_S    = C_lo + u_C (2 - C_lo),       C_lo = max(0.1, Cy0)
             -> C_S >= Cy0 by construction (so S0 = 0).
`u_f`, `u_C` are independent U[0,1] inputs. Mp0 and Cy0 are computed from the OTHER sampled parameters (neither depends on
C_S or f_conv). All other parameters keep their registered ranges and scales (a_S via a log1p transform).

If the admissible interval is EMPTY (f_max < f_lo, or Cy0 > 2) the draw is INVALID and is reported with that reason; nothing
is silently discarded. Sobol indices computed here are sensitivity WITHIN THE TRANSFORMED ADMISSIBLE SPACE; they are not
automatically sensitivity across the original registered ranges. Exploratory model; no biological claim.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from .baseline import calibrate_reference
from .params import AnalysisSettings, check_params, errors, make_model_params, make_protocol
from .sensitivity import sampled_specs, unit_to_value

F_LO = 0.2
F_HI = 0.9
C_LO_MIN = 0.1
C_HI = 2.0
TRANSFORMED = {"C_S": "u_C", "f_conv": "u_f"}


def problem_names() -> List[str]:
    """Column names of the unit-hypercube design: transformed inputs replace C_S and f_conv."""
    return [TRANSFORMED.get(s.name, s.name) for s in sampled_specs()]


@dataclass
class Draw:
    label: str  # valid_quiescent | valid_non_quiescent | rejected_empty_interval_f | rejected_empty_interval_C_S | rejected_params | rejected_calibration
    reasons: List[str]
    values: Optional[dict] = None
    mp: object = None
    cal: object = None
    f_max: Optional[float] = None
    C_lo: Optional[float] = None
    Mr0: Optional[float] = None


def map_unit(u: Sequence[float]) -> Draw:
    """Map one unit-hypercube row to a parameter set via the documented transformation and classify it."""
    ss = sampled_specs()
    names = problem_names()
    assert len(u) == len(ss)
    base = {}
    uf = uc = None
    for s, nm, ui in zip(ss, names, u):
        if s.name == "f_conv":
            uf = ui
        elif s.name == "C_S":
            uc = ui
        else:
            base[s.name] = unit_to_value(ui, s)
    an = AnalysisSettings()
    try:
        tmp = make_model_params(base)  # C_S, f_conv at their defaults; calibration quantities do not depend on them
        cal0 = calibrate_reference(tmp, an.quiescent_Mr_max)
    except Exception as e:  # report
        return Draw("rejected_params", [f"build/calibration failed: {e}"])
    conv0 = tmp.k_E * (1.0 + tmp.eps_M * cal0.Mp0)
    f_max = min(F_HI, conv0 / tmp.k_Ad)
    C_lo = max(C_LO_MIN, cal0.Cy0)
    d = Draw("", [], None, None, None, f_max, C_lo, cal0.Mr0)
    if f_max < F_LO:
        d.label, d.reasons = "rejected_empty_interval_f", [f"f_max={f_max:.4g} < f_lo={F_LO}"]
        return d
    if C_lo > C_HI:
        d.label, d.reasons = "rejected_empty_interval_C_S", [f"Cy0={cal0.Cy0:.4g} > {C_HI}"]
        return d
    vals = dict(base)
    vals["f_conv"] = F_LO + uf * (f_max - F_LO)
    vals["C_S"] = C_lo + uc * (C_HI - C_lo)
    try:
        mp = make_model_params(vals)
    except Exception as e:
        d.label, d.reasons = "rejected_params", [f"build failed: {e}"]
        return d
    viol = errors(check_params(mp, make_protocol({}), an))
    if viol:
        d.label, d.reasons = "rejected_params", [v.code for v in viol]
        return d
    cal = calibrate_reference(mp, an.quiescent_Mr_max)
    cal_err = [v.code for v in cal.checks if v.severity == "error"]
    if cal_err:  # should never happen after the transformation; reported if it does
        d.label, d.reasons = "rejected_calibration", cal_err
        return d
    d.values, d.mp, d.cal = vals, mp, cal
    d.label = "valid_quiescent" if cal.quiescent else "valid_non_quiescent"
    return d


# ---------------------------------------------------------------------------------------
# Evaluation worker (parallel-safe)
# ---------------------------------------------------------------------------------------
OUTPUTS = ("persistent", "log10_1p_S_AUC", "W1_D_max", "peak_N1_max")


def worker_draw(args: dict) -> dict:
    """Reference-only outcomes of one transformed draw under each named protocol."""
    from .sensitivity import eval_reference_only

    d = map_unit(args["u"])
    res = {"idx": args["idx"], "label": d.label, "reasons": d.reasons, "Mr0": d.Mr0}
    if d.mp is None:
        return res
    ev = eval_reference_only(d.mp, d.cal, args["protos"], args["solver_kw"], AnalysisSettings())
    res["out"] = {}
    for pn, r in ev.items():
        f = r["flat"]
        res["out"][pn] = {"persistent": 1.0 if r["end"] == "persistent" else 0.0,
                          "log10_1p_S_AUC": float(np.log10(1.0 + f["S_AUC"])),
                          "W1_D_max": f["W1_D_max"], "peak_N1_max": f["peak_N1_max"]}
    return res


# ---------------------------------------------------------------------------------------
# SALib wrapper
# ---------------------------------------------------------------------------------------
def salib_problem(names: Sequence[str], bounds: Optional[Sequence[Tuple[float, float]]] = None) -> dict:
    return {"num_vars": len(names), "names": list(names), "bounds": [list(b) for b in (bounds or [(0.0, 1.0)] * len(names))]}


def sobol_sample(problem: dict, N: int, seed: int) -> np.ndarray:
    from SALib.sample import sobol as sobol_sampler

    return sobol_sampler.sample(problem, N, calc_second_order=False, scramble=True, seed=seed)


def sobol_analyze(problem: dict, Y: np.ndarray, num_resamples: int = 200, seed: int = 0) -> dict:
    """First-order and total indices with bootstrap confidence intervals (calc_second_order = False)."""
    from SALib.analyze import sobol as sobol_an

    r = sobol_an.analyze(problem, np.asarray(Y, float), calc_second_order=False, num_resamples=num_resamples,
                         conf_level=0.95, print_to_console=False, seed=seed)
    return {"names": problem["names"], "S1": np.asarray(r["S1"]), "S1_conf": np.asarray(r["S1_conf"]),
            "ST": np.asarray(r["ST"]), "ST_conf": np.asarray(r["ST_conf"])}


# ---------------------------------------------------------------------------------------
# Mapping-only worker (no ODE evaluation): classification and transformed values of a unit row
# ---------------------------------------------------------------------------------------
def worker_map(args: dict) -> dict:
    """Classify one unit row through the transformation; returns label, reasons and the values needed for reporting."""
    u = args["u"]
    d = map_unit(u)
    ss = sampled_specs()
    base = {s.name: unit_to_value(ui, s) for s, ui in zip(ss, u) if s.name not in TRANSFORMED}
    out = {"idx": args["idx"], "label": d.label, "reasons": d.reasons, "f_max": d.f_max, "C_lo": d.C_lo, "Mr0": d.Mr0,
           "base": base, "f_conv": None, "C_S": None, "xi": None, "Cy0": None}
    if d.mp is not None:
        mp, cal = d.mp, d.cal
        out["f_conv"], out["C_S"] = mp.f_conv, mp.C_S
        out["xi"] = mp.f_conv * mp.k_Ad / (mp.k_E * (1.0 + mp.eps_M * cal.Mp0))
        out["Cy0"] = cal.Cy0
    return out

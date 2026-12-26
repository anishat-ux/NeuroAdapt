"""Sensitivity-analysis infrastructure (sampling, classification, PRCC).

Morris/Sobol designs are NOT provided: about 74% of draws from the registered ranges violate
a validity condition (C_S < Cy0, xi > 1) or have a non-quiescent baseline, so the one-at-a-time
steps of such designs rarely have two valid endpoints. Local one-at-a-time screening around
the frozen Reference and Latin-hypercube + PRCC on the valid subset are used instead.


Samples the Reference parameter set from the registered exploratory ranges (honouring
lin/log scales), classifies every sample, evaluates outcomes, and summarises effects.
Constraint-rejected samples are COUNTED AND REPORTED, never silently dropped.

Sample classes
  valid_quiescent       valid calibration and a quiescent Reference baseline (primary set)
  valid_non_quiescent   valid calibration but Mr0 >= the quiescent threshold (reported)
  rejected_calibration  a validity condition fails (e.g. xi > 1, C_S < Cy0); reported
  rejected_params       load-time parameter constraints fail; reported

`a_S` has scale 'log' with lower bound 0, so it is sampled with a log1p transform.
Everything is exploratory; results describe the model, not human neural systems.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.stats import qmc, rankdata

from .baseline import calibrate_reference
from .params import AnalysisSettings, check_params, errors, make_model_params, make_protocol
from .registry import REGISTRY, ParamSpec, specs

#: parameters never sampled (condition-level, linked, or calibration anchors)
EXCLUDE = {"M", "K_A2A_m", "N_base_ref"}


def sampled_specs(surge: bool = False) -> List[ParamSpec]:
    """Parameters varied in sensitivity analysis (model section; not fixed/anchored/excluded)."""
    out = []
    for s in specs():
        if s.section != "model" or s.name in EXCLUDE or s.scale == "fixed" or s.value_class == "D":
            continue
        out.append(s)
    return out


def _range(spec: ParamSpec, surge: bool) -> Tuple[float, float]:
    lo, hi = spec.sample_range
    if surge and spec.name == "a_S":
        hi = spec.hard_range[1]
    return lo, hi


def unit_to_value(u: float, spec: ParamSpec, surge: bool = False) -> float:
    lo, hi = _range(spec, surge)
    if spec.scale == "log":
        if lo > 0:
            return float(math.exp(math.log(lo) + u * (math.log(hi) - math.log(lo))))
        return float(math.expm1(u * math.log1p(hi)))  # log1p transform when the lower bound is 0
    return float(lo + u * (hi - lo))


def lhs(n: int, d: int, seed: int) -> np.ndarray:
    return qmc.LatinHypercube(d=d, seed=seed).random(n)


def sample_vectors(n: int, seed: int, surge: bool = False, overrides: Optional[dict] = None) -> List[dict]:
    """n parameter dictionaries (Latin hypercube over the sampled specs)."""
    ss = sampled_specs(surge)
    U = lhs(n, len(ss), seed)
    out = []
    for row in U:
        d = {s.name: unit_to_value(u, s, surge) for s, u in zip(ss, row)}
        if overrides:
            d.update(overrides)
        out.append(d)
    return out


@dataclass
class SampleClass:
    label: str
    reasons: List[str]
    mp: object = None
    cal: object = None


def classify_sample(values: dict, an: Optional[AnalysisSettings] = None, proto_overrides: Optional[dict] = None) -> SampleClass:
    """Build and classify one parameter vector (see module docstring)."""
    an = an or AnalysisSettings()
    try:
        mp = make_model_params(values)
    except Exception as e:  # report
        return SampleClass("rejected_params", [f"build failed: {e}"])
    proto = make_protocol(proto_overrides or {})
    persistent = values.get("inv_tau_W1", 1.0) == 0.0 and values.get("inv_tau_W2", 1.0) == 0.0
    viol = errors(check_params(mp, proto, an, persistent_plasticity=persistent))
    if viol:
        return SampleClass("rejected_params", [f"{v.code}" for v in viol])
    cal = calibrate_reference(mp, an.quiescent_Mr_max)
    cal_err = [v.code for v in cal.checks if v.severity == "error"]
    if cal_err:
        return SampleClass("rejected_calibration", cal_err, mp, cal)
    return SampleClass("valid_quiescent" if cal.quiescent else "valid_non_quiescent", [], mp, cal)


# ---------------------------------------------------------------------------------------
# PRCC and summaries
# ---------------------------------------------------------------------------------------
def prcc(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Partial rank correlation of each column of X with y (rank-transformed, linear partialling).

    Rows with non-finite y are dropped. Returns NaN for constant columns.
    """
    ok = np.isfinite(y)
    X, y = X[ok], y[ok]
    n, d = X.shape
    if n < d + 3 or np.ptp(y) == 0:
        return np.full(d, np.nan)
    R = np.column_stack([rankdata(X[:, j]) for j in range(d)])
    ry = rankdata(y)
    out = np.full(d, np.nan)
    for j in range(d):
        if np.ptp(R[:, j]) == 0:
            continue
        others = np.delete(R, j, axis=1)
        A = np.column_stack([np.ones(n), others])
        res_x = R[:, j] - A @ np.linalg.lstsq(A, R[:, j], rcond=None)[0]
        res_y = ry - A @ np.linalg.lstsq(A, ry, rcond=None)[0]
        den = math.sqrt(float(res_x @ res_x) * float(res_y @ res_y))
        out[j] = float(res_x @ res_y) / den if den > 0 else np.nan
    return out


# ---------------------------------------------------------------------------------------
# Parallel-safe workers (top-level functions; plain-dict arguments and results)
# ---------------------------------------------------------------------------------------
KEY_OUTCOMES = ("peak_N1_max", "peak_N2_max", "G_peak", "S_peak", "S_AUC", "S_res_abs", "W1_D_max", "W2_D_max",
                "W1_end", "W2_end", "rec_overall", "res_abs_U", "res_abs_Mr")
DEFAULT_PRESETS = (("G1", "reduce"), ("G2", "increase"), ("G3", "reduce"), ("G4", "increase"))


def _proto(p: dict):
    return make_protocol(p)


def _trim(flat: dict) -> dict:
    return {k: flat[k] for k in KEY_OUTCOMES}


def eval_reference_only(mp, cal, protos: Dict[str, dict], solver_kw: dict, an: AnalysisSettings) -> dict:
    """Reference condition (c00) under each named protocol: trimmed outcomes + end fate."""
    from .equilibria import classify_end
    from .outcomes import compute_outcomes, flatten
    from .params import SolverSettings
    from .simulate import simulate

    solver = SolverSettings(**solver_kw)
    b0 = cal.baseline()
    out = {}
    for name, pdict in protos.items():
        tr = simulate(mp, cal.derived, b0, _proto(pdict), solver)
        flat = flatten(compute_outcomes(tr, b0, b0, an), an)
        end = classify_end(mp, cal.derived, b0, tr.X[-1])
        out[name] = {"flat": _trim(flat), "end": end["label"], "end_S": end["S_end"]}
    return out


def worker_oat(args: dict) -> dict:
    """One local one-at-a-time perturbation of the frozen Reference."""
    an = AnalysisSettings()
    values = args["values"]
    sc = classify_sample(values, an)
    res = {"name": args["name"], "mult": args["mult"], "value": args["value"], "class": sc.label,
           "reasons": sc.reasons}
    if sc.label in ("valid_quiescent", "valid_non_quiescent"):
        res["protocols"] = eval_reference_only(sc.mp, sc.cal, args["protos"], args["solver_kw"], an)
    return res


def worker_sample(args: dict) -> dict:
    """One LHS sample: Reference-only outcomes plus 2x2 cells for each preset under each protocol."""
    from .equilibria import classify_end
    from .outcomes import compute_outcomes, flatten
    from .params import SolverSettings
    from .protocol import single_input_protocol
    from .scenarios import Scenario, build_condition
    from .simulate import simulate

    an = AnalysisSettings()
    solver = SolverSettings(**args["solver_kw"])
    sc = classify_sample(args["values"], an)
    res = {"id": args["id"], "class": sc.label, "reasons": sc.reasons}
    if sc.label != "valid_quiescent":
        return res
    mp, cal = sc.mp, sc.cal
    b0 = cal.baseline()
    M_alt = args["M_alt"]
    conds = {"c00": build_condition(mp, cal, "c00"), "c10": build_condition(mp, cal, "c10", M=M_alt)}
    for pre, d in args["presets"]:
        scn = Scenario(pre, d)
        conds[f"c01:{pre}"] = build_condition(mp, cal, f"c01 {pre}", scenario=scn)
        conds[f"c11:{pre}"] = build_condition(mp, cal, f"c11 {pre}", M=M_alt, scenario=scn)
    res["baseline"] = {k: c.baseline_result.status for k, c in conds.items()}
    res["protocols"] = {}
    for pname, pdict in args["protos"].items():
        proto = _proto(pdict)
        per_cond = {}
        for key, c in conds.items():
            if c.baseline_result.status != "ok":
                per_cond[key] = {"status": c.baseline_result.status}
                continue
            entry = {"status": "ok"}
            for tag, pr in (("single", single_input_protocol(proto)), ("repeated", proto)):
                tr = simulate(c.mp, cal.derived, c.baseline, pr, solver)
                flat = flatten(compute_outcomes(tr, c.baseline, b0, an), an)
                entry[tag] = _trim(flat)
                entry[f"end_{tag}"] = classify_end(c.mp, cal.derived, c.baseline, tr.X[-1])["label"]
            per_cond[key] = entry
        res["protocols"][pname] = per_cond
    return res

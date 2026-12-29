"""Shared helpers for the threshold and identifiability analysis. READ-ONLY with respect to the project.

This module calls the SAME frozen engine functions the app calls (`engine_bridge.run` is the reference implementation) but
lets the analysis vary what the app keeps fixed: the solver settings, the outcome-analysis settings, and the fate-classification
tolerances. It does not define any equation, parameter value or model; it never writes to `profiles/`, `results/`, `src/`,
`configs/` or `app/`. Every value tried is an analysis probe, not a proposed parameter value.

A "case" is one simulation of the locked primary protocol (A-secondary) with some of the 16 adjustable parameters moved away
from their frozen Reference values (M_bias stays 0).
"""
from __future__ import annotations

import dataclasses
import math
import os
import sys
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from app.core import engine_bridge as eb  # noqa: E402  (loads the frozen Reference and puts src/ on the path)
from neuroadapt_model import equilibria as EQ  # noqa: E402
from neuroadapt_model.baseline import solve_condition_baseline  # noqa: E402
from neuroadapt_model.outcomes import compute_outcomes, flatten  # noqa: E402
from neuroadapt_model.params import SolverSettings, check_params, errors, make_protocol, replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402
from neuroadapt_model.state import IDX, STATE_NAMES  # noqa: E402
from scipy.integrate import solve_ivp  # noqa: E402
from scipy.optimize import root  # noqa: E402

ENG = eb.load_engine()
PRIMARY = "A-secondary"
#: The 16 adjustable parameters, grouped as in the app (astrocytic, purinergic, microglial, plasticity).
PARAMS: Tuple[str, ...] = ("V_G", "K_G", "phi_Ca", "tau_Ca", "a_N", "k_E", "k_Ad", "r7", "s_M", "k_X7", "k_Cy", "k_off",
                           "eta1", "eta2", "kappa1", "lambda2")
assert set(PARAMS) == set(eb.ADJUSTABLE_MODEL_PARAMS)
REF: Dict[str, float] = {p: float(getattr(ENG.mp, p)) for p in PARAMS}
BOUNDS: Dict[str, Tuple[float, float]] = {p: (float(REGISTRY[p].sample_range[0]), float(REGISTRY[p].sample_range[1])) for p in PARAMS}
SCALE: Dict[str, str] = {p: REGISTRY[p].scale for p in PARAMS}
STATES_12 = tuple(STATE_NAMES)
DEFAULT_SOLVER = ENG.cfg.solver

#: Floors used to turn an absolute change into a relative effect (the engine's own outcome floors, plus 1e-3 for the others),
#: so that a change in a quantity that is ~0 at Reference is not reported as an enormous percentage.
AN = ENG.cfg.analysis
FLOORS = {"D_peak_exc": 1e-3, "N1_peak": AN.outcome_floors["peak_N"], "N2_peak": AN.outcome_floors["peak_N"],
          "W1_Dmax": AN.outcome_floors["D_W"], "W2_Dmax": AN.outcome_floors["D_W"], "W1_end_dev": AN.outcome_floors["residual"],
          "W2_end_dev": AN.outcome_floors["residual"], "Ca_peak_exc": 1e-3, "G_peak": AN.outcome_floors["peak_G"],
          "Mr_peak_exc": AN.floors["Mr"], "Cy_peak_exc": AN.floors["Cy"], "S_peak": AN.outcome_floors["S_peak"],
          "S_AUC": AN.outcome_floors["S_AUC"], "R_min": 1e-3, "R_end_dev": 1e-3, "rec_h": AN.outcome_floors["recovery_time"]}
KEYS = tuple(FLOORS)


def param_values(p: str, mults: Iterable[float]) -> List[float]:
    lo, hi = BOUNDS[p]
    return [REF[p] * m for m in mults if lo - 1e-12 <= REF[p] * m <= hi + 1e-12]


def range_grid(p: str, n: int = 17) -> List[float]:
    """n values from the lower to the upper registered bound (log-spaced for log-scale parameters; the endpoints included)."""
    lo, hi = BOUNDS[p]
    if SCALE[p] == "log" and lo > 0:
        v = np.geomspace(lo, hi, n)
    else:
        v = np.linspace(lo, hi, n)
    return [float(x) for x in v]


# ------------------------------------------------------------------------------------------------ fate (mirror of classify_end)
def fate_label(mp, dv, baseline, x_end, T: float = 4000.0, tol: float = 1e-3, method: str = "Radau",
               rtol: float = 1e-8, atol: float = 1e-10) -> dict:
    """Same logic as `neuroadapt_model.equilibria.classify_end`, with the integration settings exposed.
    At the defaults it must return the engine's own answer (checked in `01_baseline.py`)."""
    f = EQ.make_f(mp, dv, baseline.N1, baseline.N2)
    low = np.array(baseline.x)
    if EQ.scaled_distance(x_end, low) <= tol:
        return {"label": "recovered", "time": 0.0, "S_end": float(low[IDX["S"]])}

    def ev(t, y):
        return tol - EQ.scaled_distance(y, low)

    ev.terminal, ev.direction = True, 1
    res = solve_ivp(lambda t, y: f(y), (0.0, T), np.asarray(x_end, float), method=method, rtol=rtol, atol=atol, events=ev)
    if len(res.t_events[0]):
        return {"label": "recovered", "time": float(res.t_events[0][0]), "S_end": float(low[IDX["S"]])}
    xf = res.y[:, -1]
    sol = root(f, xf, method="hybr", tol=1e-13)
    if np.all(np.isfinite(sol.x)) and np.max(np.abs(f(sol.x))) < 1e-8:
        if EQ.scaled_distance(sol.x, low) <= tol:
            return {"label": "recovered", "time": float(res.t[-1]), "S_end": float(low[IDX["S"]])}
        es = EQ.eigen_summary(EQ.numerical_jacobian(f, sol.x))
        if es["stable"]:
            return {"label": "persistent", "time": float(res.t[-1]), "S_end": float(sol.x[IDX["S"]])}
    return {"label": "unsettled", "time": float(res.t[-1]), "S_end": float(xf[IDX["S"]])}


# ------------------------------------------------------------------------------------------------ one case
def make_solver(method: Optional[str] = None, rtol: Optional[float] = None, atol: Optional[float] = None) -> SolverSettings:
    return dataclasses.replace(DEFAULT_SOLVER, **{k: v for k, v in (("method", method), ("rtol", rtol), ("atol", atol)) if v is not None})


def case(overrides: Optional[Dict[str, float]] = None, protocol: str = PRIMARY, solver: Optional[SolverSettings] = None,
         analysis=None, light: bool = False, want_series: bool = True, want_states: bool = False,
         fate_kw: Optional[dict] = None, baseline_tol: Optional[float] = None, state_dt: float = 0.25) -> dict:
    """Simulate the protocol with `overrides` applied to the Reference. Never raises for an invalid condition.

    light=True    only the fate (recovered / persistent) and a few scalars (fast; used inside bisections)
    want_series   sampled series of 12 states + algebraic outputs (as the app stores them)
    want_states   `X` = the 12 states on a uniform grid of `state_dt` hours (used for trajectory distances)
    """
    eng, an = ENG, analysis or ENG.cfg.analysis
    solver = solver or DEFAULT_SOLVER
    proto = make_protocol(dict(eb.protocol_by_key(protocol).values))
    ov = {k: float(v) for k, v in (overrides or {}).items() if float(v) != float(getattr(eng.mp, k))}
    out: dict = {"ok": False, "status": "invalid", "reason": "", "overrides": dict(ov), "protocol": protocol}
    try:
        if not ov:
            mp, baseline, bclass = eng.mp, eng.cal.baseline(), "identical_to_reference"
        else:
            mp = replace_params(eng.mp, M=0.0, **ov)
            pre = errors(check_params(mp, proto, an))
            if pre:
                out["reason"] = "constraint: " + "; ".join(str(v) for v in pre)[:140]
                return out
            kw = {} if baseline_tol is None else {"tol": baseline_tol}
            br = solve_condition_baseline(eng.mp, eng.cal, mp, an.quiescent_Mr_max, **kw)
            if br.status != "ok":
                out["reason"] = f"no stable low-stress resting baseline ({br.status})"
                return out
            baseline, bclass = br.baseline, br.baseline_class
        viol = check_params(mp, proto, an)
        if errors(viol):
            out["reason"] = "constraint: " + "; ".join(str(v) for v in errors(viol))[:140]
            return out
        t0 = time.perf_counter()
        traj = simulate(mp, eng.cal.derived, baseline, proto, solver)
        out["sim_s"] = time.perf_counter() - t0
        fk = dict(fate_kw or {})
        fate = fate_label(mp, eng.cal.derived, baseline, traj.X[-1], **fk) if fk else EQ.classify_end(mp, eng.cal.derived, baseline, traj.X[-1])
        out.update(ok=True, status="ok", reason="", baseline_class=bclass, fate=fate["label"], fate_time_h=fate["time"],
                   S_end_state=fate["S_end"], hash_exact=traj.hash_exact(), hash_rounded=traj.hash_rounded(),
                   baseline={nm: float(v) for nm, v in zip(STATE_NAMES, baseline.x)} | {"N1": baseline.N1, "N2": baseline.N2},
                   t_end=float(proto.t_end), t_L=float(proto.t_last_end), warnings=[str(v) for v in viol if v.severity == "warning"])
        out["S_peak_fast"] = float(np.max(traj.state_at(np.linspace(0.0, traj.t_end, 4001))[:, IDX["S"]]) - baseline.x[IDX["S"]])
        if want_states:
            grid = np.arange(0.0, traj.t_end + 1e-9, state_dt)
            out["X"] = np.asarray(traj.state_at(grid))
            out["grid"] = grid
        if light:
            return out
        res = compute_outcomes(traj, baseline, eng.cal.baseline(), an)
        flat = flatten(res, an)
        rp = res["recovery_primary"]
        out["outcomes"] = {k: (None if flat.get(k) is None else float(flat[k])) for k in eb.KEY_OUTCOMES}
        out["recovery"] = {"overall": dict(rp["overall"]),
                           "per_variable": {v: {k: d.get(k) for k in ("t_rec", "censored", "unperturbed", "s_x", "tol")}
                                            for v, d in rp["per_variable"].items()}}
        if want_series:
            out["series"] = eb._sample(traj, eb._grid(proto, 0.25), eb.ALGEBRAIC_OUTPUTS)
        return out
    except Exception as e:  # a solver failure is reported as an invalid condition, never hidden
        out.update(ok=False, status="invalid", reason=f"{type(e).__name__}: {str(e)[:120]}")
        return out


# ------------------------------------------------------------------------------------------------ metrics
def metrics(c: dict) -> Dict[str, Optional[float]]:
    """The key outputs of one case (None for an invalid case). Peaks are excess above the run's OWN resting baseline."""
    if not c.get("ok"):
        return {k: None for k in KEYS}
    s, b, o = c["series"], c["baseline"], c["outcomes"]
    exc = lambda v: float(max(np.max(np.asarray(s[v]) - b[v]), 0.0))  # noqa: E731
    ov = c["recovery"]["overall"]
    return {"D_peak_exc": exc("D"), "N1_peak": o["peak_N1_max"], "N2_peak": o["peak_N2_max"], "W1_Dmax": o["W1_D_max"],
            "W2_Dmax": o["W2_D_max"], "W1_end_dev": float(s["W1"][-1] - b["W1"]), "W2_end_dev": float(s["W2"][-1] - b["W2"]),
            "Ca_peak_exc": exc("Ca"), "G_peak": o["G_peak"], "Mr_peak_exc": exc("Mr"), "Cy_peak_exc": exc("Cy"),
            "S_peak": o["S_peak"], "S_AUC": o["S_AUC"], "R_min": float(np.min(s["R"])), "R_end_dev": float(s["R"][-1] - b["R"]),
            "rec_h": None if ov.get("censored") else float(ov["t_rec"])}


def recovery_status(c: dict) -> str:
    if not c.get("ok"):
        return "invalid"
    ov = c["recovery"]["overall"]
    return "censored" if ov.get("censored") else "recovered"


def label(c: dict) -> str:
    """Combined classification used in the tables: invalid | recovered | recovered (slow) | persistent | unsettled.
    'recovered' = fate recovered AND recovery time observed within the window; 'recovered (slow)' = fate recovered but the
    recovery time is censored within the 336 h window."""
    if not c.get("ok"):
        return "invalid"
    if c["fate"] == "recovered":
        return "recovered" if recovery_status(c) == "recovered" else "recovered (slow)"
    return c["fate"]


def rel_effect(key: str, value: Optional[float], ref: Optional[float]) -> Tuple[Optional[float], Optional[float]]:
    """(absolute change, relative change as a fraction of max(|reference|, floor)). None when either value is missing."""
    if value is None or ref is None:
        return None, None
    d = value - ref
    return d, d / max(abs(ref), FLOORS[key])


# ------------------------------------------------------------------------------------------------ threshold search
def fate_of(overrides: Dict[str, float], **kw) -> str:
    """'recovered' | 'persistent' | 'unsettled' | 'invalid' (cheap: simulation plus fate, no outcome analysis)."""
    c = case(overrides, light=True, **kw)
    return c["fate"] if c["ok"] else "invalid"


def bisect_flip(param: str, lo: float, hi: float, rel_tol: float = 1e-9, fixed: Optional[Dict[str, float]] = None,
                max_iter: int = 80, **kw) -> dict:
    """Locate the value between lo and hi where the fate label changes (labels at lo and hi must differ).
    Returns the bracketing values, their labels and the number of evaluations."""
    fixed = dict(fixed or {})
    f = lambda v: fate_of({**fixed, param: v}, **kw)  # noqa: E731
    a, b, la, lb, n = lo, hi, f(lo), f(hi), 2
    if la == lb:
        return {"found": False, "lo": lo, "hi": hi, "label_lo": la, "label_hi": lb, "n_eval": n}
    while abs(b - a) > rel_tol * max(abs(a), abs(b), 1e-12) and n < max_iter:
        m = 0.5 * (a + b)
        lm = f(m)
        n += 1
        if lm == la:
            a = m
        else:
            b = m
    return {"found": True, "lo": a, "hi": b, "label_lo": la, "label_hi": lb, "n_eval": n, "x_star": 0.5 * (a + b)}


# ------------------------------------------------------------------------------------------------ parallel map
def pmap(fn, items: Sequence, workers: Optional[int] = None, chunksize: int = 1) -> list:
    """Run fn over items in separate processes (each loads the frozen engine once). Order is preserved."""
    import multiprocessing as mp
    items = list(items)
    workers = workers or min(6, os.cpu_count() or 2)
    if workers <= 1 or len(items) <= 1:
        return [fn(x) for x in items]
    with mp.get_context("spawn").Pool(workers) as pool:
        return pool.map(fn, items, chunksize=chunksize)


def write_csv(path: Path, rows: List[dict]) -> None:
    import csv
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if v is None else (repr(v) if isinstance(v, float) else v)) for k, v in r.items()})

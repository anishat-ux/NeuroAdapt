"""Outcome definitions (implementation of specification section 5/6 and corrections C, D).

Outcomes are computed from the FULL solver solution (dense output), never from a
downsampled animation payload, and are never combined into a single vulnerability score.

Notation: b_x = a condition's OWN baseline of variable x; t_L = end of the last pulse;
t_end = t_L + T_rec.

  * Peak neuronal response, pulse k, pool i:  max_{t in Omega_k} [N_i(t) - b_Ni]+
  * Stress peak:      max_t [S - b_S]+          Stress AUC+:  integral [S - b_S]+ dt
  * Synaptic deviation: D_i^max = max_t |W_i - b_Wi|, reported with D_i^+ and D_i^- apart.
  * Recovery: |x - b_x| <= max(f * s_x, floor_x) for ALL t' in [t, t + T_conf]; s_x is a
    state-specific scale (peak excursion in the run, or a characteristic scale). Required
    set {G, S, U, W1, W2, Mr, Cy}. Not reached -> right-censored, never NaN, never T_rec.
  * Residual fractions are computed only when the denominator s_x >= floor_x.
  * Signed quantities: signed differences and magnitudes, never percentage ratios.
All floors and fractions are provisional analysis settings, flagged for review.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import brentq

from .algebra import algebraics
from .params import AnalysisSettings
from .protocol import pulse_windows
from .state import IDX


# ---------------------------------------------------------------------------------------
# Sampling helpers
# ---------------------------------------------------------------------------------------
def window_samples(traj, ta: float, tb: float, dt: float):
    """Uniform samples of the dense solution on [ta, tb], honouring segment boundaries.

    Returns (t, X, eps). At a switch time BOTH one-sided limits are included (the state
    is continuous, but algebraic outputs such as N1, N2 jump because eps(t) switches).
    """
    ts, Xs, es = [], [], []
    for part in traj.parts:
        a, b = max(part.seg.t0, ta), min(part.seg.t1, tb)
        if b <= a:
            continue
        n = max(int(math.ceil((b - a) / dt)), 1)
        tt = np.linspace(a, b, n + 1)
        ts.append(tt)
        Xs.append(part.sol(tt).T)
        es.append(np.full(tt.shape, part.seg.eps))
    if not ts:
        return np.array([]), np.empty((0, 12)), np.array([])
    return np.concatenate(ts), np.concatenate(Xs, axis=0), np.concatenate(es)


def _alg_series(traj, baseline, t, X, eps, names: Sequence[str]):
    from .algebra import Algebraics

    out = {n: np.empty(len(t)) for n in names}
    js = {n: Algebraics._fields.index(n) for n in names}
    for i in range(len(t)):
        a = algebraics(X[i], eps[i], traj.mp, traj.dv, baseline.N1, baseline.N2)
        for n in names:
            out[n][i] = a[js[n]]
    return out


def characteristic_scales(mp) -> Dict[str, float]:
    """Fixed per-state scales for the 'characteristic' recovery-scale mode."""
    return {"G": 1.0, "S": 1.0, "U": 1.0, "W1": mp.W_max - mp.W_min, "W2": mp.W_max - mp.W_min,
            "Mr": 1.0, "Cy": mp.q_M / mp.k_C}


# ---------------------------------------------------------------------------------------
# Per-run outcomes
# ---------------------------------------------------------------------------------------
def _peaks(traj, baseline, protocol, an: AnalysisSettings) -> dict:
    wins = pulse_windows(protocol, an.w)
    out = {"N1": [], "N2": []}
    for ta, tb in wins:
        t, X, eps = window_samples(traj, ta, tb, an.peak_dt)
        a = _alg_series(traj, baseline, t, X, eps, ("N1", "N2"))
        out["N1"].append(float(np.max(np.maximum(a["N1"] - baseline.N1, 0.0))))
        out["N2"].append(float(np.max(np.maximum(a["N2"] - baseline.N2, 0.0))))
    res = {}
    for k in ("N1", "N2"):
        seq = out[k]
        first, last = seq[0], seq[-1]
        ratio = last / first if (len(seq) > 1 and first > an.peak_floor) else None
        res[k] = {"per_pulse": seq, "first": first, "last": last, "max": max(seq),
                  "adaptation_ratio": ratio,
                  "adaptation_ratio_note": None if ratio is not None else
                  ("single pulse" if len(seq) == 1 else "undefined (first-pulse peak below floor)")}
    return res


def _recovery_for(traj, protocol, baseline, an: AnalysisSettings, f: float, scales: dict, tg, Xg, mp) -> dict:
    """Per-variable and overall recovery times for tolerance fraction f."""
    tL, t_end = protocol.t_last_end, traj.t_end
    req = list(an.required_recovery)
    sol_last = traj.parts[-1].sol
    dt = tg[1] - tg[0]
    n_conf = int(math.ceil(an.T_conf / dt))
    base = {v: baseline.x[IDX[v]] for v in req}
    tol, dev, unpert = {}, {}, {}
    for v in req:
        s = scales[v]
        tol[v] = max(f * s, an.floors[v])
        dev[v] = np.abs(Xg[:, IDX[v]] - base[v])
        unpert[v] = scales[v] <= an.floors[v]

    def first_ok_index(viol: np.ndarray) -> Optional[int]:
        if t_end - tL < an.T_conf or viol.size <= n_conf:
            return None
        cs = np.concatenate([[0], np.cumsum(viol)])
        for i in range(0, viol.size - n_conf):
            if cs[i + n_conf + 1] - cs[i] == 0:
                return i
        return None

    def crossing(v: str, i: int) -> float:
        """Time in [t_{i-1}, t_i] at which |x_v - b_v| enters its tolerance band."""
        if i == 0:
            return float(tg[0])
        lo, hi = float(tg[i - 1]), float(tg[i])
        g = lambda t: abs(float(sol_last(t)[IDX[v]]) - base[v]) - tol[v]
        if g(lo) <= 0.0:
            return lo
        if g(hi) > 0.0:
            return hi
        return float(brentq(g, lo, hi, xtol=1e-9))

    per = {}
    for v in req:
        if unpert[v]:
            per[v] = {"t_rec": 0.0, "censored": False, "unperturbed": True, "s_x": scales[v],
                      "tol": tol[v], "remaining_fraction": 0.0}
            continue
        i = first_ok_index(dev[v] > tol[v])
        if i is None:
            rem = dev[v][-1] / scales[v]
            per[v] = {"t_rec": None, "censored": True, "unperturbed": False, "s_x": scales[v], "tol": tol[v],
                      "remaining_fraction": float(rem), "lower_bound": float(max(t_end - an.T_conf - tL, 0.0))}
        else:
            per[v] = {"t_rec": crossing(v, i) - tL, "censored": False, "unperturbed": False,
                      "s_x": scales[v], "tol": tol[v], "remaining_fraction": float(dev[v][-1] / scales[v])}

    viol_all = np.zeros(tg.shape, dtype=bool)
    for v in req:
        if not unpert[v]:
            viol_all |= dev[v] > tol[v]
    i = first_ok_index(viol_all)
    if i is None:
        overall = {"t_rec": None, "censored": True, "limiting_variable": None,
                   "lower_bound": float(max(t_end - an.T_conf - tL, 0.0)),
                   "unrecovered": [v for v in req if per[v]["censored"]]}
    else:
        cr = {v: (crossing(v, i) if (not unpert[v] and i > 0 and dev[v][i - 1] > tol[v]) else float(tg[max(i - 1, 0)]))
              for v in req if not unpert[v]}
        if i == 0 or not cr:
            t_all, lim = float(tg[0]), None
        else:
            lim = max(cr, key=cr.get)
            t_all = max(cr.values())
        overall = {"t_rec": t_all - tL, "censored": False, "limiting_variable": lim}
    return {"per_variable": per, "overall": overall, "f": f}


def compute_outcomes(traj, baseline, ref_baseline, an: Optional[AnalysisSettings] = None) -> dict:
    """All outcomes for one run. `baseline` is the condition's OWN baseline and
    `ref_baseline` the Reference baseline (for the secondary 'vs Reference' residuals)."""
    an = an or AnalysisSettings()
    protocol, mp = traj.protocol, traj.mp
    t_end, tL = traj.t_end, protocol.t_last_end

    out: dict = {"t_L": tL, "t_end": t_end, "n_pulses": int(protocol.n)}
    out["peak"] = _peaks(traj, baseline, protocol, an)

    tg, Xg, eg = window_samples(traj, 0.0, t_end, an.grid_dt)
    b = {v: baseline.x[IDX[v]] for v in ("G", "S", "U", "W1", "W2", "Mr", "Cy")}

    # peak glutamate and stress
    out["G_peak"] = float(np.max(np.maximum(Xg[:, IDX["G"]] - b["G"], 0.0)))
    exc_S = np.maximum(Xg[:, IDX["S"]] - b["S"], 0.0)
    out["S_peak"] = float(exc_S.max())
    out["S_AUC"] = float(np.trapezoid(exc_S, tg))
    out["S_res"] = float(traj.parts[-1].sol(t_end)[IDX["S"]] - b["S"])

    # synaptic deviation
    end_state = traj.parts[-1].sol(t_end)
    Lstate = traj.parts[-1].sol(tL) if tL >= traj.parts[-1].seg.t0 else traj.state_at(tL)[0]
    syn = {}
    for w in ("W1", "W2"):
        d = Xg[:, IDX[w]] - b[w]
        k = int(np.argmax(np.abs(d)))
        syn[w] = {"D_max": float(np.max(np.abs(d))), "D_pos": float(max(d.max(), 0.0)),
                  "D_neg": float(max((-d).max(), 0.0)), "signed_at_max": float(d[k]),
                  "t_at_max": float(tg[k]), "at_last_pulse_end": float(Lstate[IDX[w]] - b[w]),
                  "at_end": float(end_state[IDX[w]] - b[w])}
    out["synaptic"] = syn

    # scales (state-specific) and recovery
    peak_exc = {v: float(np.max(np.abs(Xg[:, IDX[v]] - b[v]))) for v in b}
    scales_peak = peak_exc
    scales_char = characteristic_scales(mp)
    recover_grid_t = np.arange(tL, t_end + 0.5 * an.grid_dt, an.grid_dt)
    recover_grid_t = recover_grid_t[recover_grid_t <= t_end + 1e-12]
    if recover_grid_t[-1] < t_end - 1e-12:
        recover_grid_t = np.append(recover_grid_t, t_end)
    Xrec = traj.parts[-1].sol(recover_grid_t).T
    out["recovery"] = {}
    for mode, scales in (("peak_excursion", scales_peak), ("characteristic", scales_char)):
        out["recovery"][mode] = {
            f"{f:g}": _recovery_for(traj, protocol, baseline, an, f, scales, recover_grid_t, Xrec, mp)
            for f in an.f_rec_set
        }
    out["recovery_primary"] = out["recovery"][an.scale_mode][f"{an.f_rec:g}"]
    out["peak_excursion"] = peak_exc

    # residual alteration (own baseline and vs Reference baseline)
    res = {}
    for v in b:
        xe = float(end_state[IDX[v]])
        s = scales_peak[v]
        res[v] = {
            "own": xe - b[v],
            "vs_reference": xe - float(ref_baseline.x[IDX[v]]),
            "fraction_of_peak_excursion": ((xe - b[v]) / s) if s >= an.floors[v] else None,
            "fraction_note": None if s >= an.floors[v] else "not computed (denominator below floor)",
        }
    out["residual"] = res
    return out


# ---------------------------------------------------------------------------------------
# Flat view, classification, 2x2 effects, repeated-vs-single
# ---------------------------------------------------------------------------------------
# name -> (kind, convention, floor key)   kind: 'nonneg' | 'signed' | 'time'
OUTCOME_SPECS: Dict[str, Tuple[str, Optional[str], str]] = {}
for _i in ("N1", "N2"):
    for _k in ("first", "last", "max"):
        OUTCOME_SPECS[f"peak_{_i}_{_k}"] = ("nonneg", None, "peak_N")
OUTCOME_SPECS.update({
    "G_peak": ("nonneg", None, "peak_G"),
    "S_peak": ("nonneg", "worse_if_higher", "S_peak"),
    "S_AUC": ("nonneg", "worse_if_higher", "S_AUC"),
    "S_res_abs": ("nonneg", "worse_if_higher", "residual"),
    "S_res": ("signed", None, "residual"),
})
for _w in ("W1", "W2"):
    OUTCOME_SPECS[f"{_w}_D_max"] = ("nonneg", "worse_if_higher", "D_W")
    OUTCOME_SPECS[f"{_w}_D_pos"] = ("nonneg", None, "D_W")
    OUTCOME_SPECS[f"{_w}_D_neg"] = ("nonneg", None, "D_W")
    OUTCOME_SPECS[f"{_w}_end"] = ("signed", None, "residual")
    OUTCOME_SPECS[f"{_w}_at_last_pulse_end"] = ("signed", None, "residual")
for _v in ("G", "S", "U", "W1", "W2", "Mr", "Cy"):
    OUTCOME_SPECS[f"res_abs_{_v}"] = ("nonneg", "worse_if_higher", "residual")
    OUTCOME_SPECS[f"res_{_v}"] = ("signed", None, "residual")
    OUTCOME_SPECS[f"rec_{_v}"] = ("time", "worse_if_higher", "recovery_time")
OUTCOME_SPECS["rec_overall"] = ("time", "worse_if_higher", "recovery_time")


def flatten(out: dict, an: Optional[AnalysisSettings] = None) -> dict:
    """Scalar view of the primary-mode outcomes. Recovery times: None when right-censored."""
    an = an or AnalysisSettings()
    flat: dict = {}
    for i in ("N1", "N2"):
        for k in ("first", "last", "max"):
            flat[f"peak_{i}_{k}"] = out["peak"][i][k]
    flat["G_peak"] = out["G_peak"]
    flat["S_peak"], flat["S_AUC"] = out["S_peak"], out["S_AUC"]
    flat["S_res"], flat["S_res_abs"] = out["S_res"], abs(out["S_res"])
    for w, d in out["synaptic"].items():
        flat[f"{w}_D_max"], flat[f"{w}_D_pos"], flat[f"{w}_D_neg"] = d["D_max"], d["D_pos"], d["D_neg"]
        flat[f"{w}_end"], flat[f"{w}_at_last_pulse_end"] = d["at_end"], d["at_last_pulse_end"]
    for v, r in out["residual"].items():
        flat[f"res_{v}"], flat[f"res_abs_{v}"] = r["own"], abs(r["own"])
    rec = out["recovery_primary"]
    for v, r in rec["per_variable"].items():
        flat[f"rec_{v}"] = r["t_rec"]
    flat["rec_overall"] = rec["overall"]["t_rec"]
    return flat


def classify_difference(name: str, y_alt, y_ref, mp, an: Optional[AnalysisSettings] = None,
                        f_band: Optional[float] = None) -> dict:
    """Raw difference and a neutral-band label for one outcome. Raw `delta` is ALWAYS shown.

    nonneg: neutral if |delta| <= max(f*|y_ref|, floor).
    signed: neutral if |delta| <= max(f*max(|y_ref|, s_char), floor); the difference and
            magnitudes are reported, never a percentage ratio.
    time:   censored values are lower bounds; the comparison is reported, never NaN.
    Direction labels (better/worse) only where a convention exists; otherwise higher/lower.
    """
    an = an or AnalysisSettings()
    f = an.f_band if f_band is None else f_band
    kind, conv, fk = OUTCOME_SPECS[name]
    floor = an.outcome_floors[fk]
    res = {"name": name, "y_alt": y_alt, "y_ref": y_ref, "kind": kind, "f_band": f}

    if kind == "time" and (y_alt is None or y_ref is None):
        if y_alt is None and y_ref is None:
            res.update(delta=None, label="both censored (not comparable)")
        elif y_alt is None:
            res.update(delta=None, label="worse (alt not recovered; reference recovered)" if conv else "higher (alt censored)")
        else:
            res.update(delta=None, label="better (alt recovered; reference not recovered)" if conv else "lower (ref censored)")
        return res

    delta = y_alt - y_ref
    res["delta"] = delta
    if kind == "signed":
        s_char = (mp.W_max - mp.W_min) if name.startswith("W") else 1.0
        band = max(f * max(abs(y_ref), s_char), floor)
    else:
        band = max(f * abs(y_ref), floor)
    res["band"] = band
    if abs(delta) <= band:
        res["label"] = "neutral"
    else:
        up = delta > 0
        if conv == "worse_if_higher":
            res["label"] = "worse" if up else "better"
        else:
            res["label"] = "higher" if up else "lower"
    if kind == "nonneg":
        res["relative"] = (delta / y_ref) if abs(y_ref) > floor else None
    return res


def effects_2x2(y00, y10, y01, y11) -> dict:
    """Main effects and interaction for one outcome (None if any cell value is missing).

    M effect = mean of the two simple effects of altering M_bias; glia effect likewise;
    interaction = Y11 - Y10 - Y01 + Y00.
    """
    if any(v is None for v in (y00, y10, y01, y11)):
        return {"M": None, "glia": None, "interaction": None,
                "simple": {"M|ref_glia": None, "M|alt_glia": None, "glia|ref_M": None, "glia|alt_M": None},
                "note": "an input cell is censored/undefined"}
    return {
        "M": 0.5 * ((y10 - y00) + (y11 - y01)),
        "glia": 0.5 * ((y01 - y00) + (y11 - y10)),
        "interaction": y11 - y10 - y01 + y00,
        "simple": {"M|ref_glia": y10 - y00, "M|alt_glia": y11 - y01,
                   "glia|ref_M": y01 - y00, "glia|alt_M": y11 - y10},
        "note": None,
    }


def recovered_by(traj, baseline, t: float, an: Optional[AnalysisSettings] = None, f: Optional[float] = None) -> bool:
    """True if every required variable is within tolerance at time t (peak-excursion scales).

    Used to decide whether a single-input response has recovered before the next pulse."""
    an = an or AnalysisSettings()
    f = an.f_rec if f is None else f
    _, Xg, _ = window_samples(traj, 0.0, traj.t_end, an.grid_dt)
    x_t = traj.state_at(t)[0]
    for v in an.required_recovery:
        b = baseline.x[IDX[v]]
        s = float(np.max(np.abs(Xg[:, IDX[v]] - b)))
        if s <= an.floors[v]:
            continue
        if abs(x_t[IDX[v]] - b) > max(f * s, an.floors[v]):
            return False
    return True


def compare_repeated_single(out_n: dict, out_1: dict, single_traj, single_baseline,
                            an: Optional[AnalysisSettings] = None) -> dict:
    """Repeated-vs-single comparison with ratios restricted to meaningful cases.

    * Peaks (nonnegative): difference; ratio only if the single-pulse peak > floor.
    * Signed quantities (W deviations, signed residuals): signed differences and
      magnitudes ONLY (no ratios).
    * S_AUC+: difference and additivity index S_AUC(n)/(n S_AUC(1)), valid only if the
      single response recovered within T_int and S_AUC(1) > floor.
    * Recovery times: difference/ratio only when both are uncensored and positive.
    """
    an = an or AnalysisSettings()
    res: dict = {"peaks": {}, "signed": {}, "recovery": {}}
    n = out_n["n_pulses"]
    for i in ("N1", "N2"):
        pn, p1 = out_n["peak"][i]["max"], out_1["peak"][i]["max"]
        res["peaks"][i] = {"difference": pn - p1,
                           "ratio": (pn / p1) if p1 > an.peak_floor else None,
                           "ratio_note": None if p1 > an.peak_floor else "undefined (single-pulse peak below floor)"}
    for w in ("W1", "W2"):
        a, s = out_n["synaptic"][w], out_1["synaptic"][w]
        res["signed"][w] = {"signed_difference_at_end": a["at_end"] - s["at_end"],
                            "magnitude_repeated": abs(a["at_end"]), "magnitude_single": abs(s["at_end"]),
                            "D_max_difference": a["D_max"] - s["D_max"]}
    p1 = single_traj.protocol
    t_next = p1.t0 + p1.T_int
    rec_ok = recovered_by(single_traj, single_baseline, t_next, an)
    a1 = out_1["S_AUC"]
    valid = rec_ok and a1 > an.outcome_floors["S_AUC"]
    res["S_AUC"] = {"difference": out_n["S_AUC"] - a1,
                    "additivity_index": (out_n["S_AUC"] / (n * a1)) if valid else None,
                    "single_recovered_within_T_int": bool(rec_ok),
                    "note": None if valid else "undefined (single response not recovered within T_int, or S_AUC(1) below floor)"}
    rn, r1 = out_n["recovery_primary"]["overall"], out_1["recovery_primary"]["overall"]
    if rn["t_rec"] is not None and r1["t_rec"] is not None:
        res["recovery"]["overall"] = {"difference": rn["t_rec"] - r1["t_rec"],
                                      "ratio": (rn["t_rec"] / r1["t_rec"]) if (r1["t_rec"] > 0 and rn["t_rec"] > 0) else None}
    else:
        res["recovery"]["overall"] = {"difference": None, "ratio": None,
                                      "note": "at least one censored: not comparable as numbers"}
    return res

"""Read-only mechanistic audit helpers (Decision 2).

NOTHING here changes an equation or a default. Counterfactuals are done in two legitimate ways:
  (i)  evaluating the existing algebraic relations at the SAME state with one term removed
       (a decomposition, not a new model), and
  (ii) re-running the frozen equations with PARAMETER values changed in a copy (ablations).
Ablations are asserted to leave the Reference calibration (derived constants and baseline) unchanged.

The Reference is a mathematical reference condition, not a biologically established typical neural
system. All results concern exploratory parameters.
"""

from __future__ import annotations

import dataclasses
import math
from typing import Dict, List, Optional

import numpy as np

from .algebra import algebraics, sigmoid
from .baseline import calibrate_reference
from .equations import rhs_terms
from .outcomes import compute_outcomes, flatten, window_samples
from .params import AnalysisSettings, SolverSettings, make_model_params, make_protocol
from .state import IDX


# ---------------------------------------------------------------------------------------
# (i) Decompositions at the same state
# ---------------------------------------------------------------------------------------
def drive_terms(x, eps: float, mp, dv, baseline) -> dict:
    """Decompose the synaptic drives I1 and I2 into cue, dopamine-gain, ambient and tonic terms.

    I_i = T_tonic + T_cue + T_DA + T_amb   (identity, tested), where
      T_tonic = W u_tonic (1 - eps_pre a1)           tonic cortical release (W and A1 state included)
      T_cue   = W (u - u_tonic)(1 - eps_pre a1)      cue-driven increment of cortical release
      T_DA    = I - W r - zeta (G-1)                 dopamine term (D1: +W r beta1 d~; D2: divisor effect, <= 0)
      T_amb   = zeta (G-1)                           ambient glutamate
    Counterfactual firing rates N_without_X are the existing logistic evaluated at the same state with the
    term removed (a1 -> 0 for 'without adenosine': both pre- and postsynaptic).
    """
    a = algebraics(x, eps, mp, dv, baseline.N1, baseline.N2)
    u_tonic = 1.0 + mp.mu_g * mp.M
    out = {}
    for pool, W, I, N, th, extra in (("D1", x[IDX["W1"]], a.I1, a.N1, dv.theta1, 0.0),
                                      ("D2", x[IDX["W2"]], a.I2, a.N2, dv.theta2, mp.eps_A2A * a.a2a_n)):
        Wr = W * a.r
        T_amb = mp.zeta * (x[IDX["G"]] - 1.0)
        T_DA = I - Wr - T_amb
        T_tonic = W * u_tonic * (1.0 - mp.eps_pre * a.a1)
        T_cue = W * (a.u - u_tonic) * (1.0 - mp.eps_pre * a.a1)

        def rate(I_, a1_=a.a1):
            return sigmoid(mp.kappa_N * (I_ - th - mp.eps_A1 * a1_ + extra))

        # without adenosine: release suppression and postsynaptic inhibition both removed
        r_noa = a.u
        Wr_noa = W * r_noa
        if pool == "D1":
            I_noa = Wr_noa * (1.0 + mp.beta1 * a.d_tilde) + T_amb
        else:
            I_noa = Wr_noa / (1.0 + mp.beta2 * a.d_tilde * (1.0 - mp.omega * a.a2a_n)) + T_amb
        out[pool] = {"I": I, "T_tonic": T_tonic, "T_cue": T_cue, "T_DA": T_DA, "T_amb": T_amb, "N": N,
                     "N_without_DA": rate(I - T_DA), "N_without_cue": rate(I - T_cue),
                     "N_without_ambient": rate(I - T_amb), "N_without_adenosine": rate(I_noa, 0.0)}
    return out


def baseline_drive(baseline, mp, dv) -> Dict[str, float]:
    a = algebraics(baseline.x, 0.0, mp, dv, baseline.N1, baseline.N2)
    return {"D1": a.I1, "D2": a.I2}


def pulse_samples(traj, protocol, dt_frac: float = 200.0):
    """Fine samples inside each pulse (eps = 1): list of (t, X, eps) per pulse."""
    out = []
    for tk in protocol.onsets():
        dt = protocol.tau_p / dt_frac
        out.append(window_samples(traj, tk, tk + protocol.tau_p, dt))
    return out


def decompose_over_pulses(traj, protocol, baseline, mp, dv) -> dict:
    """Peak and time-averaged contributions to the excess drive during the pulses (all pulses)."""
    base_I = baseline_drive(baseline, mp, dv)
    res = {}
    for pool in ("D1", "D2"):
        acc = {k: 0.0 for k in ("dT_tonic", "T_cue", "T_DA", "T_amb", "dI")}
        dN = {k: 0.0 for k in ("N_full", "d_without_DA", "d_without_cue", "d_without_ambient", "d_without_adenosine")}
        tot_t = 0.0
        peak = {"N": -1.0}
        for t, X, e in pulse_samples(traj, protocol):
            for i in range(len(t) - 1):
                dt = t[i + 1] - t[i]
                if dt <= 0:
                    continue
                d = drive_terms(X[i], e[i], mp, dv, baseline)[pool]
                bT = base_I[pool]
                acc["dT_tonic"] += (d["T_tonic"] - bT) * dt
                acc["T_cue"] += d["T_cue"] * dt
                acc["T_DA"] += d["T_DA"] * dt
                acc["T_amb"] += d["T_amb"] * dt
                acc["dI"] += (d["I"] - bT) * dt
                dN["N_full"] += d["N"] * dt
                dN["d_without_DA"] += (d["N"] - d["N_without_DA"]) * dt
                dN["d_without_cue"] += (d["N"] - d["N_without_cue"]) * dt
                dN["d_without_ambient"] += (d["N"] - d["N_without_ambient"]) * dt
                dN["d_without_adenosine"] += (d["N"] - d["N_without_adenosine"]) * dt
                tot_t += dt
                if d["N"] > peak["N"]:
                    peak = {"N": d["N"], "t": t[i], "terms": d}
        res[pool] = {"time_avg_excess_drive": acc["dI"] / tot_t,
                     "time_avg_terms": {k: v / tot_t for k, v in acc.items()},
                     "fraction_of_excess_drive": {k: (v / acc["dI"] if abs(acc["dI"]) > 1e-15 else float("nan"))
                                                  for k, v in acc.items() if k != "dI"},
                     "time_avg_N": dN["N_full"] / tot_t,
                     "time_avg_N_change_when_removed": {k: v / tot_t for k, v in dN.items() if k != "N_full"},
                     "peak": {"N": peak["N"], "t": peak.get("t"),
                              "terms": {k: peak["terms"][k] for k in ("T_tonic", "T_cue", "T_DA", "T_amb", "I")},
                              "dN_when_removed": {k: peak["terms"][k] - peak["N"] for k in
                                                  ("N_without_DA", "N_without_cue", "N_without_ambient", "N_without_adenosine")}}}
    return res


def plasticity_summary(traj, baseline, mp, dv, protocol) -> dict:
    """Dopamine gate, eligibility and the potentiation/depression integrals of dW/dt over the whole run."""
    t, X, e = window_samples(traj, 0.0, traj.t_end, 0.05)
    keys = ("s_DA", "e1", "e2", "P1", "Q1", "P2", "Q2", "g_C")
    A = [algebraics(X[i], e[i], mp, dv, baseline.N1, baseline.N2) for i in range(len(t))]
    arr = {k: np.array([getattr(a, k) for a in A]) for k in keys}
    W1, W2 = X[:, IDX["W1"]], X[:, IDX["W2"]]
    terms = {
        "pot1": mp.eta1 * arr["g_C"] * arr["P1"] * (mp.W_max - W1), "dep1": mp.eta1 * arr["g_C"] * arr["Q1"] * (W1 - mp.W_min),
        "pot2": mp.eta2 * arr["g_C"] * arr["P2"] * (mp.W_max - W2), "dep2": mp.eta2 * arr["g_C"] * arr["Q2"] * (W2 - mp.W_min)}
    integ = {k: float(np.trapezoid(v, t)) for k, v in terms.items()}
    on = e > 0.5
    return {"peak_s_DA": float(arr["s_DA"].max()), "peak_e1": float(arr["e1"].max()), "peak_e2": float(arr["e2"].max()),
            "mean_s_DA_during_pulses": float(arr["s_DA"][on].mean()) if on.any() else 0.0,
            "integrated_terms": integ,
            "potentiation_share_D1": integ["pot1"] / (integ["pot1"] + integ["dep1"]) if (integ["pot1"] + integ["dep1"]) > 0 else float("nan"),
            "D2_depression_is_dopamine_gated": True,
            "max_abs_dW1": float(np.max(np.abs(W1 - 1.0))), "max_abs_dW2": float(np.max(np.abs(W2 - 1.0)))}


def pathway_integrals(traj, protocol, baseline, mp, dv) -> dict:
    """Time integrals of selected terms of E3 (calcium), E8 (uptake), E11 (stress), from `rhs_terms`."""
    t, X, e = window_samples(traj, 0.0, traj.t_end, 0.05)
    tot = {}
    for i in range(len(t)):
        tm = rhs_terms(X[i], e[i], protocol.A, mp, dv, baseline.N1, baseline.N2)
        for eq in ("E3", "E8", "E11"):
            for k, v in tm[eq].items():
                tot.setdefault(f"{eq}.{k}", []).append(v)
    out = {k: float(np.trapezoid(np.array(v), t)) for k, v in tot.items()}
    G = X[:, IDX["G"]]
    out["hours_G_above_G_S"] = float(np.trapezoid((G > mp.G_S).astype(float), t))
    out["G_peak"] = float(G.max())
    out["Cy_peak"] = float(X[:, IDX["Cy"]].max())
    out["U_min"] = float(X[:, IDX["U"]].min())
    out["Ca_peak"] = float(X[:, IDX["Ca"]].max())
    return out


# ---------------------------------------------------------------------------------------
# (ii) Parameter-only ablations
# ---------------------------------------------------------------------------------------
ABLATIONS = {
    "frozen Reference": {},
    "A = 0 (no dopamine, cue only)": {"__A": 0.0},
    "c_cue = 0 (dopamine only, no cue)": {"c_cue": 0.0},
    "beta1 = beta2 = 0 (no dopamine gain on activity)": {"beta1": 0.0, "beta2": 0.0},
    "kappa1 = 0, lambda2 = 0 (no dopamine-gated plasticity)": {"kappa1": 0.0, "lambda2": 0.0},
    "w_D = 0 (no dopamine -> astrocytic calcium)": {"w_D": 0.0},
    "k_UD = 0 (no dopamine -> uptake suppression)": {"k_UD": 0.0},
    "beta=0, kappa1=lambda2=0 (no DA on activity or plasticity)": {"beta1": 0.0, "beta2": 0.0, "kappa1": 0.0, "lambda2": 0.0},
    "beta=0, kappa1=lambda2=0, w_D=0, k_UD=0 (all direct DA couplings)": {"beta1": 0.0, "beta2": 0.0, "kappa1": 0.0,
                                                                             "lambda2": 0.0, "w_D": 0.0, "k_UD": 0.0},
    "c_cue = 0 and A = 0 (no input)": {"c_cue": 0.0, "__A": 0.0},
}


def make_variant(changes: dict):
    """(model params copy, amplitude override or None) from an ablation spec. Equations untouched."""
    mp = make_model_params()
    amp = changes.get("__A")
    pc = {k: v for k, v in changes.items() if not k.startswith("__")}
    return dataclasses.replace(mp, **pc), amp


def check_calibration_invariant(mp_variant) -> bool:
    """True iff the variant leaves the Reference calibration (derived constants and baseline) unchanged."""
    ref = calibrate_reference(make_model_params())
    var = calibrate_reference(mp_variant)
    return var.derived == ref.derived and var.x0 == ref.x0


def run_variant_protocol(changes: dict, pdict: dict, solver_kw: Optional[dict] = None, with_alpha: bool = True,
                         n_scan: bool = True, an: Optional[AnalysisSettings] = None) -> dict:
    """One ablation under one protocol: end class, first crossing pulse, boundary ratios, outcomes, n*."""
    from .equilibria import classify_end, find_equilibria, make_f, ray_threshold
    from .simulate import simulate

    an = an or AnalysisSettings()
    solver = SolverSettings(**(solver_kw or {"rtol": 1e-6, "atol": 1e-8}))
    mp, amp = make_variant(changes)
    cal = calibrate_reference(mp)
    b0 = cal.baseline()
    inv = check_calibration_invariant(mp)
    p0 = dict(pdict)
    if amp is not None:
        p0["A"] = amp
    proto = make_protocol(p0)
    tr = simulate(mp, cal.derived, b0, proto, solver)
    flat = flatten(compute_outcomes(tr, b0, b0, an), an)
    end = classify_end(mp, cal.derived, b0, tr.X[-1])
    post = [tr.state_at(tk + proto.tau_p)[0] for tk in proto.onsets()]
    fates = [classify_end(mp, cal.derived, b0, x)["label"] for x in post]
    k_star = next((i + 1 for i, f_ in enumerate(fates) if f_ == "persistent"), None)
    res = {"end": end["label"], "end_S": end["S_end"], "k_star": k_star, "calibration_invariant": inv,
           "flat": {k: flat[k] for k in ("peak_N1_max", "peak_N2_max", "G_peak", "S_peak", "S_AUC", "W1_D_max", "W2_D_max",
                                         "rec_overall", "res_abs_U")},
           "pathways": pathway_integrals(tr, proto, b0, mp, cal.derived)}
    res["alpha"] = None
    if with_alpha:
        try:
            seeds = [np.array(cal.x0), tr.X[-1]]
            for n in (1, 2, 3, 5):
                trn = simulate(mp, cal.derived, b0, make_protocol({**p0, "n": n, "T_rec": 400.0}), solver)
                seeds.append(trn.X[-1])
            eq = find_equilibria(mp, cal.derived, cal.N1, cal.N2, n_starts=40, seed=0, extra_starts=seeds)["equilibria"]
            st = sorted([e for e in eq if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
            if len(st) == 2:
                f = make_f(mp, cal.derived, cal.N1, cal.N2)
                atts = {"low": st[0].x, "high": st[1].x}
                al = []
                for x in post:
                    r = ray_threshold(x, np.array(cal.x0), f, atts, "high", mp)
                    al.append(None if r["alpha_star"] is None else float(r["alpha_star"]))
                res["alpha"] = al
                res["n_stable"] = 2
            else:
                res["n_stable"] = len(st)
        except Exception as e:  # report, never hide
            res["alpha_error"] = f"{type(e).__name__}: {e}"
    res["n_star"] = None
    if n_scan:
        for n in (1, 2, 3, 4, 5, 6, 8, 10, 14):
            trn = simulate(mp, cal.derived, b0, make_protocol({**p0, "n": n}), solver)
            if classify_end(mp, cal.derived, b0, trn.X[-1])["label"] == "persistent":
                res["n_star"] = n
                break
    return res


def worker_variant(args: dict) -> dict:
    """Parallel entry point (plain dict in/out)."""
    out = {"name": args["name"], "protocol": args["pname"]}
    out.update(run_variant_protocol(args["changes"], args["pdict"], args.get("solver_kw"), args.get("with_alpha", True),
                                    args.get("n_scan", True)))
    return out


def mechanism_check(pdict: dict, amplitudes=(2.0, 0.0), solver_kw: Optional[dict] = None) -> dict:
    """Per-pulse verification of how dopamine changes the pulse-to-pulse build-up (read-only).

    For each amplitude and each pulse k it reports: peak G in the pulse, U / S at the pulse onset, mean A1
    occupancy, release drive r and mean Nbar during the pulse, and the integrals of the E11 stress terms over the
    pulse window plus the following inter-pulse interval (glutamate-, activity- and cytokine-driven).
    """
    from .simulate import simulate

    mp = make_model_params()
    cal = calibrate_reference(mp)
    b0 = cal.baseline()
    solver = SolverSettings(**(solver_kw or {"rtol": 1e-8, "atol": 1e-10}))
    out = {}
    for A in amplitudes:
        p = make_protocol({**pdict, "A": A})
        tr = simulate(mp, cal.derived, b0, p, solver)
        rows = []
        for k, tk in enumerate(p.onsets()):
            t, X, e = window_samples(tr, tk, tk + p.tau_p, p.tau_p / 200)
            al = [algebraics(X[i], e[i], mp, cal.derived, b0.N1, b0.N2) for i in range(len(t))]
            x0 = tr.state_at(tk)[0]
            # stress-term integrals over the pulse plus the whole inter-pulse interval
            t2, X2, e2 = window_samples(tr, tk, tk + p.T_int, 0.01)
            acc = {"glutamate": [], "activity": [], "cytokine": []}
            for i in range(len(t2)):
                tm = rhs_terms(X2[i], e2[i], A, mp, cal.derived, b0.N1, b0.N2)["E11"]
                for kk in acc:
                    acc[kk].append(tm[kk])
            rows.append({"pulse": k + 1, "G_peak": float(X[:, IDX["G"]].max()), "U_onset": float(x0[IDX["U"]]),
                         "S_onset": float(x0[IDX["S"]]), "a1_mean": float(np.mean([a.a1 for a in al])),
                         "r_mean": float(np.mean([a.r for a in al])), "Nbar_mean": float(np.mean([a.Nbar for a in al])),
                         **{f"int_stress_{kk}": float(np.trapezoid(np.array(v), t2)) for kk, v in acc.items()}})
        out[A] = rows
    return out

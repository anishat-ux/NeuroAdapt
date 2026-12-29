"""Final validation (read-only analysis). Sections:
  threshold : independent re-derivation of the V_G and K_G boundaries (A-secondary).
  vgkg      : out-of-sample test of V* = a + b*K_G, and fine-scan check for missed boundaries.
  rank      : the rank calculation behind "14 independent combinations": dimensions, step-size, noise, structural vs practical.
Independence from 03_threshold.py: (1) the class indicator is the peak stress excess (S_peak > 1.0 -> not recovered;
Reference-side values are ~0.2, other-side values ~40), not the engine's fate classifier; (2) a different root finder
(scipy brentq on a +-1 indicator) with different starting brackets and a different solver (LSODA, rtol 1e-9, atol 1e-11);
(3) the fate classifier is then applied only as a cross-check at the points just either side of the root.
Usage: python 06_final_validation.py threshold|vgkg|rank"""
from __future__ import annotations
import sys
import numpy as np
from scipy.optimize import brentq
import tia_common as T

SOLVER_IND = T.make_solver(method="LSODA", rtol=1e-9, atol=1e-11)
CUT = 1.0   # S_peak excess above this = not recovered (Reference-side ~0.2, other side ~40; no run lies between them near the boundary)


def indicator(param, value, fixed=None, solver=None, protocol=T.PRIMARY):
    """+1 recovered-like (low peak stress), -1 otherwise (high peak stress or invalid)."""
    ov = dict(fixed or {})
    ov[param] = float(value)
    c = T.case(ov, solver=solver or SOLVER_IND, light=True, want_series=False, protocol=protocol)
    if not c["ok"]:
        return -1, None, c
    return (1 if c["S_peak_fast"] < CUT else -1), c["S_peak_fast"], c


def find(param, lo, hi, fixed=None, solver=None):
    f = lambda x: indicator(param, x, fixed, solver)[0]
    if f(lo) == f(hi):
        return None
    return brentq(f, lo, hi, xtol=1e-12, rtol=1e-15, maxiter=200)


def _find_job(a):
    param, lo, hi, fixed, method, rtol, atol = a
    return (param, method, rtol, find(param, lo, hi, fixed, T.make_solver(method, rtol, atol)))


def _app_job(a):
    param, x = a
    s, sp, c = indicator(param, x)
    fate = c.get("fate") if c.get("ok") else "invalid"
    return dict(param=param, value=x, indicator=s, S_peak=sp, fate=fate, fate_time_h=c.get("fate_time_h"))


def threshold():
    rows = []
    REPORTED = {"V_G": 55.26491095684469, "K_G": 0.7467156802536917}
    BR = {"V_G": (45.0, 70.0), "K_G": (0.3, 1.2)}      # original used 55-56 / 0.725-0.75 after a scan; these are wider and different
    # 1. root by brentq with LSODA 1e-9/1e-11
    for p in ("V_G", "K_G"):
        x = find(p, *BR[p])
        rows.append(dict(kind="root_independent", param=p, bracket=f"{BR[p][0]}-{BR[p][1]}", x_star=x, reported=REPORTED[p],
                         abs_diff=abs(x - REPORTED[p]), rel_diff=abs(x - REPORTED[p]) / REPORTED[p]))
    xs = {r["param"]: r["x_star"] for r in rows}
    # 2. fate classifier and peak stress at points either side of the root (cross-check)
    pts = []
    for p in ("V_G", "K_G"):
        for d in (1e-3, 1e-6, 1e-9, 1e-11):
            sgn = 1 if p == "V_G" else -1    # V_G: recovered above root; K_G: recovered below root
            pts.append((p, xs[p] * (1 + sgn * d), "recovered side", d))
            pts.append((p, xs[p] * (1 - sgn * d), "other side", d))
    res = T.pmap(_app_job, [(p, x) for p, x, _, _ in pts])
    for (p, x, side, d), r in zip(pts, res):
        rows.append(dict(kind="approach", param=p, side=side, delta_rel=d, value=x, S_peak=r["S_peak"], indicator=r["indicator"], fate=r["fate"], fate_time_h=r["fate_time_h"]))
    # 3. do the jump sizes and sides match the reported ones?
    # 4. robustness of the root to solver/tolerance (root by brentq with the S_peak indicator)
    variants = [("Radau", 1e-6, 1e-8), ("Radau", 1e-8, 1e-10), ("Radau", 1e-10, 1e-12), ("BDF", 1e-8, 1e-10), ("LSODA", 1e-8, 1e-10),
                ("LSODA", 1e-10, 1e-12), ("DOP853", 1e-8, 1e-10), ("DOP853", 1e-10, 1e-12)]
    jobs = [(p, *BR[p], None, m, rt, at) for p in ("V_G", "K_G") for m, rt, at in variants]
    for p, m, rt, x in T.pmap(_find_job, jobs):
        rows.append(dict(kind="root_solver_variant", param=p, method=m, rtol=rt, x_star=x, rel_diff_vs_reported=abs(x - REPORTED[p]) / REPORTED[p]))
    T.write_csv(T.HERE / "final_validation_threshold.csv", rows)
    for r in rows:
        print({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items() if v is not None})


def _vstar_job(K):
    return (K, find("V_G", 40.0, 100.0, {"K_G": K}))


def _scan_job(a):
    kind, K, v = a
    if kind == "V":
        s, sp, c = indicator("V_G", v, {"K_G": K})
    else:
        s, sp, c = indicator("K_G", v, {"V_G": K})
    return (kind, K, v, s, sp, c.get("status"))


def vgkg():
    ORIG = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.74, 0.76, 0.8, 1.0, 1.2, 1.5, 2.0]
    rng = np.random.default_rng(20240607)
    new = sorted(set(np.round(np.concatenate([[0.25, 0.35, 0.45, 0.55, 0.65, 0.9, 1.1, 1.35, 1.7, 1.85, 1.95, 0.21, 0.23], rng.uniform(0.2, 2.0, 14)]), 4)) - set(ORIG))
    res = dict(T.pmap(_vstar_job, new + ORIG))
    a0, b0 = 45.369265947969936, 19.692913263663122   # reported fit (from the original 13 points)
    rows = []
    Kn = np.array(new)
    Vn = np.array([res[k] for k in new])
    Ko = np.array(ORIG)
    Vo = np.array([res[k] for k in ORIG])
    pred = a0 + b0 * Kn
    for k, v, p in zip(Kn, Vn, pred):
        rows.append(dict(kind="out_of_sample_point", K_G=float(k), V_star=float(v), predicted_by_reported_fit=float(p), residual=float(v - p)))
    for k, v in zip(Ko, Vo):
        rows.append(dict(kind="original_point_rederived", K_G=float(k), V_star=float(v), predicted_by_reported_fit=float(a0 + b0 * k), residual=float(v - (a0 + b0 * k))))
    allK, allV = np.r_[Ko, Kn], np.r_[Vo, Vn]
    def fit(deg, K, V):
        c = np.polyfit(K, V, deg)
        r = V - np.polyval(c, K)
        return c, float(np.sqrt(np.mean(r ** 2))), float(np.max(np.abs(r))), float(1 - np.sum(r ** 2) / np.sum((V - V.mean()) ** 2))
    for name, (deg, K, V) in {"linear fit on all points": (1, allK, allV), "linear fit on new points only": (1, Kn, Vn),
                              "quadratic fit on all points": (2, allK, allV), "cubic fit on all points": (3, allK, allV)}.items():
        c, rms, mx, r2 = fit(deg, K, V)
        rows.append(dict(kind="fit", model=name, coefficients="; ".join(f"{x:.6g}" for x in c[::-1]), rms_residual=rms, max_abs_residual=mx, R2=r2, n=len(K)))
    # local slope: dV*/dK_G over the range, to show curvature
    order = np.argsort(allK)
    ks, vs = allK[order], allV[order]
    for i in range(len(ks) - 1):
        rows.append(dict(kind="segment_slope", K_G=float((ks[i] + ks[i + 1]) / 2), slope=float((vs[i + 1] - vs[i]) / (ks[i + 1] - ks[i]))))
    # fine scans for missed boundaries (a coarse step can skip a narrow window)
    jobs = [("V", K, float(v)) for K in (0.2, 0.5, 1.0, 1.5, 2.0) for v in np.arange(38.0, 100.01, 1.0)] + \
           [("K", V, float(k)) for V in (50.0, 60.0, 80.0) for k in np.arange(0.2, 2.0001, 0.01)]
    sc = T.pmap(_scan_job, jobs, chunksize=4)
    from collections import defaultdict
    g = defaultdict(list)
    for kind, K, v, s, sp, st in sc:
        g[(kind, K)].append((v, s))
    for (kind, K), lst in g.items():
        lst.sort()
        flips = [(lst[i][0], lst[i + 1][0]) for i in range(len(lst) - 1) if lst[i][1] != lst[i + 1][1]]
        rows.append(dict(kind="fine_scan", scanned="V_G (step 1.0) at fixed K_G" if kind == "V" else "K_G (step 0.01) at fixed V_G", fixed_value=K,
                         n_points=len(lst), n_sign_changes=len(flips), flips="; ".join(f"{a:g}-{b:g}" for a, b in flips)))
    T.write_csv(T.HERE / "final_validation_vgkg.csv", rows)
    for r in rows:
        if r["kind"] in ("fit", "fine_scan"):
            print({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items() if v is not None})
    print("out-of-sample residuals: n=%d, max|res|=%.4f, rms=%.4f" % (len(Kn), np.max(np.abs(Vn - pred)), np.sqrt(np.mean((Vn - pred) ** 2))))
    print("K_G range new:", Kn.min(), Kn.max(), "V* range:", allV.min(), allV.max())


def _jac_job(a):
    p, sgn, h = a
    c = T.case({p: T.REF[p] * (1 + sgn * h)}, solver=T.make_solver(rtol=1e-10, atol=1e-12), light=True, want_series=False, want_states=True)
    return (p, sgn, h, c["X"])


def rank():
    P = list(T.PARAMS)
    X0 = T.case({}, solver=T.make_solver(rtol=1e-10, atol=1e-12), light=True, want_series=False, want_states=True)["X"]
    sc = np.maximum(np.max(np.abs(X0 - X0[0]), axis=0), 1e-6)
    nt, ns = X0.shape
    rows = [dict(kind="dimensions", n_time=nt, n_states=ns, n_observations=nt * ns, n_parameters=len(P), jacobian_shape=f"{nt * ns} x {len(P)}",
                 grid_h=0.25, t_end=432.25)]
    hs = (0.005, 0.01, 0.02, 0.04, 0.08)
    out = dict(((p, s, h), X) for p, s, h, X in T.pmap(_jac_job, [(p, s, h) for p in P for s in (-1, 1) for h in hs]))
    sv = {}
    for h in hs:
        J = np.stack([((out[(p, 1, h)] - out[(p, -1, h)]) / (2 * h) / sc).ravel() for p in P], axis=1)
        Jn = J / np.linalg.norm(J, axis=0)
        s = np.linalg.svd(Jn, compute_uv=False)
        sv[h] = (s, np.linalg.svd(J, compute_uv=False))
        rows.append(dict(kind="sv_by_step", step_rel=h, **{f"sv{i + 1}_over_sv1": float(s[i] / s[0]) for i in range(10, 16)},
                         rank_1e2=int(np.sum(s / s[0] > 1e-2)), rank_1e3=int(np.sum(s / s[0] > 1e-3)), rank_1e4=int(np.sum(s / s[0] > 1e-4)), rank_1e6=int(np.sum(s / s[0] > 1e-6))))
    # practical identifiability with the raw (not column-normalized) sensitivity in d/d ln p, per-state normalized by Reference excursion.
    # Observation noise: independent Gaussian, sigma = f * (Reference excursion of that state), at every sample.
    h = 0.02
    J = np.stack([((out[(p, 1, h)] - out[(p, -1, h)]) / (2 * h) / sc).ravel() for p in P], axis=1)
    U, S, Vt = np.linalg.svd(J, full_matrices=False)
    for f in (0.1, 0.01, 0.001):
        se = f / S                                   # std. error (in ln p units) along each singular direction
        rows.append(dict(kind="practical_directions", noise_fraction=f, n_directions_se_below_0p1_ln=int(np.sum(se < 0.1)), n_directions_se_below_1_ln=int(np.sum(se < 1.0)),
                         n_directions_se_below_10_ln=int(np.sum(se < 10.0))))
        # per-parameter marginal SE with the FULL parameter set estimated jointly (pseudo-inverse form, directions with S<1e-8*S0 dropped as structural)
        keep = S > 1e-8 * S[0]
        cov = (Vt[keep].T / (S[keep] / f) ** 2) @ Vt[keep]
        for i, p in enumerate(P):
            rows.append(dict(kind="practical_marginal_se", noise_fraction=f, parameter=p, se_ln_joint=float(np.sqrt(cov[i, i])),
                             se_ln_alone=float(f / np.linalg.norm(J[:, i])), n_structural_dropped=int(np.sum(~keep))))
    # per-parameter low-sensitivity table
    for i, p in enumerate(P):
        rows.append(dict(kind="column_norm", parameter=p, norm_dlnp=float(np.linalg.norm(J[:, i])), max_abs_state_logsens=float(np.max(np.abs(J[:, i])))))
    T.write_csv(T.HERE / "final_validation_rank.csv", rows)
    for r in rows:
        print({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items() if v is not None})


if __name__ == "__main__":
    {"threshold": threshold, "vgkg": vgkg, "rank": rank}[sys.argv[1]]()

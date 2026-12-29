"""Part 5: numerical identifiability of the 16 adjustable parameters in the current mathematical model (A-secondary protocol).
Local analysis at the frozen Reference. Tight solver tolerances (Radau rtol 1e-10, atol 1e-12) so that finite differences are
not dominated by solver noise. "Identifiable" here means: the parameter's effect on the observable trajectories is not
reproducible by changing the other parameters. It says nothing about identifiability from real brain data.
Output: identifiability_results.csv (column `kind` distinguishes the tables)."""
from __future__ import annotations
import itertools
import json
import numpy as np
from scipy.optimize import minimize_scalar
import tia_common as T

H = 0.02          # relative step (central difference in ln p)
SOLVER = T.make_solver(rtol=1e-10, atol=1e-12)
NOISE_LEVELS = (1e-1, 1e-2, 1e-3, 1e-4)   # singular-value ratio cutoffs (arbitrary resolution thresholds)


def _traj(ov):
    c = T.case(ov, solver=SOLVER, light=True, want_series=False, want_states=True)
    return c


def _job(args):
    p, sgn = args
    v = T.REF[p] * (1 + sgn * H)
    c = _traj({p: v})
    return (p, sgn, c.get("X") if c["ok"] else None, c.get("status"))


def _comp_job(args):
    a, ma, b = args
    ref = _traj({})["X"]
    sc = _scale(ref)
    target = _traj({a: T.REF[a] * ma})["X"]
    lo, hi = T.BOUNDS[b]
    lo_m, hi_m = max(0.5, lo / T.REF[b]), min(2.0, hi / T.REF[b])
    ma_b = T.REF[a] * ma
    if not (T.BOUNDS[a][0] <= ma_b <= T.BOUNDS[a][1]):
        return None

    def f(m):
        c = _traj({b: T.REF[b] * m})
        return dist(c["X"], target, sc) if c["ok"] else 1e3
    d_none = dist(ref, target, sc)
    r = minimize_scalar(f, bounds=(lo_m, hi_m), method="bounded", options={"xatol": 1e-4})
    return dict(a=a, b=b, mult_a=ma, d_ref_vs_target=d_none, best_mult_b=float(r.x), d_after=float(r.fun),
                reduction=1 - float(r.fun) / d_none if d_none > 0 else None, at_edge=bool(min(abs(r.x - lo_m), abs(r.x - hi_m)) < 1e-3))


def _scale(ref):
    ex = np.max(np.abs(ref - ref[0]), axis=0)
    return np.maximum(ex, 1e-6)


def dist(X, Y, sc):
    return float(np.sqrt(np.mean(((X - Y) / sc) ** 2)))


def _scalar_job(p):
    out = {}
    for sgn in (-1, 1):
        c = T.case({p: T.REF[p] * (1 + sgn * H)}, solver=SOLVER, want_series=True)
        out[sgn] = T.metrics(c) if c["ok"] else None
    return p, out


def eff_rank(s, cut):
    return int(np.sum(s / s[0] > cut))


def main():
    P = list(T.PARAMS)
    ref = _traj({})
    X0 = ref["X"]
    sc = _scale(X0)
    names = list(T.STATES_12)
    jobs = [(p, s) for p in P for s in (-1, 1)]
    res = T.pmap(_job, jobs)
    X = {(p, s): x for p, s, x, st in res}
    bad = [(p, s) for (p, s), x in X.items() if x is None]
    assert not bad, bad
    nt = X0.shape[0]
    # Jacobian wrt ln p, normalized per state variable by its Reference excursion -> columns of length nt*12
    J = np.stack([((X[(p, 1)] - X[(p, -1)]) / (2 * H) / sc).ravel() for p in P], axis=1)
    rows = []
    colnorm = np.linalg.norm(J, axis=0)
    Jn = J / np.maximum(colnorm, 1e-300)
    U, S, Vt = np.linalg.svd(Jn, full_matrices=False)
    rank_info = {f"{c:g}": eff_rank(S, c) for c in NOISE_LEVELS}
    for i, sv in enumerate(S):
        rows.append(dict(kind="singular_value_unit_columns", index=i + 1, value=float(sv), ratio_to_largest=float(sv / S[0])))
    for c, r in rank_info.items():
        rows.append(dict(kind="effective_rank_unit_columns", cutoff=c, value=r, of=len(P)))
    # unique information: share of each (unit) column not explained by the other columns
    for j, p in enumerate(P):
        others = np.delete(Jn, j, axis=1)
        q, _ = np.linalg.qr(others)
        resid = Jn[:, j] - q @ (q.T @ Jn[:, j])
        cos = Jn.T @ Jn[:, j]
        cos[j] = 0
        k = int(np.argmax(np.abs(cos)))
        rows.append(dict(kind="parameter_summary", parameter=p, sensitivity_norm=float(colnorm[j]), unique_information=float(np.linalg.norm(resid)),
                         most_collinear_partner=P[k], cosine_with_partner=float(cos[k]),
                         smallest_sv_loading=float(abs(Vt[-1, j]))))
    for a, b in itertools.combinations(range(len(P)), 2):
        cs = float(Jn[:, a] @ Jn[:, b])
        rows.append(dict(kind="pair_cosine", parameter=P[a], partner=P[b], cosine=cs))
    # null-space (weakest) directions
    for d in range(1, 4):
        v = Vt[-d]
        order = np.argsort(-np.abs(v))[:4]
        rows.append(dict(kind="weak_direction", index=d, value=float(S[-d]), ratio_to_largest=float(S[-d] / S[0]),
                         loadings="; ".join(f"{P[i]}:{v[i]:+.3f}" for i in order)))
    # which variables inform each parameter
    Jr = J.reshape(nt, len(names), len(P))
    for j, p in enumerate(P):
        per = np.sqrt(np.sum(Jr[:, :, j] ** 2, axis=0))
        tot = per.sum()
        order = np.argsort(-per)
        rows.append(dict(kind="informing_variables", parameter=p, top_variables="; ".join(f"{names[i]}:{per[i] / tot:.2f}" for i in order[:4]) if tot > 0 else "none",
                         n_variables_above_5pct=int(np.sum(per / tot > 0.05)) if tot > 0 else 0))
    # rank by variable subset, and greedy choice of variables
    Jv = {i: Jr[:, i, :] for i in range(len(names))}

    def sub_rank(idx, cut=1e-2):
        M = np.concatenate([Jv[i] for i in idx], axis=0)
        M = M / np.maximum(np.linalg.norm(M, axis=0), 1e-300)
        s = np.linalg.svd(M, compute_uv=False)
        return eff_rank(s, cut), float(s[-1] / s[0]) if s[0] > 0 else 0.0
    for i, nm in enumerate(names):
        r, sm = sub_rank([i])
        rows.append(dict(kind="single_variable_rank", variable=nm, rank_cut_1e2=r, smallest_over_largest_sv=sm))
    chosen, left = [], list(range(len(names)))
    while left and len(chosen) < len(names):
        best = max(left, key=lambda i: (sub_rank(chosen + [i], 1e-2)[0], sub_rank(chosen + [i], 1e-2)[1]))
        chosen.append(best)
        left.remove(best)
        r, sm = sub_rank(chosen)
        rows.append(dict(kind="greedy_variable_set", step=len(chosen), added=names[best], rank_cut_1e2=r, smallest_over_largest_sv=sm))
    # scalar outputs only (what the app reports as outcomes)
    sres = dict(T.pmap(_scalar_job, P))
    keys = [k for k in T.KEYS if all(sres[p][s] is not None and sres[p][s].get(k) is not None for p in P for s in (-1, 1))]
    A = np.zeros((len(keys), len(P)))
    base = T.metrics(T.case({}, solver=SOLVER, want_series=True))
    for j, p in enumerate(P):
        for i, k in enumerate(keys):
            d = (sres[p][1][k] - sres[p][-1][k]) / (2 * H)
            A[i, j] = d / max(abs(base[k]), T.FLOORS[k])
    sA = np.linalg.svd(A / np.maximum(np.linalg.norm(A, axis=0), 1e-300), compute_uv=False)
    for c in NOISE_LEVELS:
        rows.append(dict(kind="scalar_outputs_rank", cutoff=f"{c:g}", value=eff_rank(sA, c), of=len(P), n_outputs=len(keys)))
    for j, p in enumerate(P):
        nz = [keys[i] for i in range(len(keys)) if abs(A[i, j]) > 0.01]
        rows.append(dict(kind="scalar_outputs_affected", parameter=p, n_outputs=len(nz), outputs="; ".join(nz)))
    # exact degeneracy test: eta2 x lambda2 (E10 with psi2 = 0), plus other products
    e2, l2 = T.REF["eta2"], T.REF["lambda2"]
    t0 = _traj({"eta2": e2 * 1.25, "lambda2": l2 / 1.25})["X"]
    t1 = _traj({"eta2": e2 * 1.25})["X"]
    rows.append(dict(kind="degeneracy_test", parameter="eta2*lambda2", mult_a=1.25, mult_b=1 / 1.25,
                     distance_both_changed=dist(X0, t0, sc), distance_a_only=dist(X0, t1, sc),
                     note="eta2 up 25% with lambda2 down 20%; distance of full 12-state trajectory from Reference"))
    # nonlinear compensation search for the most collinear pairs (A at 1.2x or 0.8x)
    pairs = sorted(((abs(float(Jn[:, a] @ Jn[:, b])), P[a], P[b]) for a, b in itertools.combinations(range(len(P)), 2)), reverse=True)[:8]
    jobs = [(a, m, b) for _, a, b in pairs for m in (0.8, 1.2)] + [(b, m, a) for _, a, b in pairs[:4] for m in (1.2,)]
    for r in T.pmap(_comp_job, jobs):
        if r:
            rows.append(dict(kind="compensation_search", parameter=r["a"], partner=r["b"], mult_a=r["mult_a"], best_mult_b=r["best_mult_b"],
                             distance_before=r["d_ref_vs_target"], distance_after=r["d_after"], reduction=r["reduction"], at_edge_of_search=r["at_edge"]))
    # step-size check: same sensitivity at H/2 for the two weakest parameters is not repeated; record settings instead
    rows.append(dict(kind="settings", parameter="all", note=json.dumps(dict(step_rel=H, solver="Radau 1e-10/1e-12", grid_h=0.25, n_time=int(nt),
                                                                            n_states=len(names), cutoffs=list(NOISE_LEVELS)))))
    T.write_csv(T.HERE / "identifiability_results.csv", rows)
    print("effective rank (unit columns):", rank_info, "| scalar-output rank:", {f"{c:g}": eff_rank(sA, c) for c in NOISE_LEVELS}, "of", len(keys), "outputs")


if __name__ == "__main__":
    main()

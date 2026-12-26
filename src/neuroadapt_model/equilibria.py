"""No-input equilibria, saddles, basins, and branch continuation.

Purpose (Task 8): characterise the TWO stable no-input equilibria found at the frozen
Reference defaults WITHOUT removing or tuning anything. Claims of bistability require
(i) both stable states, (ii) the intervening saddle(s), and (iii) basins whose boundary
separates them; this module provides each piece.

Key conventions
  * The no-input system is the 12-state RHS with eps = 0. The plasticity eligibility
    reference N_base is a property of the CONDITION (its own low-branch baseline firing
    rates), so it is passed in explicitly and held fixed while equilibria are searched.
  * Equilibria are accepted only with a small Newton state error and an absolute residual;
    solver settings are recorded.
  * Basin fractions are relative to the stated sampling box, NOT a physical prior.

Nothing here claims biological validity; the model is exploratory.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from scipy.stats import qmc

from .baseline import residual_report
from .equations import rhs
from .stability import eigen_summary, numerical_jacobian
from .state import IDX, N_STATES, STATE_NAMES

ROOT_METHODS = ("hybr", "lm")


# ---------------------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------------------
def make_f(mp, dv, N1b: float, N2b: float) -> Callable:
    """No-input vector field f(x) (eps = 0, A irrelevant)."""
    def f(x):
        return np.array(rhs(list(x), 0.0, 0.0, mp, dv, N1b, N2b))
    return f


def sampling_box(mp, S_max: float = 80.0, G_max: float = 6.0, N_max: float = 6.0) -> Tuple[np.ndarray, np.ndarray]:
    """Box used for multi-start/basin sampling (stated, not a physical prior)."""
    R_lo = mp.k_Rg / (mp.k_Rg + mp.k_Ru)
    lo = np.array([1.0, 0.2, 0.0, 0.2, 0.2, 0.0, 0.0, 0.0, mp.W_min, mp.W_min, 0.0, R_lo])
    hi = np.array([1.0, G_max, mp.phi_Ca, N_max, N_max, 1.0, mp.q_M / mp.k_C, mp.U_max, mp.W_max, mp.W_max, S_max, 1.0])
    return lo, hi


def feasible_bounds(mp) -> Tuple[np.ndarray, np.ndarray]:
    """Invariant-region bounds per state (inf where unbounded)."""
    R_lo = mp.k_Rg / (mp.k_Rg + mp.k_Ru)
    lo = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, mp.W_min, mp.W_min, 0.0, R_lo])
    hi = np.array([1.0, np.inf, mp.phi_Ca, np.inf, np.inf, 1.0, mp.q_M / mp.k_C, mp.U_max, mp.W_max, mp.W_max,
                   np.inf, 1.0])
    return lo, hi


def feasible(x, mp, tol: float = 1e-9) -> bool:
    """x lies inside the invariant region (lower bounds, Mr<=1, U<=U_max, W bounds, R>=R_lo...)."""
    lo, hi = feasible_bounds(mp)
    return bool(np.all(x >= lo - tol) and np.all(x <= hi + tol))


def classify_eigs(ev: np.ndarray, zero_tol: float = 1e-9) -> dict:
    """Stability class from eigenvalues (Re parts).

    n_unstable counts Re > zero_tol; n_marginal counts |Re| <= zero_tol.
    """
    re = ev.real
    n_unst = int(np.sum(re > zero_tol))
    n_marg = int(np.sum(np.abs(re) <= zero_tol))
    has_complex = bool(np.any(np.abs(ev.imag) > 1e-9))
    if n_unst == 0 and n_marg == 0:
        kind = "stable focus" if has_complex else "stable node"
    elif n_unst == 0:
        kind = "marginal"
    elif n_unst == len(ev):
        kind = "unstable (source)"
    else:
        kind = f"saddle (index {n_unst})"
    return {"kind": kind, "n_unstable": n_unst, "n_marginal": n_marg, "complex": has_complex,
            "max_real": float(re.max()), "min_real": float(re.min())}


@dataclass
class Equilibrium:
    x: np.ndarray
    newton_state_error: float
    abs_residual: float
    scaled_residual: float
    eigenvalues: np.ndarray
    kind: str
    n_unstable: int
    max_real: float
    n_hits: int = 1
    methods: List[str] = field(default_factory=list)
    label: str = ""

    def as_dict(self) -> dict:
        d = {n: float(v) for n, v in zip(STATE_NAMES, self.x)}
        d.update(kind=self.kind, n_unstable=self.n_unstable, max_real=self.max_real,
                 newton_state_error=self.newton_state_error, abs_residual=self.abs_residual,
                 scaled_residual=self.scaled_residual, n_hits=self.n_hits, label=self.label)
        return d


def polish_and_describe(x, f, mp, dv, N1b, N2b) -> Optional[Equilibrium]:
    """Polish x with a final root solve and characterise it. Returns None if unacceptable."""
    sol = root(f, x, method="hybr", tol=1e-15)
    xp = sol.x
    fx = f(xp)
    J = numerical_jacobian(f, xp)
    try:
        dx = np.linalg.solve(J, fx)
        err = float(np.max(np.abs(dx) / np.maximum(np.abs(xp), 1e-3)))
    except np.linalg.LinAlgError:
        err = float("inf")
    rep = residual_report(list(xp), mp, dv, N1b, N2b)
    es = eigen_summary(J)
    cls = classify_eigs(es["eigenvalues"])
    return Equilibrium(x=xp, newton_state_error=err, abs_residual=float(np.max(np.abs(fx))),
                       scaled_residual=rep["max_scaled"], eigenvalues=es["eigenvalues"], kind=cls["kind"],
                       n_unstable=cls["n_unstable"], max_real=cls["max_real"])


def find_equilibria(mp, dv, N1b: float, N2b: float, n_starts: int = 1500, seed: int = 0,
                    extra_starts: Sequence[np.ndarray] = (), accept_err: float = 1e-9,
                    accept_abs: float = 1e-8, box: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> dict:
    """Multi-start search for ALL no-input equilibria inside the feasible region.

    Starts: Latin-hypercube samples of the sampling box, plus `extra_starts`. For each
    start, `hybr` and `lm` are tried. Accepted roots are polished, checked for feasibility,
    and clustered. Returns equilibria sorted by stress S, plus the search settings.
    """
    f = make_f(mp, dv, N1b, N2b)
    lo, hi = box if box is not None else sampling_box(mp)
    sampler = qmc.LatinHypercube(d=N_STATES, seed=seed)
    starts = list(lo + sampler.random(n_starts) * (hi - lo)) + [np.asarray(s, float) for s in extra_starts]
    found: List[Equilibrium] = []
    n_conv = 0
    for x0 in starts:
        for method in ROOT_METHODS:
            try:
                sol = root(f, x0, method=method, tol=1e-13)
            except Exception:
                continue
            xs = sol.x
            if not np.all(np.isfinite(xs)) or not feasible(xs, mp):
                continue
            if float(np.max(np.abs(f(xs)))) > 1e-6:
                continue
            eq = polish_and_describe(xs, f, mp, dv, N1b, N2b)
            if eq is None or not feasible(eq.x, mp) or eq.newton_state_error > accept_err or eq.abs_residual > accept_abs:
                continue
            n_conv += 1
            for other in found:
                if np.max(np.abs(other.x - eq.x) / np.maximum(1.0, np.abs(eq.x))) < 1e-6:
                    other.n_hits += 1
                    if method not in other.methods:
                        other.methods.append(method)
                    break
            else:
                eq.methods = [method]
                found.append(eq)
            break  # accepted by this method; do not also run the next one
    found.sort(key=lambda e: e.x[IDX["S"]])
    return {"equilibria": found, "n_starts": len(starts), "n_converged": n_conv, "seed": seed,
            "methods": ROOT_METHODS, "accept_state_error": accept_err, "accept_abs_residual": accept_abs}


# ---------------------------------------------------------------------------------------
# Fate of a no-input trajectory
# ---------------------------------------------------------------------------------------
def scaled_distance(x, xe) -> float:
    """max_i |x_i - xe_i| / max(|xe_i|, 1e-3)."""
    return float(np.max(np.abs(np.asarray(x) - np.asarray(xe)) / np.maximum(np.abs(xe), 1e-3)))


def fate(x0, f: Callable, attractors: Dict[str, np.ndarray], T: float = 3000.0, tol: float = 1e-3,
         method: str = "Radau", rtol: float = 1e-8, atol: float = 1e-10) -> Tuple[str, float]:
    """Integrate the no-input system from x0 until it settles onto a named attractor.

    Terminal events stop the integration when the scaled distance to an attractor falls
    below `tol`. Returns (label, time). Label 'unsettled' if none is reached by T.
    """
    names = list(attractors)
    for nm in names:  # already inside a tolerance band: the event would never CROSS into it
        if scaled_distance(x0, attractors[nm]) <= tol:
            return nm, 0.0
    events = []
    for nm in names:
        xe = attractors[nm]

        def ev(t, y, xe=xe):
            return tol - scaled_distance(y, xe)

        ev.terminal = True
        ev.direction = 1
        events.append(ev)
    res = solve_ivp(lambda t, y: f(y), (0.0, T), np.asarray(x0, float), method=method, rtol=rtol,
                    atol=atol, events=events)
    for nm, te in zip(names, res.t_events):
        if len(te):
            return nm, float(te[0])
    # a final check (event may be missed by an interval at the tolerance edge)
    for nm in names:
        if scaled_distance(res.y[:, -1], attractors[nm]) <= tol:
            return nm, float(res.t[-1])
    return "unsettled", float(res.t[-1])


def ray_threshold(x, base: np.ndarray, f: Callable, attractors: Dict[str, np.ndarray], target: str,
                  mp, T: float = 3000.0, rel_tol: float = 1e-3, alpha_cap: float = 50.0) -> dict:
    """Distance to the basin boundary along the ray base + alpha*(x - base).

    alpha* is the smallest alpha >= 0 at which the fate is `target` (the other attractor),
    found by bisection over a probe ladder. Interpretation: alpha* > 1 means x lies in the
    baseline basin and its deviation from baseline could be scaled up by alpha* before the
    boundary; alpha* < 1 means x is already inside the target basin (the boundary is at
    fraction alpha* of the way to x). `None` if no flip occurs within the feasible ray.
    """
    base = np.asarray(base, float)
    d = np.asarray(x, float) - base
    lo_b, hi_b = feasible_bounds(mp)
    hi_b = hi_b.copy()
    hi_b[IDX["D"]] = np.inf  # D is an input filter reset to 1 within minutes by the no-input fate
    a_max = alpha_cap
    for i in range(N_STATES):
        if d[i] > 1e-14 and np.isfinite(hi_b[i]):
            a_max = min(a_max, (hi_b[i] - base[i]) / d[i])
        elif d[i] < -1e-14 and np.isfinite(lo_b[i]):
            a_max = min(a_max, (lo_b[i] - base[i]) / d[i])
    a_max = max(a_max, 1.0)

    def lab(alpha):
        return fate(base + alpha * d, f, attractors, T=T)[0]

    ladder = [p for p in (1.0, 1.25, 1.5, 2.0, 3.0, 5.0, 10.0, 20.0, 50.0) if p <= a_max + 1e-12]
    if lab(1.0) == target:
        a_lo, a_hi = 0.0, 1.0
    else:
        a_lo, a_hi = 1.0, None
        for p in ladder[1:]:
            if lab(p) == target:
                a_hi = p
                break
            a_lo = p
        if a_hi is None:
            return {"alpha_star": None, "alpha_max": a_max, "label_at_1": lab(1.0),
                    "note": "no flip within the feasible ray"}
    while (a_hi - a_lo) > rel_tol * max(a_hi, 1e-9):
        mid = 0.5 * (a_lo + a_hi)
        if lab(mid) == target:
            a_hi = mid
        else:
            a_lo = mid
    return {"alpha_star": 0.5 * (a_lo + a_hi), "alpha_max": a_max, "label_at_1": lab(1.0), "note": None}


def classify_end(mp, dv, baseline, x_end, T: float = 4000.0, tol: float = 1e-3) -> dict:
    """What does the no-input system do from x_end? (condition `baseline` is the reference attractor)

    'recovered'  - settles back onto the condition's baseline within the horizon;
    'persistent' - settles onto a different stable equilibrium (reported with its S);
    'unsettled'  - neither within the horizon (very slow recovery or a limit cycle).
    """
    f = make_f(mp, dv, baseline.N1, baseline.N2)
    low = np.array(baseline.x)
    if scaled_distance(x_end, low) <= tol:  # already at the baseline (the event cannot cross into the band)
        return {"label": "recovered", "time": 0.0, "S_end": float(low[IDX["S"]])}

    def ev(t, y):
        return tol - scaled_distance(y, low)

    ev.terminal, ev.direction = True, 1
    res = solve_ivp(lambda t, y: f(y), (0.0, T), np.asarray(x_end, float), method="Radau", rtol=1e-8, atol=1e-10,
                    events=ev)
    if len(res.t_events[0]):
        return {"label": "recovered", "time": float(res.t_events[0][0]), "S_end": float(low[IDX["S"]])}
    xf = res.y[:, -1]
    sol = root(f, xf, method="hybr", tol=1e-13)
    if np.all(np.isfinite(sol.x)) and np.max(np.abs(f(sol.x))) < 1e-8:
        if scaled_distance(sol.x, low) <= tol:  # the settled state IS the baseline
            return {"label": "recovered", "time": float(res.t[-1]), "S_end": float(low[IDX["S"]])}
        es = eigen_summary(numerical_jacobian(f, sol.x))
        if es["stable"]:
            return {"label": "persistent", "time": float(res.t[-1]), "S_end": float(sol.x[IDX["S"]])}
    return {"label": "unsettled", "time": float(res.t[-1]), "S_end": float(xf[IDX["S"]])}


# ---------------------------------------------------------------------------------------
# Saddle location by edge tracking on the line between two stable states
# ---------------------------------------------------------------------------------------
def find_separating_saddle(x_low, x_high, f, candidate_saddles: Sequence["Equilibrium"], T: float = 3000.0,
                           n_bisect: int = 60) -> dict:
    """Edge tracking on the line x_low -> x_high, verified against candidate saddles.

    1. Bisect alpha for the fate flip along the line (high precision).
    2. Integrate from just below the boundary (alpha_lo): a trajectory started on the
       separatrix lingers near the saddle that lies ON it before leaving.
    3. For each candidate saddle (from the multi-start search) report the minimum scaled
       distance the edge trajectory reaches. A candidate is 'on the separatrix' if that
       distance is small (<= 1e-2) while the endpoints sit in their own basins.
    """
    atts = {"low": np.asarray(x_low, float), "high": np.asarray(x_high, float)}
    base, d = atts["low"], atts["high"] - atts["low"]
    if fate(base, f, atts, T=T)[0] != "low" or fate(atts["high"], f, atts, T=T)[0] != "high":
        return {"found": False, "note": "endpoints are not in their own basins"}
    a_lo, a_hi = 0.0, 1.0
    for _ in range(n_bisect):
        mid = 0.5 * (a_lo + a_hi)
        if fate(base + mid * d, f, atts, T=T)[0] == "high":
            a_hi = mid
        else:
            a_lo = mid
    x_edge = base + a_lo * d
    sol = solve_ivp(lambda t, y: f(y), (0.0, T), x_edge, method="Radau", rtol=1e-11, atol=1e-13, dense_output=True)
    ts = np.linspace(0.0, sol.t[-1], 6000)
    ys = sol.sol(ts)
    out = {"found": True, "alpha_flip": 0.5 * (a_lo + a_hi), "bisect_width": a_hi - a_lo, "candidates": [],
           "edge_states": [ys[:, k].copy() for k in range(0, ts.size, 20)]}
    for eq in candidate_saddles:
        dist = np.array([scaled_distance(ys[:, k], eq.x) for k in range(ts.size)])
        k = int(np.argmin(dist))
        out["candidates"].append({"saddle_S": float(eq.x[IDX["S"]]), "min_scaled_distance": float(dist[k]),
                                  "time_of_closest_approach": float(ts[k])})
    return out


def saddle_manifold_test(saddle: "Equilibrium", f, attractors: Dict[str, np.ndarray], delta: float = 1e-5,
                         T: float = 4000.0) -> dict:
    """Perturb a saddle along its unstable eigenvector in both directions and record the fates.

    For an index-1 saddle on the boundary between two basins the two perturbations must
    end in DIFFERENT attractors (the unstable manifold connects the saddle to both).
    """
    J = numerical_jacobian(f, saddle.x)
    w, V = np.linalg.eig(J)
    k = int(np.argmax(w.real))
    v = V[:, k].real
    v = v / np.max(np.abs(v) / np.maximum(np.abs(saddle.x), 1e-3))  # unit in scaled coordinates
    out = {"unstable_eigenvalue": float(w[k].real), "eigenvalue_imag": float(w[k].imag), "fates": {}}
    for sign in (+1, -1):
        x = saddle.x + sign * delta * v
        out["fates"][sign] = fate(x, f, attractors, T=T)[0]
    out["connects_two_attractors"] = len(set(out["fates"].values())) == 2
    return out


# ---------------------------------------------------------------------------------------
# Basin sampling
# ---------------------------------------------------------------------------------------
def basin_fractions(f, attractors: Dict[str, np.ndarray], mp, n: int = 300, seed: int = 1, T: float = 2500.0,
                    box=None) -> dict:
    """Fate of Latin-hypercube initial states in the sampling box (NOT a physical prior)."""
    lo, hi = box if box is not None else sampling_box(mp)
    pts = lo + qmc.LatinHypercube(d=N_STATES, seed=seed).random(n) * (hi - lo)
    counts: Dict[str, int] = {}
    labels = []
    for p in pts:
        lab, _ = fate(p, f, attractors, T=T)
        counts[lab] = counts.get(lab, 0) + 1
        labels.append(lab)
    out = {"n": n, "counts": counts, "seed": seed, "T": T, "labels": labels, "points": pts}
    for lab, c in counts.items():
        p = c / n
        z = 1.96
        den = 1 + z * z / n
        centre = (p + z * z / (2 * n)) / den
        half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
        out[f"frac_{lab}"] = p
        out[f"ci95_{lab}"] = (float(centre - half), float(centre + half))
    return out


def state_scales(mp) -> np.ndarray:
    """Natural per-state scales used to express perturbation sizes (documented, provisional)."""
    return np.array([1.0, 1.0, max(mp.phi_Ca, 1e-3), 1.0, 1.0, 1.0, mp.q_M / mp.k_C, 1.0,
                     mp.W_max - mp.W_min, mp.W_max - mp.W_min, 1.0, 1.0])


def basin_vs_perturbation(f, attractors, base, mp, radii: Sequence[float] = (0.02, 0.05, 0.1, 0.2, 0.4, 0.8),
                          n_dir: int = 40, seed: int = 3, T: float = 2500.0, skip_D: bool = True) -> List[dict]:
    """Fraction of random perturbations of the baseline (in units of state_scales) that recover.

    Directions are random signs/magnitudes on all non-D states; perturbed states are clipped
    to the feasible region. This describes the basin AROUND the baseline, which box sampling
    over the whole feasible region cannot.
    """
    rng = np.random.default_rng(seed)
    sc = state_scales(mp)
    lo, hi = feasible_bounds(mp)
    out = []
    for r in radii:
        n_low = 0
        for _ in range(n_dir):
            u = rng.normal(size=N_STATES)
            if skip_D:
                u[IDX["D"]] = 0.0
            u /= np.linalg.norm(u)
            x = np.clip(base + r * sc * u, lo, hi)
            if fate(x, f, attractors, T=T)[0] == "low":
                n_low += 1
        out.append({"radius": r, "n": n_dir, "n_recover": n_low, "frac_recover": n_low / n_dir})
    return out


def single_axis_thresholds(f, attractors, base, mp, T: float = 2500.0, rel_tol: float = 1e-3) -> List[dict]:
    """Smallest single-state displacement from baseline (each sign) that flips the fate."""
    lo, hi = feasible_bounds(mp)
    sc = state_scales(mp)
    rows = []
    for i, nm in enumerate(STATE_NAMES):
        if nm == "D":
            continue
        for sign in (+1, -1):
            lim = (hi[i] - base[i]) if sign > 0 else (base[i] - lo[i])
            if not np.isfinite(lim):
                lim = 20.0 * sc[i]
            lim = min(lim, 20.0 * sc[i])
            if lim <= 1e-12:
                rows.append({"state": nm, "sign": sign, "threshold": None, "note": "no room at the bound"})
                continue

            def lab(m):
                x = base.copy()
                x[i] = base[i] + sign * m
                return fate(x, f, attractors, T=T)[0]

            if lab(lim) != "high":
                rows.append({"state": nm, "sign": sign, "threshold": None, "max_tested": lim,
                             "note": "no flip up to the feasible limit"})
                continue
            a, b = 0.0, lim
            while (b - a) > rel_tol * b:
                mid = 0.5 * (a + b)
                if lab(mid) == "high":
                    b = mid
                else:
                    a = mid
            rows.append({"state": nm, "sign": sign, "threshold": 0.5 * (a + b), "max_tested": lim, "note": None})
    return rows


# ---------------------------------------------------------------------------------------
# Branch continuation in a model parameter (hysteresis)
# ---------------------------------------------------------------------------------------
def branch_scan(mp_base, dv, N1b: float, N2b: float, name: str, values: Sequence[float], x_start,
                max_jump: float = 0.5) -> List[dict]:
    """Follow an equilibrium branch through parameter values (natural-parameter continuation).

    At each value the previous solution is the initial guess. The scan stops (and reports)
    where the branch is lost: root solve fails, a large jump occurs, or the state leaves the
    feasible region. Each point records stability.
    """
    import dataclasses

    path: List[dict] = []
    x = np.asarray(x_start, float)
    for v in values:
        mp = dataclasses.replace(mp_base, **{name: float(v)})
        f = make_f(mp, dv, N1b, N2b)
        sol = root(f, x, method="hybr", tol=1e-14)
        xs = sol.x
        ok = bool(np.all(np.isfinite(xs))) and feasible(xs, mp) and float(np.max(np.abs(f(xs)))) < 1e-8
        jump = float(np.max(np.abs(xs - x) / np.maximum(1.0, np.abs(x)))) if ok else np.inf
        if not ok or jump > max_jump:
            path.append({"value": float(v), "ok": False, "note": "branch lost (fold or jump)"})
            break
        es = eigen_summary(numerical_jacobian(f, xs))
        path.append({"value": float(v), "ok": True, "x": xs, "stable": es["stable"],
                     "max_real": es["max_real"], "S": float(xs[IDX["S"]]), "G": float(xs[IDX["G"]])})
        x = xs
    return path

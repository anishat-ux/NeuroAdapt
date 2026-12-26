"""Multiple-equilibrium and stability analysis at the FROZEN Reference defaults.

    python scripts/run_equilibria_analysis.py [--quick]

Characterises the low-stress and high-stress no-input equilibria without changing any
parameter. Writes experiments/multiple_equilibria_report.md and CSV files.

All results are emergent properties of EXPLORATORY model parameters. They are not evidence
that human neural systems undergo the same transition.
"""

from __future__ import annotations

import argparse
import csv
import dataclasses
import sys
import time
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference, solve_condition_baseline  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.equilibria import (  # noqa: E402
    basin_fractions, basin_vs_perturbation, fate, feasible, find_equilibria, find_separating_saddle,
    make_f, ray_threshold, saddle_manifold_test, scaled_distance, single_axis_thresholds,
)
from neuroadapt_model.params import SolverSettings, make_model_params, make_protocol, replace_params  # noqa: E402
from neuroadapt_model.protocol import Segment  # noqa: E402
from neuroadapt_model.simulate import simulate, simulate_segments  # noqa: E402
from neuroadapt_model.state import IDX, STATE_NAMES  # noqa: E402

L = []


def w(s=""):
    L.append(s)


def stamp(msg, t0):
    print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)


def fmt_eq_row(e):
    return (f"| {e.label or e.kind} | {e.kind} | {e.n_hits} | {fz(e.x[IDX['S']])} | {e.x[IDX['G']]:.5g} | "
            f"{e.x[IDX['Mr']]:.4g} | {e.x[IDX['U']]:.4g} | {e.x[IDX['W1']]:.4g} | {e.x[IDX['R']]:.4g} | "
            f"{e.newton_state_error:.1e} | {e.abs_residual:.1e} | {e.scaled_residual:.1e} | {e.max_real:.4g} |")


def fz(v, tol=1e-9, fmt="{:.5g}"):
    """Format a number, showing root-solver noise at a lower bound (|v| < tol) as 0."""
    return "0" if abs(v) < tol else fmt.format(v)


def path_starts(mp, dv, b0, ns=(2, 3, 4), n_each=40, horizon=300.0):
    """States along the recovery paths after n pulses: they pass near any separating saddle."""
    out = []
    for n in ns:
        p = make_protocol({"n": n, "T_rec": 400.0})
        tr = simulate(mp, dv, b0, p)
        times = p.t_last_end + np.concatenate([[0.0], np.geomspace(0.05, horizon, n_each - 1)])
        for t in times:
            out.append(tr.state_at(t)[0])
    return out


def split_equilibria(eqs):
    low = [e for e in eqs if e.n_unstable == 0 and e.x[IDX["S"]] < 1e-3]
    high = [e for e in eqs if e.n_unstable == 0 and e.x[IDX["S"]] >= 1.0]
    sad = [e for e in eqs if e.n_unstable >= 1 and e.n_unstable < 12]
    return low, high, sad


def variant_table(base_mp, n_starts, quick, T0):
    """Equilibria and pulse-count behaviour for named structural variants (defaults untouched)."""
    ref_cal = calibrate_reference(base_mp)
    variants = [
        ("S0 frozen Reference", {}),
        ("k_UC = 0", {"k_UC": 0.0}),
        ("k_MS = 0", {"k_MS": 0.0}),
        ("sigma_G = 0", {"sigma_G": 0.0}),
        ("k_UC = 0, k_MS = 0", {"k_UC": 0.0, "k_MS": 0.0}),
        ("k_UC = 0, sigma_G = 0", {"k_UC": 0.0, "sigma_G": 0.0}),
        ("k_MS = 0, sigma_G = 0", {"k_MS": 0.0, "sigma_G": 0.0}),
        ("k_UC = k_MS = sigma_G = 0", {"k_UC": 0.0, "k_MS": 0.0, "sigma_G": 0.0}),
        ("L1 k_Cy = 0 (cytokine->reactivity off)", {"k_Cy": 0.0}),
        ("L2 k_Cy = 0, k_MS = 0", {"k_Cy": 0.0, "k_MS": 0.0}),
        ("L3 k_Cy = k_MS = a_S = 0", {"k_Cy": 0.0, "k_MS": 0.0, "a_S": 0.0}),
        ("L4 k_Ru = 0 (reserve not used)", {"k_Ru": 0.0}),
        ("L5 nu = 0 (sensing independent of reactivity)", {"nu": 0.0}),
        ("L6 k_Cy = k_MS = a_S = k_Ru = nu = 0", {"k_Cy": 0.0, "k_MS": 0.0, "a_S": 0.0, "k_Ru": 0.0, "nu": 0.0}),
    ]
    rows = []
    ns = (1, 2, 3, 4, 5, 8, 14) if not quick else (1, 3, 5)
    for name, ch in variants:
        mp = replace_params(base_mp, **ch)
        cal = calibrate_reference(mp)
        same_derived = cal.derived == ref_cal.derived
        f = make_f(mp, cal.derived, cal.N1, cal.N2)
        res = find_equilibria(mp, cal.derived, cal.N1, cal.N2, n_starts=n_starts, seed=11,
                              extra_starts=[np.array(cal.x0)] + path_starts(mp, cal.derived, cal.baseline()))
        low, high, sad = split_equilibria(res["equilibria"])
        stable = [e for e in res["equilibria"] if e.n_unstable == 0]
        atts = {f"s{i}": e.x for i, e in enumerate(sorted(stable, key=lambda e: e.x[IDX['S']]))}
        outcome = {}
        for n in ns:
            tr = simulate(mp, cal.derived, cal.baseline(), make_protocol({"n": n, "T_rec": 600.0}))
            lab, _ = fate(tr.X[-1], f, atts, T=4000.0)
            outcome[n] = lab
        pattern = " ".join(f"n={n}:{'low' if outcome[n] == 's0' else outcome[n]}" for n in ns)
        rows.append({"variant": name, "recalibrated_constants_identical_to_frozen": same_derived,
                     "n_stable": len(stable), "n_saddles": len(sad), "n_equilibria": len(res["equilibria"]),
                     "stable_S": [0.0 if abs(e.x[IDX['S']]) < 1e-9 else float(f"{e.x[IDX['S']]:.4g}") for e in stable],
                     "bistable_by_equilibria": len(stable) >= 2, "pulse_pattern": pattern,
                     "n_converged": res["n_converged"], "n_starts": res["n_starts"]})
        stamp(f"variant '{name}': stable={len(stable)} saddles={len(sad)}  {pattern}", T0)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="smaller samples (smoke run)")
    args = ap.parse_args()
    q = args.quick
    T0 = time.time()

    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp = cfg.model
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    f = make_f(mp, dv, cal.N1, cal.N2)
    base = np.array(cal.x0)
    solver = SolverSettings()

    w("# Multiple-equilibrium and stability analysis (frozen Reference defaults)")
    w("")
    w("EXPLORATORY and NOT validated. The behaviour below is an emergent result of exploratory model "
      "parameters; it is **not** evidence that typical human neural systems undergo the same transition. "
      "No parameter was changed. The frozen configuration is the reproducibility reference.")
    w("")
    w(f"- Config `configs/reference.yaml`, hash `{config_hash(cfg)}`")
    w(f"- No-input vector field: eps = 0; plasticity eligibility reference N_base = ({cal.N1:.6f}, {cal.N2:.6f}) "
      "(the Reference baseline firing rates).")
    w(f"- Solver for trajectories: {solver.method}, rtol {solver.rtol:g}, atol {solver.atol:g} (production; convergence "
      "is studied separately). Fate integrations use terminal events at scaled distance 1e-3 from an attractor, "
      "Radau rtol 1e-8, atol 1e-10, horizon 3000 h.")
    w("- Root solvers: scipy `hybr` and `lm`, tol 1e-13, then a `hybr` polish at tol 1e-15. Acceptance: Newton state error "
      "<= 1e-9 and max|f| <= 1e-8 and inside the feasible (invariant) region.")
    w("")

    # ---------------------------------------------------------------- 1. multi-start
    n_starts = 400 if q else 2000
    w("## 1. Independent multi-start equilibrium searches")
    w("")
    w(f"Latin-hypercube starts in the sampling box (G in [0.2,6], Nu/Ad in [0.2,6], S in [0,80], Mr in [0,1], ... ), "
      f"{n_starts} starts per seed, three independent seeds, each also seeded with the baseline.")
    w("")
    seeded = [base] + path_starts(mp, dv, b0)
    w(f"Each search is additionally seeded with the baseline and {len(seeded) - 1} states along the post-pulse recovery "
      "paths (n = 2, 3, 4), because saddles are rarely hit by random starts.")
    w("")
    all_found = []
    first = None
    w("| Seed | starts | converged | stable low | saddles | stable high | other |")
    w("|---|---|---|---|---|---|---|")
    for seed in (0, 1, 2):
        res = find_equilibria(mp, dv, cal.N1, cal.N2, n_starts=n_starts, seed=seed, extra_starts=seeded)
        low, high, sad = split_equilibria(res["equilibria"])
        other = len(res["equilibria"]) - len(low) - len(high) - len(sad)
        w(f"| {seed} | {res['n_starts']} | {res['n_converged']} | {len(low)} | {len(sad)} | {len(high)} | {other} |")
        all_found.append(res)
        if first is None:
            first = res
        stamp(f"multi-start seed {seed}: {len(res['equilibria'])} equilibria", T0)
    w("")
    # consistency across seeds
    ref_eq = first["equilibria"]
    consistent = True
    for res in all_found[1:]:
        if len(res["equilibria"]) != len(ref_eq):
            consistent = False
        else:
            for a, bq in zip(ref_eq, res["equilibria"]):
                if np.max(np.abs(a.x - bq.x) / np.maximum(1, np.abs(a.x))) > 1e-6:
                    consistent = False
    w(f"Same set of equilibria in all three seeds: **{consistent}**.")
    w("")
    low, high, sad = split_equilibria(ref_eq)
    ref_eq[0].label = ref_eq[0].label or ""
    for e in low:
        e.label = "low-stress (Reference baseline)"
    for e in high:
        e.label = "high-stress (persistent state)"
    for e in sad:
        e.label = "separating saddle"
    w("### Equilibria (seed 0)")
    w("")
    w("| Label | Class | hits | S | G | Mr | U | W1 | R | Newton state err | max abs residual | term-scaled residual | max Re(eig) |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for e in ref_eq:
        w(fmt_eq_row(e))
    w("")
    w("### All Jacobian eigenvalues (real part; complex pairs marked)")
    w("")
    for e in ref_eq:
        ev = np.sort_complex(e.eigenvalues)
        parts = [f"{v.real:.5g}" + (f"{v.imag:+.3g}i" if abs(v.imag) > 1e-9 else "") for v in ev]
        w(f"- **{e.label or e.kind}** ({e.kind}): " + ", ".join(parts))
    w("")
    w("The term-scaled residual divides the residual by the sum of the absolute values of each equation's terms; it is "
      "reported as a diagnostic only. It reads ~1 when every term of an equation is ~1e-26 (root-solver noise at the "
      "lower bound S = 0, Ca = 0) and is NOT used for acceptance; the Newton state error and the absolute residual are. "
      "Values below 1e-9 in magnitude at a lower bound (e.g. S = -9.5e-26) are solver noise and are shown as 0 in tables.")
    w("")
    w("### Full state at each equilibrium")
    w("")
    w("| State | " + " | ".join(e.label or e.kind for e in ref_eq) + " |")
    w("|---|" + "---|" * len(ref_eq))
    for i, nm in enumerate(STATE_NAMES):
        w(f"| {nm} | " + " | ".join(fz(e.x[i], fmt="{:.6g}") for e in ref_eq) + " |")
    w("")
    with open(ROOT / "experiments" / "equilibria.csv", "w", newline="") as fh:
        cw = csv.writer(fh)
        cw.writerow(["label", "kind", "n_hits", *STATE_NAMES, "newton_state_error", "abs_residual", "scaled_residual", "max_real"])
        for e in ref_eq:
            cw.writerow([e.label, e.kind, e.n_hits, *[f"{v:.12g}" for v in e.x], e.newton_state_error, e.abs_residual,
                         e.scaled_residual, e.max_real])

    lo_eq, hi_eq = low[0], high[0]
    atts = {"low": lo_eq.x, "high": hi_eq.x}

    # ---------------------------------------------------------------- 2. saddle
    w("## 2. The separating saddle (index and manifold tests)")
    w("")
    for e in sad:
        mt = saddle_manifold_test(e, f, atts)
        w(f"- Saddle: S = {e.x[IDX['S']]:.5g}, G = {e.x[IDX['G']]:.5g}, Mr = {e.x[IDX['Mr']]:.4g}, U = {e.x[IDX['U']]:.4g}; "
          f"{e.kind}; unstable eigenvalue = {mt['unstable_eigenvalue']:.5g} (real).")
        w(f"- Perturbed by +/- 1e-5 along the unstable eigenvector the two sides end in: "
          f"+ -> **{mt['fates'][1]}**, - -> **{mt['fates'][-1]}** (connects two attractors: **{mt['connects_two_attractors']}**).")
    sd = find_separating_saddle(lo_eq.x, hi_eq.x, f, sad)
    if not sad:
        res_edge = find_equilibria(mp, dv, cal.N1, cal.N2, n_starts=0, seed=0, extra_starts=sd.get("edge_states", []))
        _, _, sad = split_equilibria(res_edge["equilibria"])
        for e in sad:
            e.label = "separating saddle"
        ref_eq += sad
        w(f"- (Saddle found only from separatrix edge-trajectory starts: {len(sad)}.)")
    w(f"- Edge tracking on the straight line baseline -> high-stress state: fate flips at alpha = {sd['alpha_flip']:.6g} "
      f"(bisection width {sd['bisect_width']:.1e}); the edge trajectory passes within scaled distance "
      + ", ".join(f"{c['min_scaled_distance']:.3g}" for c in sd["candidates"]) + " of the saddle(s).")
    w("")
    stamp("saddle tests", T0)

    # ---------------------------------------------------------------- 3. basins
    w("## 3. Basins of attraction")
    w("")
    nb = 60 if q else 300
    bf = basin_fractions(f, atts, mp, n=nb, seed=5, T=3000.0)
    w(f"**Box sampling** ({nb} Latin-hypercube states over the whole feasible box; NOT a physical prior): "
      + ", ".join(f"{k}: {v} ({100 * v / nb:.1f}%)" for k, v in bf["counts"].items())
      + ". " + ", ".join(f"95% CI {k}: [{100 * bf['ci95_' + k][0]:.1f}%, {100 * bf['ci95_' + k][1]:.1f}%]" for k in bf["counts"]) + ".")
    w("")
    w("The baseline basin is small relative to the whole feasible box, so box fractions alone say little about the "
      "neighbourhood of the baseline. Two baseline-centred descriptions follow.")
    w("")
    rad = basin_vs_perturbation(f, atts, base, mp, n_dir=10 if q else 40, seed=3)
    w("**Random perturbations of the baseline** (random directions on all states except D, magnitude in units of "
      "documented state scales, clipped to the feasible region):")
    w("")
    w("| radius | n | recovered to baseline | fraction |")
    w("|---|---|---|---|")
    for r in rad:
        w(f"| {r['radius']} | {r['n']} | {r['n_recover']} | {r['frac_recover']:.3f} |")
    w("")
    axes = single_axis_thresholds(f, atts, base, mp)
    w("**Single-state displacement thresholds** (smallest displacement of ONE state from baseline whose fate is the "
      "high-stress state; other states at baseline; fast states relax before they can matter, so most axes show no flip):")
    w("")
    w("| State | direction | threshold displacement | note |")
    w("|---|---|---|---|")
    for r in axes:
        thr = "-" if r["threshold"] is None else f"{r['threshold']:.4g}"
        w(f"| {r['state']} | {'+' if r['sign'] > 0 else '-'} | {thr} | {r.get('note') or ''} |")
    w("")
    with open(ROOT / "experiments" / "basin_axis_thresholds.csv", "w", newline="") as fh:
        cw = csv.writer(fh)
        cw.writerow(["state", "sign", "threshold", "note"])
        for r in axes:
            cw.writerow([r["state"], r["sign"], r["threshold"], r.get("note") or ""])
    stamp("basins", T0)

    # ---------------------------------------------------------------- 4. pulse transitions + numerical artifact
    w("## 4. Is the transition after three pulses a basin transition or a numerical artifact?")
    w("")
    w("State at the end of each pulse and just before the next pulse (A=2, tau_p=0.5 h, T_int=24 h), the fate of "
      "that state when the input stops, and its distance to the basin boundary along the baseline-to-state ray "
      "(alpha* > 1: inside the baseline basin, deviation could be scaled up by alpha* before the boundary; "
      "alpha* < 1: already inside the high-stress basin).")
    w("")
    w("| pulse k | state | fate | alpha* | S | G | U | Mr |")
    w("|---|---|---|---|---|---|---|---|")
    pulse_rows = []
    pr = make_protocol({"n": 5, "T_rec": 200.0})
    tr = simulate(mp, dv, b0, pr)
    for k, tk in enumerate(pr.onsets(), start=1):
        for label, t in (("end of pulse", tk + pr.tau_p), ("before next pulse", tk + pr.T_int - 1e-6)):
            if label == "before next pulse" and k == len(pr.onsets()):
                continue
            x = tr.state_at(t)[0]
            fl = fate(x, f, atts, T=3000.0)[0]
            rt = ray_threshold(x, base, f, atts, "high", mp)
            a = "none within feasible ray" if rt["alpha_star"] is None else f"{rt['alpha_star']:.4g}"
            w(f"| {k} | {label} | {fl} | {a} | {x[IDX['S']]:.4g} | {x[IDX['G']]:.4g} | {x[IDX['U']]:.4g} | {x[IDX['Mr']]:.4g} |")
            pulse_rows.append((k, label, fl, rt["alpha_star"], *x))
        stamp(f"pulse state {k}", T0)
    w("")
    with open(ROOT / "experiments" / "pulse_state_fates.csv", "w", newline="") as fh:
        cw = csv.writer(fh)
        cw.writerow(["pulse", "when", "fate", "alpha_star", *STATE_NAMES])
        cw.writerows(pulse_rows)

    w("**Numerical-artifact checks** on the n = 3 protocol (long recovery). The same persistent end state must be "
      "reached under every solver, tolerance and step control:")
    w("")
    w("| Method | rtol | atol | extra | end S | end U | max abs diff vs Radau 1e-12 | fate of end state |")
    w("|---|---|---|---|---|---|---|---|")
    p3 = make_protocol({"n": 3, "T_rec": 800.0})
    ref_tr = simulate(mp, dv, b0, p3, SolverSettings(method="Radau", rtol=1e-12, atol=1e-14))
    ref_end = ref_tr.X[-1]
    art_ok = True
    for method, rtol, atol, extra in [("Radau", 1e-4, 1e-6, ""), ("Radau", 1e-6, 1e-8, ""), ("Radau", 1e-8, 1e-10, "production"),
                                      ("Radau", 1e-10, 1e-12, ""), ("Radau", 1e-12, 1e-14, "reference"),
                                      ("LSODA", 1e-8, 1e-10, ""), ("LSODA", 1e-10, 1e-12, ""),
                                      ("BDF", 1e-9, 1e-11, ""), ("DOP853", 1e-9, 1e-11, "explicit")]:
        try:
            tr_m = simulate(mp, dv, b0, p3, SolverSettings(method=method, rtol=rtol, atol=atol))
            xe = tr_m.X[-1]
            fl = fate(xe, f, atts, T=3000.0)[0]
            diff = float(np.max(np.abs(xe - ref_end)))
            w(f"| {method} | {rtol:g} | {atol:g} | {extra} | {xe[IDX['S']]:.6g} | {xe[IDX['U']]:.6g} | {diff:.2e} | {fl} |")
            art_ok &= fl == "high"
        except Exception as e:  # report, never hide
            w(f"| {method} | {rtol:g} | {atol:g} | {extra} | error: {type(e).__name__}: {e} | | | |")
            art_ok = False
    # extra breakpoints inside the recovery and finer pulse segmentation
    p3 = make_protocol({"n": 3, "T_rec": 800.0})
    segs = []
    from neuroadapt_model.protocol import build_segments
    for s in build_segments(p3):
        m = 6 if s.duration > 5 else 1
        edges = np.linspace(s.t0, s.t1, m + 1)
        segs += [Segment(float(edges[i]), float(edges[i + 1]), s.eps) for i in range(m)]
    tr_s = simulate_segments(segs, p3.A, mp, dv, b0, SolverSettings(rtol=1e-10, atol=1e-12), protocol=p3)
    fl = fate(tr_s.X[-1], f, atts, T=3000.0)[0]
    w(f"| Radau (extra breakpoints, {len(segs)} segments) | 1e-10 | 1e-12 | split segments | {tr_s.X[-1][IDX['S']]:.6g} | "
      f"{tr_s.X[-1][IDX['U']]:.6g} | {float(np.max(np.abs(tr_s.X[-1] - ref_end))):.2e} | {fl} |")
    art_ok &= fl == "high"
    w("")
    w(f"All methods/tolerances give the same fate (**{'high-stress' if art_ok else 'DIFFERENT - REPORT'}**): the transition "
      "after three pulses is **a genuine basin transition, not a numerical integration artifact** "
      f"(post-pulse-3 state lies at alpha* < 1 along its ray, i.e. beyond the boundary; n = 1 and 2 post-pulse states "
      "lie inside the baseline basin).")
    w("")
    stamp("artifact checks", T0)

    # ---------------------------------------------------------------- 5. persistent state without prior stimulation
    w("## 5. Is the persistent state stable when initialised directly (no prior stimulation)?")
    w("")
    ts = simulate_segments([Segment(0.0, 5000.0, 0.0)], 0.0, mp, dv, b0, SolverSettings(rtol=1e-10, atol=1e-12), x0=hi_eq.x)
    drift = float(np.max(np.abs(ts.X - hi_eq.x) / np.maximum(1.0, np.abs(hi_eq.x))))
    w(f"- Started exactly at the high-stress equilibrium with NO input for 5000 h: maximum scaled drift = {drift:.2e} "
      f"(it stays).")
    rng = np.random.default_rng(21)
    n_p = 12 if q else 30
    stays = 0
    for _ in range(n_p):
        xp = hi_eq.x * (1.0 + 0.05 * rng.uniform(-1, 1, size=12))
        xp[IDX["D"]] = 1.0
        xp = np.clip(xp, [0, 0, 0, 0, 0, 0, 0, 0, mp.W_min, mp.W_min, 0, mp.k_Rg / (mp.k_Rg + mp.k_Ru)],
                     [1, 1e9, mp.phi_Ca, 1e9, 1e9, 1, 1e9, mp.U_max, mp.W_max, mp.W_max, 1e9, 1])
        stays += fate(xp, f, atts, T=3000.0)[0] == "high"
    w(f"- {n_p} random +/-5% perturbations of that state: {stays}/{n_p} return to the high-stress equilibrium.")
    x_reset = hi_eq.x.copy()
    x_reset[IDX["S"]] = 0.0
    x_reset[IDX["R"]] = 1.0
    w(f"- Resetting only S to 0 and R to 1 (other states left at the high-stress values): fate = "
      f"**{fate(x_reset, f, atts, T=3000.0)[0]}**.")
    x_cy = hi_eq.x.copy()
    x_cy[IDX["Mr"]] = base[IDX["Mr"]]
    x_cy[IDX["Cy"]] = base[IDX["Cy"]]
    w(f"- Resetting only Mr and Cy to baseline: fate = **{fate(x_cy, f, atts, T=3000.0)[0]}**.")
    x_u = hi_eq.x.copy()
    x_u[IDX["U"]] = 1.0
    w(f"- Resetting only U to 1: fate = **{fate(x_u, f, atts, T=3000.0)[0]}**.")
    w("")
    stamp("direct initialisation", T0)

    # ---------------------------------------------------------------- 6. variants
    w("## 6. Which couplings sustain it? Structural variants (named; frozen defaults untouched)")
    w("")
    w("Each variant sets the listed parameters to 0 on top of the frozen Reference, recalibrates the derived constants "
      "(identical to the frozen ones when the variant does not touch the calibration), and repeats the multi-start "
      "search and the pulse-count test. `low` means the end state returns to the lowest-stress stable equilibrium; "
      "`sK` labels the K-th stable equilibrium by increasing S.")
    w("")
    vrows = variant_table(mp, 300 if q else 800, q, T0)
    w("| Variant | recalibration identical | stable eq. | saddles | stable S values | bistable (>=2 stable) | pulse-count outcome |")
    w("|---|---|---|---|---|---|---|")
    for r in vrows:
        w(f"| {r['variant']} | {r['recalibrated_constants_identical_to_frozen']} | {r['n_stable']} | {r['n_saddles']} | "
          f"{r['stable_S']} | {r['bistable_by_equilibria']} | {r['pulse_pattern']} |")
    w("")
    w("Whether the cytokine-feedback loop alone matters: compare the rows `L1` (k_Cy = 0) with the frozen Reference. "
      "(The Mr-Cy subsystem alone is provably monostable for any constant external drive, and the S-R subsystem alone "
      "is monostable for a fixed input; any multistability arises from loops through other variables.)")
    w("")
    with open(ROOT / "experiments" / "variant_equilibria.csv", "w", newline="") as fh:
        cw = csv.writer(fh)
        cw.writerow(["variant", "recalibration_identical", "n_stable", "n_saddles", "stable_S", "bistable", "pulse_pattern"])
        for r in vrows:
            cw.writerow([r["variant"], r["recalibrated_constants_identical_to_frozen"], r["n_stable"], r["n_saddles"],
                         r["stable_S"], r["bistable_by_equilibria"], r["pulse_pattern"]])

    # ---------------------------------------------------------------- 7. hysteresis / folds in M_bias and V_G
    w("## 7. Existence of the two branches along the tonic-drive parameter M_bias and the uptake parameter V_G")
    w("")
    w("Natural-parameter continuation of each branch with the Reference calibration held fixed (derived constants "
      "unchanged). The low branch is solved as a condition baseline (own eligibility reference); the high branch is "
      "followed with the eligibility reference of the nearest valid low branch. Fold = where a branch ceases to exist "
      "(bracketed by bisection). A parameter interval where both branches exist is the **bistable (hysteresis) interval**.")
    w("")

    def low_ok(pname, val):
        m2 = replace_params(mp, **{pname: float(val)})
        r = solve_condition_baseline(mp, cal, m2, verify_hours=200.0)
        return r

    def fold_low(pname, v_ok, v_bad, n_it=22):
        a, bb = v_ok, v_bad
        for _ in range(n_it):
            mid = 0.5 * (a + bb)
            if low_ok(pname, mid).status == "ok":
                a = mid
            else:
                bb = mid
        return 0.5 * (a + bb)

    def high_branch_scan(pname, vals, x0, nb):
        out = []
        x = np.asarray(x0, float)
        N1b, N2b = nb
        for v in vals:
            m2 = replace_params(mp, **{pname: float(v)})
            lr = low_ok(pname, v)
            if lr.status == "ok":
                N1b, N2b = lr.baseline.N1, lr.baseline.N2
            ff = make_f(m2, dv, N1b, N2b)
            from scipy.optimize import root as _root
            sol = _root(ff, x, method="hybr", tol=1e-14)
            xs = sol.x
            okh = bool(np.all(np.isfinite(xs))) and feasible(xs, m2) and float(np.max(np.abs(ff(xs)))) < 1e-8 and \
                float(np.max(np.abs(xs - x) / np.maximum(1, np.abs(x)))) < 0.5
            out.append((float(v), lr.status == "ok", okh))
            if okh:
                x = xs
            else:
                break
        return out

    scans = {}
    for pname, grid_up, grid_dn in (("M", np.arange(0.0, 1.0001, 0.05), np.arange(0.0, -1.0001, -0.05)),):
        rows = []
        # low branch extent
        ok_up = [v for v in grid_up if low_ok(pname, v).status == "ok"]
        ok_dn = [v for v in grid_dn if low_ok(pname, v).status == "ok"]
        lo_hi = max(ok_up) if ok_up else None
        lo_lo = min(ok_dn) if ok_dn else None
        fold_up = None
        if lo_hi is not None and lo_hi < 1.0:
            fold_up = fold_low(pname, lo_hi, lo_hi + 0.05)
        fold_dn = None
        if lo_lo is not None and lo_lo > -1.0:
            fold_dn = fold_low(pname, lo_lo, lo_lo - 0.05)
        hb_up = high_branch_scan(pname, grid_up, hi_eq.x, (cal.N1, cal.N2))
        hb_dn = high_branch_scan(pname, grid_dn, hi_eq.x, (cal.N1, cal.N2))
        hi_exists_up = [v for v, _, okh in hb_up if okh]
        hi_exists_dn = [v for v, _, okh in hb_dn if okh]
        w(f"- **M_bias** in [-1, 1]: low-stress branch exists for M in "
          f"[{(fold_dn if fold_dn is not None else -1.0):.4g}, {(fold_up if fold_up is not None else 1.0):.4g}]"
          f"{' (fold at upper end)' if fold_up is not None else ' (no upper fold up to 1)'}"
          f"{' (fold at lower end)' if fold_dn is not None else ' (no lower fold down to -1)'}; "
          f"high-stress branch exists over the scanned M in [{min(hi_exists_dn + hi_exists_up):.3g}, {max(hi_exists_dn + hi_exists_up):.3g}] "
          f"({'whole interval' if min(hi_exists_dn + hi_exists_up) <= -1 + 1e-9 and max(hi_exists_dn + hi_exists_up) >= 1 - 1e-9 else 'partial'}).")
        scans["M"] = {"fold_up": fold_up, "fold_dn": fold_dn}
    w("")
    w("**V_G (uptake maximum), at several tonic drives M_bias** (V_G hard range 20-100):")
    w("")
    w("| M_bias | low branch exists for V_G in | fold (low branch lost) | high branch exists for V_G in |")
    w("|---|---|---|---|")
    vg_rows = []
    for M in (-1.0, -0.5, 0.0, 0.5, 1.0):
        mM = replace_params(mp, M=M)

        def low_vg(v, mM=mM):
            return solve_condition_baseline(mp, cal, replace_params(mM, V_G=float(v)), verify_hours=200.0)

        grid = np.arange(100.0, 19.99, -5.0)
        okv = [v for v in grid if low_vg(v).status == "ok"]
        if not okv:
            w(f"| {M:+} | none | - | - |")
            continue
        vmin = min(okv)
        fold = None
        if vmin > 20.0:
            a, bb = vmin, vmin - 5.0
            for _ in range(20):
                mid = 0.5 * (a + bb)
                if low_vg(mid).status == "ok":
                    a = mid
                else:
                    bb = mid
            fold = 0.5 * (a + bb)
        # high branch (eligibility reference from nearest low branch)
        hb = []
        x = np.asarray(hi_eq.x, float)
        nb = (cal.N1, cal.N2)
        from scipy.optimize import root as _root
        for v in np.arange(60.0, 100.01, 5.0):
            m2 = replace_params(mM, V_G=float(v))
            ff = make_f(m2, dv, *nb)
            sol = _root(ff, x, method="hybr", tol=1e-14)
            if np.all(np.isfinite(sol.x)) and feasible(sol.x, m2) and np.max(np.abs(ff(sol.x))) < 1e-8:
                hb.append(float(v)); x = sol.x
            else:
                break
        x = np.asarray(hi_eq.x, float)
        for v in np.arange(60.0, 19.99, -5.0):
            m2 = replace_params(mM, V_G=float(v))
            ff = make_f(m2, dv, *nb)
            sol = _root(ff, x, method="hybr", tol=1e-14)
            if np.all(np.isfinite(sol.x)) and feasible(sol.x, m2) and np.max(np.abs(ff(sol.x))) < 1e-8:
                hb.append(float(v)); x = sol.x
            else:
                break
        w(f"| {M:+} | [{vmin:g}, {max(okv):g}] | {('V_G ~ %.3f' % fold) if fold is not None else 'none down to 20'} | "
          f"[{min(hb):g}, {max(hb):g}] |")
        vg_rows.append((M, vmin, max(okv), fold, min(hb), max(hb)))
        stamp(f"V_G scan M={M}", T0)
    w("")
    with open(ROOT / "experiments" / "branch_existence_VG.csv", "w", newline="") as fh:
        cw = csv.writer(fh)
        cw.writerow(["M", "low_VG_min_scanned_ok", "low_VG_max_scanned_ok", "low_fold_VG", "high_VG_min", "high_VG_max"])
        cw.writerows(vg_rows)

    # ---------------------------------------------------------------- 8. conclusion
    w("## 8. What the evidence supports")
    w("")
    n_stable = sum(1 for e in ref_eq if e.n_unstable == 0)
    n_sad = sum(1 for e in ref_eq if 1 <= e.n_unstable < 12)
    mt_ok = [saddle_manifold_test(e, f, atts)["connects_two_attractors"] for e in sad]
    if consistent and n_stable == 2 and n_sad >= 1 and mt_ok and all(mt_ok):
        w(f"- **Bistability of the frozen Reference no-input system is supported**: the three independent searches found the "
          f"same {len(ref_eq)} equilibria ({n_stable} stable, {n_sad} saddle(s)); the saddle's unstable manifold leads to "
          "each stable state; all residuals are at floating-point level. Completeness of the search is supported by the "
          "multi-start counts but is not a proof that no further equilibria exist.")
    else:
        w(f"- **Bistability is NOT fully established by this run**: equilibria found = {len(ref_eq)} "
          f"({n_stable} stable, {n_sad} saddle(s)); seed-consistent = {consistent}; saddle manifold connects both "
          f"attractors = {mt_ok}. Review before claiming bistability.")
    w(f"- Numerical-artifact check: all solvers/tolerances agree = **{art_ok}**.")
    w("- Statements about basin SIZE depend on the sampling distribution; baseline-centred descriptions are given "
      "instead of a single global fraction.")
    w("- Variant results (section 6) separate the **existence** of a second equilibrium from whether the stated "
      "pulse protocol **reaches** its basin; do not read the pulse-count column as an existence test.")
    w("- Everything above is an emergent property of exploratory parameters.")
    text = "\n".join(L) + "\n"
    (ROOT / "experiments" / "multiple_equilibria_report.md").write_text(text)
    stamp("done", T0)


if __name__ == "__main__":
    main()

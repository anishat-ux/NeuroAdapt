"""Solver convergence study (outcome level). Writes experiments/convergence_report.md.

    python scripts/run_convergence.py [--quick]

Reference solution: Radau, rtol 1e-10, atol 1e-12 (and a rtol 1e-12 check of the reference
itself). Ladder: rtol 1e-4 ... 1e-10 (atol = 1e-2 * rtol). Cross-solver: LSODA, BDF, DOP853.
Frozen parameters; exploratory model.
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.convergence import ACCEPT_REL, DEFAULT_LADDER, compare_flat, run_flat, solver_for  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import SolverSettings, make_protocol  # noqa: E402
from neuroadapt_model.scenarios import Scenario, build_condition  # noqa: E402
from neuroadapt_model.stability import eigen_summary, numerical_jacobian  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    q = ap.parse_args().quick
    T0 = time.time()
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp = cfg.model
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()

    # (label, condition, protocol)
    c_M = build_condition(mp, cal, "M_bias +0.5", M=0.5)
    c_G3 = build_condition(mp, cal, "G3 reduce", scenario=Scenario("G3", "reduce"))
    cases = [
        ("Reference, n=1 (single input)", None, {"n": 1, "T_rec": 336.0}),
        ("Reference, n=2 (recovers)", None, {"n": 2, "T_rec": 336.0}),
        ("Reference, n=3, tau_p=0.25 (recovers)", None, {"n": 3, "tau_p": 0.25, "T_rec": 336.0}),
        ("Reference, n=5 Experiment B (persistent state)", None, {"n": 5, "T_rec": 168.0}),
        ("M_bias +0.5, n=2", c_M, {"n": 2, "T_rec": 336.0}),
        ("Glia G3 reduce, n=2", c_G3, {"n": 2, "T_rec": 336.0}),
    ]
    if q:
        cases = cases[:2] + cases[3:4]
    ladder = DEFAULT_LADDER if not q else (1e-4, 1e-6, 1e-8)

    L = ["# Solver convergence study (outcome level)", "",
         "EXPLORATORY model, frozen parameters. No universal state-level threshold is imposed. Each scientific outcome "
         "(positive peaks, stress AUC+, synaptic deviations, residuals, recovery times, censoring) is compared with a "
         "tight-tolerance reference; error = |y - y_ref| / max(|y_ref|, outcome floor).", "",
         f"- Config hash `{config_hash(cfg)[:16]}...`",
         "- Reference solution: Radau, rtol 1e-10, atol 1e-12.",
         f"- **Acceptance rule:** every outcome error <= {ACCEPT_REL:g} (10% of the smallest neutral band tested, 1%) "
         "and the censoring status agrees for every recovery outcome.", ""]

    csv_rows = [("case", "method", "rtol", "max_err", "worst_outcome", "acceptable", "wall_s", "nfev")]
    prod_ok = {}
    for label, cond, proto in cases:
        mpc = mp if cond is None else cond.mp
        base = b0 if cond is None else cond.baseline
        p = make_protocol(proto)
        ref = run_flat(mpc, dv, base, b0, p, SolverSettings(method="Radau", rtol=1e-10, atol=1e-12))
        chk = run_flat(mpc, dv, base, b0, p, SolverSettings(method="Radau", rtol=1e-12, atol=1e-14))
        self_c = compare_flat(ref["flat"], chk["flat"])
        L.append(f"## {label}")
        L.append("")
        L.append(f"Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error {self_c['max_err']:.2e} "
                 f"(worst: {self_c['worst_outcome']}), censoring mismatches: {self_c['censor_mismatch'] or 'none'}.")
        L.append("")
        L.append("| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |")
        L.append("|---|---|---|---|---|---|---|")
        for rtol in ladder:
            r = run_flat(mpc, dv, base, b0, p, solver_for("Radau", rtol))
            c = compare_flat(r["flat"], ref["flat"])
            L.append(f"| Radau | {rtol:g} | {c['max_err']:.2e} | {c['worst_outcome']} | {'yes' if c['acceptable'] else '**no**'} | "
                     f"{r['wall']:.2f} | {r['nfev']} |")
            csv_rows.append((label, "Radau", rtol, c["max_err"], c["worst_outcome"], c["acceptable"], r["wall"], r["nfev"]))
            prod_ok.setdefault(rtol, []).append(c["acceptable"])
        for method, rtol in (("LSODA", 1e-8), ("LSODA", 1e-10), ("BDF", 1e-9), ("DOP853", 1e-8), ("DOP853", 1e-10)):
            try:
                r = run_flat(mpc, dv, base, b0, p, solver_for(method, rtol))
                c = compare_flat(r["flat"], ref["flat"])
                L.append(f"| {method} | {rtol:g} | {c['max_err']:.2e} | {c['worst_outcome']} | {'yes' if c['acceptable'] else '**no**'} | "
                         f"{r['wall']:.2f} | {r['nfev']} |")
                csv_rows.append((label, method, rtol, c["max_err"], c["worst_outcome"], c["acceptable"], r["wall"], r["nfev"]))
            except Exception as e:  # report, never hide
                L.append(f"| {method} | {rtol:g} | error: {type(e).__name__}: {e} | | | | |")
        L.append("")
        print(f"[{time.time() - T0:6.1f}s] {label} done", flush=True)

    # stiffness diagnostics
    from neuroadapt_model.equilibria import find_equilibria, make_f
    f = make_f(mp, dv, cal.N1, cal.N2)
    L.append("## Stiffness diagnostics")
    L.append("")
    es = eigen_summary(numerical_jacobian(f, np.array(cal.x0)))
    L.append(f"- Baseline Jacobian eigenvalue range: {es['min_real']:.4g} to {es['max_real']:.4g}; stiffness ratio {es['stiffness_ratio']:.0f}.")
    res = find_equilibria(mp, dv, cal.N1, cal.N2, n_starts=50, seed=0, extra_starts=[np.array(cal.x0)] +
                          [np.array(e) for e in []])
    for e in res["equilibria"]:
        if e.n_unstable == 0 and e.x[10] > 1:
            ev = eigen_summary(numerical_jacobian(f, e.x))
            L.append(f"- High-stress equilibrium: eigenvalue range {ev['min_real']:.4g} to {ev['max_real']:.4g}; ratio {ev['stiffness_ratio']:.0f}.")
    L.append("- The ratio is ~10^3, mildly stiff: implicit methods (Radau, LSODA, BDF) are the default; explicit DOP853 is "
             "usable here because the stiffness is moderate, and its RHS-evaluation counts are shown above for comparison.")
    L.append("")

    # production tolerance decision
    L.append("## Production tolerance decision")
    L.append("")
    ok_by = {rt: all(v) for rt, v in prod_ok.items()}
    passing = sorted([rt for rt, ok in ok_by.items() if ok], reverse=True)
    for rt in sorted(ok_by, reverse=True):
        L.append(f"- Radau rtol {rt:g}: acceptable in {sum(prod_ok[rt])}/{len(prod_ok[rt])} cases")
    if passing:
        L.append("")
        L.append(f"Coarsest tolerance acceptable in ALL cases: **rtol = {passing[0]:g}** (atol = 1e-2 * rtol). "
                 "A margin is advisable; the recommended production setting is one decade tighter "
                 f"(rtol = {passing[0] / 10:g}) pending review.")
    else:
        L.append("")
        L.append("**No tested tolerance met the acceptance rule in every case; reported for review.**")
    (ROOT / "experiments").mkdir(exist_ok=True)
    (ROOT / "experiments" / "convergence_report.md").write_text("\n".join(L) + "\n")
    with open(ROOT / "experiments" / "convergence_results.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_rows)
    print(f"[{time.time() - T0:6.1f}s] done", flush=True)


if __name__ == "__main__":
    main()

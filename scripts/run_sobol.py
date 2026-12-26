"""Decision 4 (conditional): Sobol feasibility in the TRANSFORMED admissible space.

    python scripts/run_sobol.py [--workers N] [--n-mc 10000] [--quick]

Step 1  10,000 plain Monte Carlo unit rows -> documented transformation of C_S and f_conv (see sobol.py).
        Reports every draw class and reason (nothing is discarded silently), marginals of f_conv and C_S against the
        registered ranges, induced dependence (Spearman), and the non-quiescent fraction.
Step 2  Saltelli designs (N = 64 and the independent N = 32 convergence design; calc_second_order = False) are MAPPED (no ODE
        evaluation) and the invalid fraction / number of complete Saltelli blocks is reported.
Step 3  Pre-specified rule: if the invalid fraction is <= 2 %, impute with column medians (flagged) and compute indices;
        if it is > 2 %, report the limitation and do NOT run the Sobol analysis (no forcing, no imputation).

Indices, if computed, are sensitivity WITHIN THE TRANSFORMED ADMISSIBLE SPACE, not across the original registered ranges.
Exploratory model; no biological claim.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.registry import specs  # noqa: E402
from neuroadapt_model.sobol import (C_HI, C_LO_MIN, F_HI, F_LO, problem_names, salib_problem, sobol_sample,  # noqa: E402
                                    worker_map)

INVALID_MAX = 0.02
SEED_MC, SEED_S64, SEED_S32 = 20261224, 64064, 32032
DEP_F = ("k_E", "eps_M", "k_Ad", "s_M", "K_12", "nu", "r7", "k_X7", "k_Cy", "k_off", "q_M")
DEP_C = ("r7", "k_X7", "k_Cy", "k_off", "q_M", "k_C", "K_c", "K_12", "s_M", "nu")
LABELS = ("valid_quiescent", "valid_non_quiescent", "rejected_empty_interval_C_S", "rejected_empty_interval_f",
          "rejected_params", "rejected_calibration")
L = []


def w(s=""):
    L.append(s)


def run_map(U, workers):
    jobs = [{"idx": i, "u": list(map(float, row))} for i, row in enumerate(U)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(worker_map, jobs, chunksize=64))
    return sorted(res, key=lambda r: r["idx"])


def q(a, ps=(0, 5, 25, 50, 75, 95, 100)):
    a = np.asarray(a, float)
    return [float(np.percentile(a, p)) for p in ps]


def saltelli_blocks(labels, D):
    """Saltelli (calc_second_order=False) rows come in blocks of D + 2 sharing one base sample; a block is usable only if all rows are valid."""
    k = D + 2
    lab = np.array([lb.startswith("valid") for lb in labels])
    nb = len(lab) // k
    return nb, int(sum(lab[i * k:(i + 1) * k].all() for i in range(nb)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--n-mc", type=int, default=10000)
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    if args.quick:
        args.n_mc = 400
    T0 = time.time()
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    names = problem_names()
    D = len(names)
    reg = {s.name: s for s in specs()}

    # ------------------------------------------------------------------ Step 1: plain MC
    U = np.random.default_rng(SEED_MC).random((args.n_mc, D))
    R = run_map(U, args.workers)
    cnt = Counter(r["label"] for r in R)
    assert sum(cnt.values()) == args.n_mc
    n_inv = sum(v for k, v in cnt.items() if not k.startswith("valid"))
    frac_inv = n_inv / args.n_mc
    print(f"[{time.time() - T0:.0f}s] MC mapped: {dict(cnt)}", flush=True)

    valid = [r for r in R if r["label"].startswith("valid")]
    fcv = np.array([r["f_conv"] for r in valid])
    csv_ = np.array([r["C_S"] for r in valid])
    xi = np.array([r["xi"] for r in valid])
    cy0 = np.array([r["Cy0"] for r in valid])
    nq = np.array([r["label"] == "valid_non_quiescent" for r in valid])

    def dep(target, keys):
        out = []
        for k in keys:
            x = np.array([r["base"][k] for r in valid])
            rho, p = spearmanr(x, target)
            out.append((k, float(rho), float(p)))
        return out

    dep_f = dep(fcv, DEP_F)
    dep_C = dep(csv_, DEP_C)
    # which inputs drive invalidity (descriptive): Spearman of each base parameter with the invalid indicator, all draws
    inv_ind = np.array([0.0 if r["label"].startswith("valid") else 1.0 for r in R])
    cs_ind = np.array([1.0 if r["label"] == "rejected_empty_interval_C_S" else 0.0 for r in R])
    f_ind = np.array([1.0 if r["label"] == "rejected_empty_interval_f" else 0.0 for r in R])
    base_keys = [k for k in R[0]["base"]]
    drv = []
    for k in base_keys:
        x = np.array([r["base"][k] for r in R])
        drv.append((k, float(spearmanr(x, cs_ind)[0]), float(spearmanr(x, f_ind)[0])))
    drv_cs = sorted(drv, key=lambda t: -abs(t[1]))[:8]
    drv_f = sorted(drv, key=lambda t: -abs(t[2]))[:8]
    # Cy0 > 2 relation to quiescence: Mr0 of C_S-rejected draws
    mr_rej = np.array([r["Mr0"] for r in R if r["label"] == "rejected_empty_interval_C_S" and r["Mr0"] is not None])
    cy_rej = [float(r["reasons"][0].split("=")[1].split(" ")[0]) for r in R if r["label"] == "rejected_empty_interval_C_S"]
    fmax_rej = [r["f_max"] for r in R if r["label"] == "rejected_empty_interval_f"]

    # ------------------------------------------------------------------ Step 2: Saltelli designs (mapping only)
    prob = salib_problem(names)
    sal = {}
    for N, seed in ((64, SEED_S64), (32, SEED_S32)):
        X = sobol_sample(prob, N, seed)
        RS = run_map(X, args.workers)
        c = Counter(r["label"] for r in RS)
        ni = sum(v for k, v in c.items() if not k.startswith("valid"))
        nb, nb_ok = saltelli_blocks([r["label"] for r in RS], D)
        sal[N] = {"rows": len(RS), "counts": dict(c), "invalid": ni, "invalid_frac": ni / len(RS), "blocks": nb, "complete_blocks": nb_ok}
        print(f"[{time.time() - T0:.0f}s] Saltelli N={N}: {sal[N]}", flush=True)
    sobol_run = all(v["invalid_frac"] <= INVALID_MAX for v in sal.values()) and frac_inv <= INVALID_MAX

    # ------------------------------------------------------------------ outputs
    out_dir = ROOT / "experiments"
    with open(out_dir / "sobol_mc_draws.csv", "w", newline="") as fh:
        cw = csv.writer(fh)
        cw.writerow(["idx", "label", "reasons", "f_max", "C_lo", "Mr0", "f_conv", "C_S", "xi", "Cy0"])
        for r in R:
            cw.writerow([r["idx"], r["label"], ";".join(r["reasons"]), r["f_max"], r["C_lo"], r["Mr0"], r["f_conv"], r["C_S"], r["xi"], r["Cy0"]])
    summary = {"config_hash": config_hash(cfg), "n_mc": args.n_mc, "seed_mc": SEED_MC, "D": D, "counts": dict(cnt),
               "invalid_frac": frac_inv, "threshold": INVALID_MAX, "saltelli": {str(k): v for k, v in sal.items()},
               "sobol_indices_computed": sobol_run,
               "dependence_f_conv": dep_f, "dependence_C_S": dep_C,
               "xi_max": float(xi.max()) if len(xi) else None, "min_C_S_minus_Cy0": float((csv_ - cy0).min()) if len(xi) else None}
    (out_dir / "sobol_feasibility.json").write_text(json.dumps(summary, indent=2))

    rf, rc = reg["f_conv"].sample_range, reg["C_S"].sample_range
    pct = lambda n: f"{n} ({100 * n / args.n_mc:.1f}%)"
    w("# Sobol analysis in the transformed admissible space (Decision 4): feasibility report")
    w("")
    w(f"Config hash `{config_hash(cfg)[:16]}...`. Equations and defaults unchanged. Exploratory model; no biological claim.")
    w("")
    w("**Interpretation (mandatory).** Any index produced by this design is a sensitivity WITHIN THE TRANSFORMED ADMISSIBLE SPACE "
      "defined below. It is not a sensitivity across the original registered ranges, because C_S and f_conv are drawn conditionally on "
      "other parameters, which changes their marginals and induces dependence. The Reference is a mathematical reference condition, "
      "not a biologically established typical neural system.")
    w("")
    w("## 1. Transformation")
    w("")
    w(f"- `f_conv = {F_LO} + u_f (f_max - {F_LO})`, `f_max = min({F_HI}, k_E (1 + eps_M Mp0) / k_Ad)`; guarantees xi = f_conv k_Ad / [k_E (1 + eps_M Mp0)] <= 1.")
    w(f"- `C_S = C_lo + u_C ({C_HI} - C_lo)`, `C_lo = max({C_LO_MIN}, Cy0)`; guarantees C_S >= Cy0 (so S0 = 0).")
    w("- `u_f`, `u_C` ~ U[0,1] independent; Mp0, Cy0 come from the calibration of the OTHER sampled parameters (neither depends on C_S or f_conv). "
      "All other parameters keep their registered ranges and scales.")
    w("- Empty interval (f_max < 0.2, or Cy0 > 2): the draw is INVALID and recorded with its reason.")
    w("")
    w(f"## 2. Plain Monte Carlo ({args.n_mc} unit rows, seed {SEED_MC}, D = {D})")
    w("")
    w("| class | count |")
    w("|---|---|")
    for lb in LABELS:
        w(f"| {lb} | {pct(cnt.get(lb, 0))} |")
    w(f"| **total** | {sum(cnt.values())} |")
    w("")
    w(f"Invalid fraction: **{100 * frac_inv:.1f}%** (pre-specified threshold {100 * INVALID_MAX:.0f}%).")
    if cy_rej:
        w(f"- `rejected_empty_interval_C_S`: Cy0 > 2 (Cy0 median {np.median(cy_rej):.3g}, range {min(cy_rej):.3g}-{max(cy_rej):.3g}); "
          f"baseline Mr0 of these draws: median {np.median(mr_rej):.3g}.")
    if fmax_rej:
        w(f"- `rejected_empty_interval_f`: f_max < 0.2 (f_max median {np.median(fmax_rej):.3g}, min {min(fmax_rej):.3g}).")
    w("- Largest |Spearman| of base parameters with the C_S-rejection indicator: "
      + ", ".join(f"{k} {a:+.2f}" for k, a, _ in drv_cs) + ".")
    w("- Largest |Spearman| with the f-rejection indicator: " + ", ".join(f"{k} {b:+.2f}" for k, _, b in drv_f) + ".")
    w("")
    w(f"Among valid draws: non-quiescent {int(nq.sum())} / {len(valid)} ({100 * nq.mean():.1f}%); these stay in and are flagged.")
    w(f"Constraint checks over valid draws: max xi = {xi.max():.6f} (<= 1), min(C_S - Cy0) = {(csv_ - cy0).min():.3g} (>= 0).")
    w("")
    w("## 3. Marginals of the transformed parameters (valid draws) vs registered ranges")
    w("")
    w("| parameter | registered range | min | 5% | 25% | median | 75% | 95% | max |")
    w("|---|---|---|---|---|---|---|---|---|")
    for nm, a, rr in (("f_conv", fcv, rf), ("C_S", csv_, rc)):
        w(f"| {nm} | {rr[0]}-{rr[1]} (uniform: median {(rr[0] + rr[1]) / 2:.3g}) | " + " | ".join(f"{v:.3g}" for v in q(a)) + " |")
    w("")
    w("## 4. Induced dependence (Spearman, valid draws)")
    w("")
    w("| f_conv vs | rho | | C_S vs | rho |")
    w("|---|---|---|---|---|")
    for i in range(max(len(dep_f), len(dep_C))):
        a = dep_f[i] if i < len(dep_f) else ("", np.nan, np.nan)
        b = dep_C[i] if i < len(dep_C) else None
        w(f"| {a[0]} | {a[1]:+.3f} | | " + (f"{b[0]} | {b[1]:+.3f} |" if b else " | |"))
    w("")
    w(f"Under independent sampling these would be ~0 (approximate 95% null band |rho| < {2 / np.sqrt(len(valid)):.3f} at n = {len(valid)}). "
      "Values outside the band are dependence induced by the transformation (and, for C_S, by conditioning on validity).")
    w("")
    w("## 5. Saltelli designs (mapped only; no ODE evaluation)")
    w("")
    w(f"Saltelli with calc_second_order = False uses N (D + 2) rows in N blocks of D + 2 = {D + 2} rows; one invalid row makes its block unusable.")
    w("")
    w("| N | seed | rows | invalid | invalid % | complete blocks / N |")
    w("|---|---|---|---|---|---|")
    for N, seed in ((64, SEED_S64), (32, SEED_S32)):
        s = sal[N]
        w(f"| {N} | {seed} | {s['rows']} | {s['invalid']} | {100 * s['invalid_frac']:.1f}% | {s['complete_blocks']} / {s['blocks']} |")
    w("")
    w("## 6. Decision under the pre-specified rule")
    w("")
    if sobol_run:
        w("Invalid fraction <= 2 %: the Sobol run may proceed with flagged median imputation (not executed by this feasibility script).")
    else:
        w(f"The invalid fraction ({100 * frac_inv:.1f}% in plain MC) exceeds the 2 % threshold, so imputation is not permitted and most "
          "Saltelli blocks are incomplete. **The Sobol run was not performed.** No indices are reported; no draws were imputed, dropped or "
          "re-sampled to force the analysis.")
        w("")
        w("Limitation: after reparameterizing C_S and f_conv, the remaining source of invalidity is the calibrated baseline itself: a large "
          "share of draws calibrate to Cy0 > 2 (above the registered upper bound of C_S), and a smaller share have k_E (1 + eps_M Mp0) / k_Ad "
          "< 0.2. Neither can be fixed within the authorized transformation. Options requiring a separate decision: (a) Sobol restricted to "
          "the valid sub-region via a further transformation of the parameters that set Cy0 (not authorized); (b) a quiescent/valid-only "
          "analysis with a different estimator for dependent inputs (e.g. Shapley effects or a given-data method); (c) keeping the existing "
          "PRCC results as the global screen.")
    w("")
    w(f"Outputs: `experiments/sobol_feasibility.json`, `experiments/sobol_mc_draws.csv`. Runtime {time.time() - T0:.0f} s.")
    (out_dir / ("sobol_report_quick.md" if args.quick else "sobol_report.md")).write_text("\n".join(L) + "\n")
    print(f"[{time.time() - T0:.0f}s] done; sobol_run={sobol_run}", flush=True)


if __name__ == "__main__":
    main()

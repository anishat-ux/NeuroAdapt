"""Part 1: the baseline. Frozen Reference, primary protocol A-secondary.

Writes `baseline.json`: outcomes, classifications, trajectory hashes, numerical settings, the exact classification criteria,
parity with the app, determinism, and the numerical noise floor (how much each output moves when the SOLVER METHOD,
TOLERANCES or ANALYSIS GRID change, with no parameter change at all).

Run:  .venv/bin/python research/threshold_identifiability/01_baseline.py
"""
import dataclasses
import json
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import scipy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tia_common as T  # noqa: E402

HERE = T.HERE
SOLVER_VARIANTS = [("Radau", 1e-6, 1e-8), ("Radau", 1e-8, 1e-10), ("Radau", 1e-10, 1e-12), ("BDF", 1e-8, 1e-10),
                   ("LSODA", 1e-8, 1e-10), ("DOP853", 1e-8, 1e-10)]
FATE_VARIANTS = [dict(tol=1e-2), dict(tol=1e-3), dict(tol=1e-4), dict(T=2000.0), dict(T=8000.0),
                 dict(rtol=1e-10, atol=1e-12), dict(method="BDF")]
GRID_VARIANTS = [(0.05, 0.005), (0.1, 0.01), (0.02, 0.002)]


def solver_job(v):
    m, r, a = v
    import time
    t0 = time.perf_counter()
    c = T.case({}, solver=T.make_solver(m, r, a))
    return {"method": m, "rtol": r, "atol": a, "wall_s": time.perf_counter() - t0, "fate": c["fate"] if c["ok"] else "invalid",
            "label": T.label(c), "hash_exact": c.get("hash_exact"), "hash_rounded": c.get("hash_rounded"), "metrics": T.metrics(c)}


def grid_job(g):
    an = dataclasses.replace(T.AN, grid_dt=g[0], peak_dt=g[1])
    c = T.case({}, analysis=an)
    return {"grid_dt": g[0], "peak_dt": g[1], "label": T.label(c), "metrics": T.metrics(c)}


def fate_job(kw):
    c = T.case({}, light=True, fate_kw=kw)
    return {"fate_settings": kw, "fate": c["fate"], "fate_time_h": c["fate_time_h"]}


def main() -> None:
    ref = T.case({})
    ref2 = T.case({})
    app = T.eb.run(T.eb.RunRequest.from_named(T.PRIMARY))
    rec = json.loads((T.ROOT / "experiments" / "reproducibility_hashes.json").read_text())["runs"]["Experiment_A_secondary"]
    git = lambda *a: subprocess.run(["git", *a], cwd=T.ROOT, capture_output=True, text=True).stdout.strip()  # noqa: E731
    m0 = T.metrics(ref)
    solver_rows = T.pmap(solver_job, SOLVER_VARIANTS, workers=6)
    grid_rows = T.pmap(grid_job, GRID_VARIANTS, workers=3)
    fate_rows = T.pmap(fate_job, FATE_VARIANTS, workers=6)

    # numerical noise floor: relative change of each key output across solver and grid variants (no parameter change)
    noise = {}
    for k in T.KEYS:
        devs = []
        for r in solver_rows + grid_rows:
            v, v0 = r["metrics"].get(k), m0[k]
            if v is not None and v0 is not None:
                devs.append(abs(v - v0) / max(abs(v0), T.FLOORS[k]))
        noise[k] = max(devs) if devs else None

    doc = {
        "purpose": "Baseline for the threshold and identifiability analysis (frozen Reference, primary protocol A-secondary).",
        "environment": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                        "git_commit": git("rev-parse", "HEAD"), "git_uncommitted_files": len(git("status", "--porcelain", "--untracked-files=no").splitlines())},
        "reference": {"config_file": "configs/reference.yaml", "config_hash": T.ENG.config_hash,
                      "config_hash_equals_frozen": T.ENG.config_hash == T.eb.FROZEN_CONFIG_HASH,
                      "frozen_file_checks": T.eb.frozen_status(), "engine_version": T.ENG.engine_version,
                      "adjustable_parameter_values": T.REF, "bounds": {p: list(b) for p, b in T.BOUNDS.items()},
                      "M_bias": 0.0},
        "protocol": {"name": T.PRIMARY, **T.eb.protocol_by_key(T.PRIMARY).values, "lead_in_h": ref["t_L"] - 96.25 + 0.0 if False else None,
                     "t_last_pulse_end_h": ref["t_L"], "t_end_h": ref["t_end"]},
        "numerical_settings": {"solver": dataclasses.asdict(T.DEFAULT_SOLVER), "analysis": {k: v for k, v in dataclasses.asdict(T.AN).items()},
                               "fate_classifier": {"integrator": "Radau", "rtol": 1e-8, "atol": 1e-10, "horizon_h": 4000.0,
                                                   "band_scaled_distance": 1e-3, "note": "hard-coded inside neuroadapt_model.equilibria.classify_end"},
                               "baseline_solver_tol": 1e-10},
        "classification_criteria": {
            "fate (what the no-input system does from the final state at t_end)":
                "classify_end integrates the no-input equations from the state at the end of the 336 h recovery period, for up to 4000 h, stopping "
                "when the scaled distance max_i |x_i - base_i| / max(|base_i|, 1e-3) to the run's OWN resting baseline falls to <= 1e-3. "
                "'recovered' = it reaches that band (or already is in it); 'persistent' = it instead settles onto a different, linearly stable "
                "equilibrium (root of the no-input equations with all eigenvalues stable); 'unsettled' = neither within the horizon.",
            "recovery time (within the observation window)":
                "For each of G, S, U, W1, W2, Mr, Cy: tolerance = max(0.05 x peak excursion of that variable, its absolute floor); the variable is recovered "
                "at the first time after the last pulse from which it stays inside |x - base| <= tolerance for a 24 h confirmation window. Overall "
                "recovery time = the latest per-variable time. 'censored' when no variable-wise 24 h window exists before t_end (336 h after the last "
                "pulse); 'unperturbed' when the excursion is below its floor. A censored time is never zero.",
            "combined label used in the tables":
                "'recovered' = fate recovered AND recovery time observed; 'recovered (slow)' = fate recovered but recovery time censored in the window; "
                "'persistent'; 'unsettled'; 'invalid' = no stable low-stress resting baseline exists for that parameter set (the model cannot be run)."},
        "reference_run": {"label": T.label(ref), "fate": ref["fate"], "fate_time_h": ref["fate_time_h"], "recovery_status": T.recovery_status(ref),
                          "overall_recovery": ref["recovery"]["overall"], "per_variable_recovery": ref["recovery"]["per_variable"],
                          "key_outputs": m0, "engine_outcomes": ref["outcomes"], "resting_baseline": ref["baseline"],
                          "hash_exact": ref["hash_exact"], "hash_rounded": ref["hash_rounded"], "n_pulses": 4},
        "reproducibility": {
            "recorded_hash_exact": rec["hash_exact"], "recorded_hash_rounded": rec["hash_rounded"],
            "this_run_equals_recorded_exact": ref["hash_exact"] == rec["hash_exact"],
            "this_run_equals_recorded_rounded": ref["hash_rounded"] == rec["hash_rounded"],
            "two_identical_runs_have_identical_hash": ref["hash_exact"] == ref2["hash_exact"],
            "analysis_helper_equals_app_hash": ref["hash_exact"] == app.record["trajectory_hash_exact"],
            "fate_mirror_equals_engine_classifier": T.fate_label(T.ENG.mp, T.ENG.cal.derived, T.ENG.cal.baseline(), np.array(T.ENG.cal.baseline().x))["label"] == "recovered"},
        "solver_variants": solver_rows, "analysis_grid_variants": grid_rows, "fate_classifier_variants": fate_rows,
        "numerical_noise_floor_relative": noise,
        "noise_floor_note": "Largest relative change of each output across the solver and analysis-grid variants above, with the parameters unchanged "
                            "(relative to max(|Reference value|, the output's floor)). A parameter effect smaller than this is not distinguishable from "
                            "numerical noise.",
    }
    (HERE / "baseline.json").write_text(json.dumps(doc, indent=2, default=str) + "\n")
    print("baseline.json written.", "label:", doc["reference_run"]["label"], "| hash==recorded:", doc["reproducibility"]["this_run_equals_recorded_exact"])
    print("noise floor (max relative change):", {k: (None if v is None else float(f"{v:.2e}")) for k, v in noise.items()})
    print("solver variants:", [(r["method"], r["rtol"], r["label"], round(r["wall_s"], 1)) for r in solver_rows])
    print("fate variants:", [(r["fate_settings"], r["fate"]) for r in fate_rows])


if __name__ == "__main__":
    main()

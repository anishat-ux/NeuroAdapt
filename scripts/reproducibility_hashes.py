"""Reproducibility record for the FROZEN Reference configuration.

    python scripts/reproducibility_hashes.py

Writes experiments/reproducibility_hashes.json and .md: config hash, derived constants, library
versions, and output hashes (exact float64 bytes, and a rounded portable hash) for the key
Reference runs under the default production solver. Exact hashes reproduce only on the same
library versions; the rounded hash is the portable check used by the tests.
"""

from __future__ import annotations

import json
import platform
import sys
from pathlib import Path

import numpy as np
import scipy
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.params import SolverSettings, make_protocol  # noqa: E402
from neuroadapt_model.protocol import single_input_protocol  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402


def main():
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp = cfg.model
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    pdoc = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    runs = {
        "Reference_single_input_n1_T168": make_protocol({"n": 1, "T_rec": 168.0}),
        "Reference_two_pulse_n2_T336": make_protocol({"n": 2, "T_rec": 336.0}),
        "Reference_five_pulse_persistent_state (Experiment B)": make_protocol({"n": 5, "T_rec": 168.0}),
    }
    if pdoc.get("Experiment_A"):
        runs["Experiment_A"] = make_protocol(pdoc["Experiment_A"])
    if pdoc.get("Experiment_A_secondary"):
        runs["Experiment_A_secondary"] = make_protocol({k: v for k, v in pdoc["Experiment_A_secondary"].items() if k != "note"})
    solver = SolverSettings()
    rec = {
        "config_file": "configs/reference.yaml", "config_hash": config_hash(cfg),
        "solver": {"method": solver.method, "rtol": solver.rtol, "atol": solver.atol},
        "derived_constants": {k: getattr(dv, k) for k in ("s_G", "a_0", "a_Ad0", "xi", "theta1", "theta2", "a2a_m0_ref", "c0_ref")},
        "reference_baseline": {"Mr0": cal.Mr0, "Cy0": cal.Cy0, "Mp0": cal.Mp0, "N1": cal.N1, "N2": cal.N2},
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                     "pyyaml": yaml.__version__, "platform": platform.platform()},
        "runs": {},
    }
    for name, p in runs.items():
        tr = simulate(mp, dv, b0, p, solver)
        # run twice to demonstrate bit-for-bit reproducibility within one machine
        tr2 = simulate(mp, dv, b0, p, solver)
        rec["runs"][name] = {"protocol": {"n": p.n, "A": p.A, "T_int": p.T_int, "tau_p": p.tau_p, "T_rec": p.T_rec},
                             "hash_exact": tr.hash_exact(), "hash_rounded": tr.hash_rounded(),
                             "repeat_identical": tr.hash_exact() == tr2.hash_exact(), "n_nodes": int(tr.t.size)}
    (ROOT / "experiments" / "reproducibility_hashes.json").write_text(json.dumps(rec, indent=2))
    L = ["# Reproducibility hashes (frozen Reference configuration)", "",
         f"- Config `configs/reference.yaml` hash: `{rec['config_hash']}`",
         f"- Solver: {solver.method}, rtol {solver.rtol:g}, atol {solver.atol:g}",
         f"- Versions: " + ", ".join(f"{k} {v}" for k, v in rec["versions"].items() if k != "platform"), "",
         "| Run | exact hash (sha256, first 16) | rounded hash (first 16) | repeated run identical |", "|---|---|---|---|"]
    for k, v in rec["runs"].items():
        L.append(f"| {k} | `{v['hash_exact'][:16]}` | `{v['hash_rounded'][:16]}` | {v['repeat_identical']} |")
    L += ["", "Exact hashes cover the float64 bytes of the node times and states and only reproduce on the same library "
          "versions; the rounded hash (states resampled on a fixed grid, rounded to 9 decimals) is the portable check."]
    (ROOT / "experiments" / "reproducibility_hashes.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

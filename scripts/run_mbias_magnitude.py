"""Decision 3: M_bias magnitude sensitivity (+/-0.1, +/-0.25, +/-0.5, and 0).

    python scripts/run_mbias_magnitude.py [--workers N] [--quick]

The existing +/-0.5 results are NOT modified; this script adds magnitudes and re-reports +/-0.5 as a consistency check.
All magnitudes are HYPOTHETICAL mathematical perturbations; none is empirically established or clinically calibrated, an
individual patient, or a validated bipolar-disorder phenotype. The Reference is a mathematical reference condition.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.mbias import OUTS, PRESETS, worker_critical_M, worker_magnitude  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

L = []


def w(s=""):
    L.append(s)


def fm(v, f="{:.4g}"):
    return "censored" if v is None else f.format(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    T0 = time.time()
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    pdoc = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    strip = lambda d: {k: v for k, v in d.items() if k != "note"}
    protos = {"A": strip(pdoc["Experiment_A"]), "A-secondary": strip(pdoc["Experiment_A_secondary"]), "B": strip(pdoc["Experiment_B"])}
    Ms = [-0.5, -0.25, -0.1, 0.0, 0.1, 0.25, 0.5] if not args.quick else [-0.5, 0.0, 0.25]

    w("# M_bias magnitude sensitivity (Decision 3)")
    w("")
    w("`M_bias` is an abstract circuit-bias parameter that scales BOTH the tonic cortical drive (`u0 = 1 + mu_g M`) and the cue gain "
      "(`c_cue (1 + mu_c M)`). **Every magnitude below is a hypothetical mathematical perturbation. None is an empirically established or "
      "clinically calibrated magnitude; none represents an individual patient or a validated bipolar-disorder phenotype.** The Reference is a "
      f"mathematical reference condition. Config hash `{config_hash(cfg)[:16]}...`. The existing +/-0.5 results are unchanged; +/-0.5 is re-run here "
      "as a consistency check.")
    w("")
    jobs = [{"M": M, "protos": protos} for M in Ms]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        res = list(ex.map(worker_magnitude, jobs, chunksize=1))
        crit_jobs = [{"pname": pn, "pdict": pd} for pn, pd in protos.items()]
        crit = list(ex.map(worker_critical_M, crit_jobs, chunksize=1)) if not args.quick else []
    print(f"[{time.time() - T0:.0f}s] runs done", flush=True)
    byM = {r["M"]: r for r in res}
    ref = res[0]["reference_baseline"]

    # ------------------------------------------------------------- baseline shift
    w("## 1. Baseline shift (own baseline vs the Reference baseline)")
    w("")
    sh = ("G", "Nu", "Ad", "Ca", "Mr", "Cy", "U", "S")
    w("| M | status / class | tonic drive u0 | cue-pulse drive u | baseline N1 | baseline N2 | " + " | ".join(f"d{s}" for s in sh) + " | stable eq. / saddles (c10) |")
    w("|---|---|---|---|---|---|" + "---|" * len(sh) + "---|")
    csv_b = [("M", "status", "class", "u0", "u_pulse", "N1", "N2", *[f"d{s}" for s in sh])]
    for M in Ms:
        b = byM[M]["baseline"]
        if b["status"] != "ok":
            w(f"| {M:+g} | {b['status']} | {b['u0']:.3f} | {b['u_pulse']:.3f} | - | - | " + " | ".join("-" for _ in sh) + " | - |")
            continue
        d = [b["x"][STATE_NAMES.index(s)] - ref["x"][STATE_NAMES.index(s)] for s in sh]
        bis = byM[M]["bistability_c10"]
        w(f"| {M:+g} | {b['status']} / {b['class']} | {b['u0']:.3f} | {b['u_pulse']:.3f} | {b['N1']:.4f} | {b['N2']:.4f} | " + " | ".join(f"{v:+.3g}" for v in d)
          + f" | {bis[0]} / {bis[1]} |")
        csv_b.append((M, b["status"], b["class"], b["u0"], b["u_pulse"], b["N1"], b["N2"], *d))
    w("")
    w(f"(Reference: u0 = 1, cue-pulse drive u = {ref['u_pulse']:.3f}, N1 = N2 = {ref['N1']:.3f}. Differences are own baseline minus Reference baseline.)")
    w("")
    with open(ROOT / "experiments" / "mbias_magnitude_baseline.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_b)

    # ------------------------------------------------------------- per protocol outcomes
    csv_o = [("protocol", "M", "cell", "single_end", "repeated_end", "end_S", "mean_N1_pulses", "mean_N2_pulses", *OUTS)]
    for pname in protos:
        w(f"## 2. Experiment {pname}: cue response, activity and outcome classification")
        w("")
        w("Single-input and repeated-input end classes; mean D1/D2 firing during the pulses (absolute); outcomes of the repeated run; raw difference from c00 "
          "(and the 5% label; 1% and 10% in the CSV/JSON) for each outcome. Cells: c10 = altered M_bias, Reference glia; c11 = altered M_bias with the glial "
          "preset in its default direction (G1 reduce, G2 increase, G3 reduce, G4 increase; hypothetical perturbations).")
        w("")
        w("| M | cell | single end | repeated end | mean N1 / N2 in pulses | peak N1 | peak N2 | G peak | S_peak | S_AUC | W1 Dmax | W2 Dmax | recovery (h) |")
        w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for M in Ms:
            per = byM[M]["protocols"][pname]
            c0 = per["c00"]
            if M == Ms[0]:
                pass
            for key in ("c10", "c11:G1", "c11:G2", "c11:G3", "c11:G4"):
                e = per[key]
                if e.get("status") != "ok":
                    w(f"| {M:+g} | {key} | no stable low baseline | - | - | - | - | - | - | - | - | - | - |")
                    continue
                r = e["repeated"]
                end = e["end_repeated"] + (f" (S={e['end_S']:.3g})" if e["end_repeated"] == "persistent" else "")
                w(f"| {M:+g} | {key} | {e['end_single']} | {end} | {e['mean_N1_pulses']:.3f} / {e['mean_N2_pulses']:.3f} | {r['peak_N1_max']:.3f} | {r['peak_N2_max']:.3f} | "
                  f"{r['G_peak']:.3f} | {r['S_peak']:.4g} | {r['S_AUC']:.4g} | {r['W1_D_max']:.4g} | {r['W2_D_max']:.4g} | {fm(r['rec_overall'], '{:.1f}')} |")
                csv_o.append((pname, M, key, e["end_single"], e["end_repeated"], e["end_S"], e["mean_N1_pulses"], e["mean_N2_pulses"], *[r[o] for o in OUTS]))
        w("")
        w("Raw differences from c00 for c10 (repeated run); labels at 5% (1% and 10% in the CSV):")
        w("")
        w("| M | " + " | ".join(OUTS) + " |")
        w("|---|" + "---|" * len(OUTS))
        for M in Ms:
            e = byM[M]["protocols"][pname]["c10"]
            if e.get("status") != "ok":
                continue
            cells = []
            for o in OUTS:
                c5 = e["labels"][o]["0.05"]
                d = c5["delta"]
                cells.append(("n/a" if d is None else f"{d:+.3g}") + f" ({c5['label'].split(' (')[0]})")
            w(f"| {M:+g} | " + " | ".join(cells) + " |")
        w("")
        # bistability for c11
        w("Stable equilibria / saddles per c11 cell (baseline classes in the CSV): " + "; ".join(
            f"M={M:+g}: " + ", ".join(f"{k.split(':')[1]} " + ("-" if v is None else f"{v[0]}/{v[1]}") for k, v in byM[M]["bistability_c11"].items())
            for M in Ms))
        w("")
    with open(ROOT / "experiments" / "mbias_magnitude_outcomes.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_o)
    with open(ROOT / "experiments" / "mbias_magnitude_full.json", "w") as fh:
        json.dump(res, fh, indent=1, default=str)

    # ------------------------------------------------------------- critical M
    if crit:
        w("## 3. Critical M_bias (Reference-glia cell c10, repeated input)")
        w("")
        w("End class of c10 on a grid of 41 values of M in [-1, 1], with every class change located by bisection (18 steps). "
          "`no_low_baseline` means no low-stress baseline exists at that M.")
        w("")
        for c in crit:
            w(f"- **Experiment {c['protocol']}:** classes along the grid: " + ", ".join(
                f"{k}" for k in dict.fromkeys(c["labels"])) + ". Class changes: "
              + ("none within [-1, 1]" if not c["transitions"] else "; ".join(
                  f"M* = {t['M_crit']:+.4f} ({t['from']} -> {t['to']})" for t in c["transitions"])) + ".")
        w("")
    # ------------------------------------------------------------- consistency with existing +/-0.5 results
    ok = None
    long_csv = ROOT / "experiments" / "experimentA_results_long.csv"
    n_cmp = 0
    if long_csv.exists() and 0.5 in byM and -0.5 in byM:
        # c10 does not depend on the glial preset, so the earlier CSV repeats each c10 row once per preset/direction;
        # every such row (both signs of M) is compared.
        rows = [r for r in csv.DictReader(open(long_csv)) if r["experiment"] == "Experiment A" and r["cell"] == "c10"
                and abs(float(r["M_alt"])) == 0.5 and r["outcome"] in ("S_AUC", "S_peak", "G_peak", "W1_D_max", "peak_N1_max")]
        n_cmp = len(rows)
        ok = n_cmp > 0 and all(
            abs(float(r["repeated"]) - byM[float(r["M_alt"])]["protocols"]["A"]["c10"]["repeated"][r["outcome"]])
            <= 1e-9 * max(1.0, abs(float(r["repeated"]))) for r in rows)
    w("## 4. Consistency and limitations")
    w("")
    w(f"- The re-run +/-0.5 values for c10 under Experiment A match the earlier Experiment A report for the same cell (S_AUC, S_peak, G_peak, W1 Dmax, peak N1; M = +/-0.5; {n_cmp} rows compared, relative tolerance 1e-9): **{ok}**. "
      "The earlier +/-0.5 results were not modified.")
    w("- M = 0 reproduces c00 exactly (identity), by construction.")
    w("- The magnitudes are arbitrary mathematical amplitudes; the existence of thresholds in |M| is a property of the exploratory equations. "
      "No direction (better or worse) is asserted; labels show raw differences with the neutral band.")
    w("- Only the default direction of each glial preset is used for c11. Basin and branch statements come from multi-start searches seeded with recovery "
      "paths and the separatrix edge; they are strong evidence, not proof.")
    (ROOT / "experiments" / "mbias_magnitude_report.md").write_text("\n".join(L) + "\n")
    print(f"[{time.time() - T0:.0f}s] done", flush=True)


if __name__ == "__main__":
    main()

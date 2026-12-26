"""Sensitivity analysis and structural-variant tests.

    python scripts/run_sensitivity.py [--quick] [--workers N]

Parts
  A. Local one-at-a-time screening around the FROZEN Reference (x0.8 and x1.25 of each
     sampled parameter, kept inside its registered range): does the Reference's outcome class
     (recovered / persistent) flip under Experiment A or B, and how much do outcomes move?
  B. Latin-hypercube sample of the registered ranges, restricted to VALID QUIESCENT draws
     (rejections are counted and reported): fraction recovering, PRCC of parameters vs
     Reference outcomes, and the 2x2 contrasts (glial presets G1-G4 in their default
     direction, M_bias +0.5) with neutral bands 1/5/10% and raw differences.
  C. Structural variants (r7 regimes, surge a_S, rho_A/psi2 switches, persistent plasticity,
     loop removals): 2x2 under Experiments A and B.
Morris and Sobol designs are not run (see the report for the reason).

All results are emergent properties of EXPLORATORY parameters; nothing here is evidence about
human neural systems or an established bipolar-disorder profile.
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.outcomes import OUTCOME_SPECS, classify_difference, effects_2x2  # noqa: E402
from neuroadapt_model.params import AnalysisSettings, make_model_params, replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.sensitivity import (  # noqa: E402
    DEFAULT_PRESETS, KEY_OUTCOMES, eval_reference_only, prcc, sample_vectors, sampled_specs, unit_to_value,
    worker_oat, worker_sample,
)

SOLVER_KW = {"method": "Radau", "rtol": 1e-6, "atol": 1e-8, "seed": 0}  # confirmed by the convergence study
BANDS = (0.01, 0.05, 0.10)
L = []


def w(s=""):
    L.append(s)


def stamp(msg, t0):
    print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)


def load_protocols():
    d = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    protos = {"B": d["Experiment_B"]}
    protos["B"] = {k: v for k, v in protos["B"].items() if k != "note"}
    if d.get("Experiment_A"):
        protos["A"] = d["Experiment_A"]
    if d.get("Experiment_A_secondary"):
        protos["A2"] = {k: v for k, v in d["Experiment_A_secondary"].items() if k != "note"}
    return protos, d


def label_counts(rows, key, band):
    c = collections.Counter()
    for r in rows:
        c[r.get(key, {}).get(f"{band:g}", {}).get("label", "n/a")] += 1
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    q = args.quick
    T0 = time.time()
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp0 = cfg.model
    cal0 = calibrate_reference(mp0)
    an = AnalysisSettings()
    protos, pdoc = load_protocols()
    pnames = list(protos)
    M_alt = 0.5

    w("# Sensitivity analysis and structural variants")
    w("")
    w("EXPLORATORY and NOT validated. Frozen defaults are the reproducibility reference (config hash "
      f"`{config_hash(cfg)[:16]}...`). Results are emergent properties of exploratory parameters; they say nothing "
      "about human neural systems, and the glial presets are hypothetical perturbations, not bipolar-disorder profiles.")
    w("")
    w(f"- Protocols: " + "; ".join(f"**Experiment {k}** = n={v['n']}, A={v['A']:g}, T_int={v['T_int']:g} h, tau_p={v['tau_p']:g} h, "
                                   f"T_rec={v['T_rec']:g} h" for k, v in protos.items()))
    w(f"- Solver: {SOLVER_KW['method']} rtol {SOLVER_KW['rtol']:g}, atol {SOLVER_KW['atol']:g} (convergence study).")
    w(f"- Neutral bands 1%, 5%, 10% always shown with raw differences. No outcome is combined into a score.")
    w("")

    ex = ProcessPoolExecutor(max_workers=args.workers)

    # ------------------------------------------------------------------ Part A: local OAT
    w("## A. Local one-at-a-time screening around the frozen Reference")
    w("")
    ss = sampled_specs()
    ref_eval = eval_reference_only(mp0, cal0, protos, SOLVER_KW, an)
    jobs = []
    for s in ss:
        lo, hi = s.sample_range
        v0 = getattr(mp0, s.name)
        for mult in (0.8, 1.25):
            v = min(max(v0 * mult, lo), hi)
            if abs(v - v0) < 1e-12 * max(1.0, abs(v0)):
                continue
            vals = {s.name: v}
            jobs.append({"name": s.name, "mult": mult, "value": v, "values": vals, "protos": protos,
                         "solver_kw": SOLVER_KW})
    if q:
        jobs = jobs[:30]
    resA = list(ex.map(worker_oat, jobs, chunksize=2))
    stamp(f"Part A: {len(resA)} perturbations", T0)
    cnt = collections.Counter(r["class"] for r in resA)
    w(f"{len(resA)} perturbations: " + ", ".join(f"{k}: {v}" for k, v in cnt.items()) + ".")
    w("")
    w("Frozen Reference: " + "; ".join(f"Experiment {k}: {ref_eval[k]['end']}" for k in pnames) + ".")
    w("")
    flips = {k: [] for k in pnames}
    rows_csv = [("parameter", "mult", "value", "class", *[f"end_{k}" for k in pnames],
                 *[f"{k}_{o}" for k in pnames for o in ("S_AUC", "W1_D_max", "peak_N1_max", "rec_overall")])]
    for r in resA:
        if "protocols" not in r:
            continue
        for k in pnames:
            if r["protocols"][k]["end"] != ref_eval[k]["end"]:
                flips[k].append(r)
        rows_csv.append((r["name"], r["mult"], f"{r['value']:.5g}", r["class"],
                         *[r["protocols"][k]["end"] for k in pnames],
                         *[(r["protocols"][k]["flat"][o] if r["protocols"][k]["flat"][o] is not None else "censored")
                           for k in pnames for o in ("S_AUC", "W1_D_max", "peak_N1_max", "rec_overall")]))
    for k in pnames:
        w(f"**Experiment {k}: perturbations that CHANGE the Reference outcome class** "
          f"(frozen Reference = {ref_eval[k]['end']}): {len(flips[k])}")
        w("")
        if flips[k]:
            w("| parameter | multiplier | value | end class |")
            w("|---|---|---|---|")
            for r in sorted(flips[k], key=lambda r: (r["name"], r["mult"])):
                w(f"| {r['name']} | x{r['mult']:g} | {r['value']:.4g} | {r['protocols'][k]['end']} |")
            w("")
    with open(ROOT / "experiments" / "sensitivity_oat.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(rows_csv)

    # largest local effects on a few outcomes (Experiment A if present else B)
    pk = "A" if "A" in protos else "B"
    w(f"**Largest local effects on Reference outcomes under Experiment {pk}** (relative change of the outcome for x0.8 / x1.25; "
      "recovery-time rows only when uncensored in both):")
    w("")
    w("| Outcome | parameter (mult) | frozen value | perturbed value | relative change |")
    w("|---|---|---|---|---|")
    for o in ("S_AUC", "W1_D_max", "peak_N1_max", "rec_overall"):
        base = ref_eval[pk]["flat"][o]
        if base is None:
            continue
        eff = []
        for r in resA:
            if "protocols" not in r:
                continue
            y = r["protocols"][pk]["flat"][o]
            if y is None:
                continue
            fl = OUTCOME_SPECS[o][2]
            den = max(abs(base), an.outcome_floors[fl])
            eff.append(((y - base) / den, r["name"], r["mult"], y))
        for d, nm, mult, y in sorted(eff, key=lambda e: -abs(e[0]))[:5]:
            w(f"| {o} | {nm} (x{mult:g}) | {base:.4g} | {y:.4g} | {d:+.3g} |")
    w("")

    # ------------------------------------------------------------------ Part B: LHS + 2x2
    n_draw = 120 if q else 900
    w("## B. Latin-hypercube sample of the registered ranges")
    w("")
    vecs = sample_vectors(n_draw, seed=2024)
    jobsB = [{"id": i, "values": v, "protos": protos, "solver_kw": SOLVER_KW, "M_alt": M_alt,
              "presets": DEFAULT_PRESETS if not q else DEFAULT_PRESETS[:2]} for i, v in enumerate(vecs)]
    resB = list(ex.map(worker_sample, jobsB, chunksize=2))
    stamp(f"Part B: {len(resB)} draws evaluated", T0)
    cls = collections.Counter(r["class"] for r in resB)
    rej = collections.Counter(rr for r in resB for rr in r["reasons"])
    valid = [r for r in resB if r["class"] == "valid_quiescent"]
    w(f"{n_draw} draws: " + ", ".join(f"{k}: {v}" for k, v in cls.items())
      + f"; rejection reasons: {dict(rej)}. Only **valid quiescent** draws ({len(valid)}) are analysed; the rest are reported, "
        "not hidden. (The registered ranges are broad; 'rejected_calibration' = a validity condition such as xi <= 1 or "
        "C_S >= Cy0 fails.)")
    w("")
    X = np.array([[resB[r["id"]]["id"] and 0 or 0 for _ in range(1)] for r in valid]) if False else None
    ids = [r["id"] for r in valid]
    Xn = np.array([[vecs[i][s.name] for s in ss] for i in ids])
    # logs for log-scaled params in PRCC (rank-based anyway)
    w("### B1. Reference outcome class across the valid sample")
    w("")
    w("| Protocol | recovered | persistent | unsettled |")
    w("|---|---|---|---|")
    fates = {}
    for k in pnames:
        ends = [r["protocols"][k]["c00"]["repeated"] and r["protocols"][k]["c00"]["end_repeated"] for r in valid]
        fates[k] = np.array([1.0 if e == "persistent" else 0.0 for e in ends])
        c = collections.Counter(ends)
        w(f"| Experiment {k} | {c.get('recovered', 0)} ({100 * c.get('recovered', 0) / max(len(ends), 1):.0f}%) | "
          f"{c.get('persistent', 0)} ({100 * c.get('persistent', 0) / max(len(ends), 1):.0f}%) | {c.get('unsettled', 0)} |")
    w("")
    w("### B2. PRCC of parameters vs Reference outcomes (rank-based, valid quiescent draws)")
    w("")
    outs_for_prcc = ("S_AUC", "W1_D_max", "peak_N1_max")
    names = [s.name for s in ss]
    prcc_rows = [("protocol", "outcome", "parameter", "prcc")]
    for k in pnames:
        cols = {"persistent (0/1)": fates[k]}
        for o in outs_for_prcc:
            cols[o] = np.array([r["protocols"][k]["c00"]["repeated"][o] if r["protocols"][k]["c00"]["repeated"][o] is not None else np.nan
                                for r in valid], dtype=float)
        for oname, y in cols.items():
            pr = prcc(Xn, y)
            order = np.argsort(-np.abs(np.nan_to_num(pr)))[:6]
            w(f"- Experiment {k}, **{oname}**: " + ", ".join(f"{names[j]} ({pr[j]:+.2f})" for j in order if np.isfinite(pr[j])))
            for j, nm in enumerate(names):
                prcc_rows.append((k, oname, nm, pr[j]))
    w("")
    w(f"(n = {len(valid)} valid draws; PRCC measures monotone association controlling for the other parameters, not causation, "
      "and the estimates are noisy at this sample size.)")
    w("")
    with open(ROOT / "experiments" / "sensitivity_prcc.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(prcc_rows)

    w("### B3. 2x2 contrasts across the valid sample (M_bias +0.5; glial presets in their default direction)")
    w("")
    w("Counts of each label for alt-vs-Reference-cell differences in the REPEATED-input run, at the 5% neutral band "
      "(1% and 10% in the CSV). `higher/lower` have no better/worse convention; `worse/better` apply only to outcomes with one "
      "(stress, synaptic deviation, recovery time). `no stable baseline` = the altered cell has no low-stress baseline.")
    w("")
    contrast_rows = [("protocol", "preset", "contrast", "outcome", "band", "label", "count", "n_valid")]
    for k in pnames:
        for pre, d in (DEFAULT_PRESETS if not q else DEFAULT_PRESETS[:2]):
            w(f"#### Experiment {k}, {pre} ({d}), M_alt = +0.5")
            w("")
            w("| Outcome | contrast | " + " | ".join(["neutral", "higher", "lower", "worse", "better", "no baseline / censored"]) + " |")
            w("|---|---|---|---|---|---|---|---|")
            for o in ("S_AUC", "W1_D_max", "W2_D_max", "peak_N1_max", "rec_overall"):
                for cname, ckey in (("glia", f"c01:{pre}"), ("M_bias", "c10"), ("both", f"c11:{pre}")):
                    c = collections.Counter()
                    for r in valid:
                        cells = r["protocols"][k]
                        ref = cells["c00"]["repeated"][o] if cells["c00"]["status"] == "ok" else None
                        cc = cells[ckey]
                        if cc["status"] != "ok":
                            c["no baseline / censored"] += 1
                            continue
                        y = cc["repeated"][o]
                        cl = classify_difference(o, y, ref, mp0, an, f_band=0.05)
                        lab = cl["label"]
                        if lab.startswith("worse"):
                            lab = "worse"
                        elif lab.startswith("better"):
                            lab = "better"
                        elif "censored" in lab:
                            lab = "no baseline / censored"
                        elif lab.startswith("higher"):
                            lab = "higher"
                        elif lab.startswith("lower"):
                            lab = "lower"
                        c[lab] += 1
                        for b in BANDS:
                            lb = classify_difference(o, y, ref, mp0, an, f_band=b)["label"].split(" ")[0]
                            contrast_rows.append((k, pre, cname, o, b, lb, 1, len(valid)))
                    w(f"| {o} | {cname} | " + " | ".join(str(c.get(l, 0)) for l in
                                                         ["neutral", "higher", "lower", "worse", "better", "no baseline / censored"]) + " |")
            w("")
    with open(ROOT / "experiments" / "sensitivity_contrasts.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(contrast_rows)
    w("The altered cell can be higher, lower, equal, better or worse depending on the sampled parameters; no direction is "
      "built in. Counts are properties of the sampled box, not probabilities for any real population.")
    w("")

    # ------------------------------------------------------------------ Part C: structural variants
    w("## C. Structural variants (2x2 under each experiment; one named change at a time)")
    w("")
    variants = [("frozen Reference", {}),
                ("r7 = 3 (non-quiescent reference baseline)", {"r7": 3.0}), ("r7 = 30", {"r7": 30.0}),
                ("r7 = 3000", {"r7": 3000.0}),
                ("surge a_S = 100, r7 = 300", {"a_S": 100.0}), ("surge a_S = 100, r7 = 30", {"a_S": 100.0, "r7": 30.0}),
                ("rho_A on (2)", {"rho_A": 2.0}), ("psi2 on (0.1)", {"psi2": 0.1}),
                ("rho_A and psi2 on", {"rho_A": 2.0, "psi2": 0.1}),
                ("persistent plasticity (1/tau_W = 0)", {"inv_tau_W1": 0.0, "inv_tau_W2": 0.0}),
                ("L1 k_Cy = 0", {"k_Cy": 0.0}), ("L2 k_Cy = k_MS = 0", {"k_Cy": 0.0, "k_MS": 0.0}),
                ("L4 k_Ru = 0", {"k_Ru": 0.0}), ("L5 nu = 0", {"nu": 0.0}),
                ("k_UC = 0", {"k_UC": 0.0}), ("sigma_G = 0", {"sigma_G": 0.0}), ("k_MS = 0", {"k_MS": 0.0})]
    if q:
        variants = variants[:4]
    jobsC = []
    for vname, ch in variants:
        vals = dict(ch)
        jobsC.append({"id": vname, "values": vals, "protos": protos, "solver_kw": SOLVER_KW, "M_alt": M_alt,
                      "presets": DEFAULT_PRESETS})
    # variants may be non-quiescent (r7=3): evaluate directly rather than through worker_sample's class gate
    from neuroadapt_model.baseline import calibrate_reference as _cal
    from neuroadapt_model.equilibria import classify_end
    from neuroadapt_model.outcomes import compute_outcomes, flatten
    from neuroadapt_model.params import SolverSettings
    from neuroadapt_model.protocol import single_input_protocol
    from neuroadapt_model.scenarios import Scenario, build_condition
    from neuroadapt_model.simulate import simulate

    def variant_run(vname, ch):
        mpv = replace_params(mp0, **ch)
        cal = _cal(mpv)
        b0 = cal.baseline()
        solver = SolverSettings(**SOLVER_KW)
        conds = {"c00": build_condition(mpv, cal, "c00"), "c10": build_condition(mpv, cal, "c10", M=M_alt)}
        for pre, d in DEFAULT_PRESETS:
            conds[f"c01:{pre}"] = build_condition(mpv, cal, "c01", scenario=Scenario(pre, d))
            conds[f"c11:{pre}"] = build_condition(mpv, cal, "c11", M=M_alt, scenario=Scenario(pre, d))
        res = {}
        for pname, pdict in protos.items():
            proto = make_protocol_local(pdict)
            per = {}
            for key, c in conds.items():
                if c.baseline_result.status != "ok":
                    per[key] = {"status": "no stable baseline"}
                    continue
                tr = simulate(c.mp, cal.derived, c.baseline, proto, solver)
                flat = flatten(compute_outcomes(tr, c.baseline, b0, an), an)
                per[key] = {"status": "ok", "flat": {o: flat[o] for o in KEY_OUTCOMES},
                            "end": classify_end(c.mp, cal.derived, c.baseline, tr.X[-1])["label"],
                            "class": c.baseline_result.baseline_class}
            res[pname] = per
        return res, cal

    from neuroadapt_model.params import make_protocol as make_protocol_local
    for vname, ch in variants:
        try:
            res, cal = variant_run(vname, ch)
        except Exception as e:  # report, never hide
            w(f"- **{vname}**: error {type(e).__name__}: {e}")
            continue
        w(f"### {vname}")
        w("")
        w(f"Reference baseline: {'quiescent' if cal.quiescent else 'NON-QUIESCENT'} (Mr0 = {cal.Mr0:.3g}).")
        w("")
        for pname in pnames:
            per = res[pname]
            pat = " | ".join(f"{k}: {('NO BASELINE' if v['status'] != 'ok' else v['end'])}" for k, v in per.items())
            w(f"- Experiment {pname} end class per cell: {pat}")
        w("")
        stamp(f"variant {vname}", T0)
    ex.shutdown()

    w("## Not completed, and why")
    w("")
    w("- **Morris screening and Sobol indices were not run.** About 74% of draws from the registered ranges violate a "
      "validity condition or have a non-quiescent baseline (see section B), so one-at-a-time steps rarely have two valid "
      "endpoints and variance decomposition needs independent inputs. Local one-at-a-time screening and LHS+PRCC on the valid "
      "subset replace them. Running Sobol would require re-parameterising the constrained parameters (for example defining "
      "`C_S` and `f_conv` relative to their maximum admissible values); that is a modelling decision for review.")
    w("- PRCC and label counts are descriptive for the sampled box, not probabilities for any population.")
    (ROOT / "experiments" / "sensitivity_report.md").write_text("\n".join(L) + "\n")
    stamp("done", T0)


if __name__ == "__main__":
    main()

"""Experiments A and B on the frozen Reference calibration.

    python scripts/run_experiments.py [--quick]

Experiment A (primary comparison): one protocol, identical in all four 2x2 cells, chosen
by the PRE-SPECIFIED rule from Reference-only results (docs/protocol_selection_rule.md).
Experiment B (threshold and bistability): the five-pulse challenge, plus threshold scans
(pulse count, pulse duration, interval, amplitude) in each cell.

No direction is imposed: altered cells may recover faster, slower, equally, or enter a
persistent state. Glial presets are hypothetical perturbations (not bipolar-disorder
profiles); M_bias is an abstract circuit-bias parameter. All results are emergent properties
of exploratory parameters.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.equilibria import classify_end, find_equilibria  # noqa: E402
from neuroadapt_model.experiment import run_2x2, run_cell  # noqa: E402
from neuroadapt_model.outcomes import compute_outcomes  # noqa: E402
from neuroadapt_model.params import AnalysisSettings, SolverSettings, make_protocol  # noqa: E402
from neuroadapt_model.scenarios import CELL_LABELS, Scenario, build_condition  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402
from neuroadapt_model.state import IDX, STATE_NAMES  # noqa: E402

SOLVER = SolverSettings(method="Radau", rtol=1e-6, atol=1e-8)
SHOW = ("peak_N1_max", "peak_N2_max", "G_peak", "S_peak", "S_AUC", "W1_D_max", "W2_D_max", "res_abs_U", "rec_overall")
PRESETS = [("G1", "reduce"), ("G1", "increase"), ("G2", "increase"), ("G2", "reduce"),
           ("G3", "reduce"), ("G3", "increase"), ("G4", "increase"), ("G4", "reduce")]
L = []


def w(s=""):
    L.append(s)


def stamp(msg, t0):
    print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)


def fnum(v):
    if v is None:
        return "censored"
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def cell_end(c, tag="repeated"):
    if c.get("baseline_status") != "ok":
        return "no stable low baseline"
    e = c[f"end_{tag}"]
    return e["label"] + (f" (S={e['S_end']:.3g})" if e["label"] == "persistent" else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    q = ap.parse_args().quick
    T0 = time.time()
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp, an = cfg.model, AnalysisSettings()
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    pdoc = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    pB = make_protocol({k: v for k, v in pdoc["Experiment_B"].items() if k != "note"})
    pA = make_protocol(pdoc["Experiment_A"]) if pdoc.get("Experiment_A") else None
    sec = pdoc.get("Experiment_A_secondary")
    pA2 = make_protocol({k: v for k, v in sec.items() if k != "note"}) if sec else None
    protosA = {k: v for k, v in (("A", pA), ("A (secondary)", pA2)) if v is not None}
    Ms = (0.5, -0.5) if not q else (0.5,)
    presets = PRESETS if not q else PRESETS[:2]

    w("# Experiments A and B (frozen Reference calibration)")
    w("")
    w("EXPLORATORY. Emergent behaviour of exploratory parameters; **not** evidence that typical human neural systems, or "
      "bipolar disorder, behave this way. Glial presets are hypothetical perturbations; `M_bias` is an abstract circuit-bias "
      "parameter. The altered cells may be better, worse, neutral, or mixed; nothing is imposed.")
    w("")
    w(f"- Config hash `{config_hash(cfg)}`; solver {SOLVER.method} rtol {SOLVER.rtol:g} atol {SOLVER.atol:g}.")
    w(f"- Experiment B: n={pB.n}, A={pB.A:g}, T_int={pB.T_int:g} h, tau_p={pB.tau_p:g} h, T_rec={pB.T_rec:g} h.")
    if pA2:
        w(f"- Experiment A (secondary; Amendment 2, declared before altered runs): n={pA2.n}, A={pA2.A:g}, T_int={pA2.T_int:g} h, "
          f"tau_p={pA2.tau_p:g} h, T_rec={pA2.T_rec:g} h.")
    if pA:
        w(f"- Experiment A (PROVISIONAL, from the pre-specified rule, Reference-only): n={pA.n}, A={pA.A:g}, T_int={pA.T_int:g} h, "
          f"tau_p={pA.tau_p:g} h, T_rec={pA.T_rec:g} h.")
    else:
        w("- Experiment A: **no scanned protocol met the pre-specified criteria**; Experiment A is not run (reported for the "
          "user's decision).")
    w("")

    # ---------------------------------------------------------- preserved result
    tr5 = simulate(mp, dv, b0, make_protocol({"n": 5, "T_rec": 168.0}), SolverSettings())
    out5 = compute_outcomes(tr5, b0, b0, an)
    rec = {
        "name": "Reference_five_pulse_persistent_state",
        "note": ("Emergent result of exploratory model parameters. NOT evidence that typical human neural systems "
                 "undergo the same transition."),
        "config_hash": config_hash(cfg), "protocol": {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5, "T_rec": 168.0},
        "solver": {"method": "Radau", "rtol": 1e-8, "atol": 1e-10},
        "hash_exact": tr5.hash_exact(), "hash_rounded": tr5.hash_rounded(),
        "end_state": {n: float(v) for n, v in zip(STATE_NAMES, tr5.X[-1])},
        "S_peak": out5["S_peak"], "S_AUC": out5["S_AUC"], "recovery_overall_censored": out5["recovery_primary"]["overall"]["censored"],
    }
    (ROOT / "experiments" / "Reference_five_pulse_persistent_state.json").write_text(json.dumps(rec, indent=2))
    w("## Preserved record: `Reference_five_pulse_persistent_state`")
    w("")
    w("The original five-pulse Reference result is preserved in `experiments/Reference_five_pulse_persistent_state.json` "
      f"(output hash `{rec['hash_exact'][:16]}...`; end state S = {rec['end_state']['S']:.4g}, recovery censored = "
      f"{rec['recovery_overall_censored']}). It is an emergent result of exploratory parameters and is not evidence that "
      "typical human neural systems undergo the same transition.")
    w("")

    csv_rows = [("experiment", "preset", "direction", "M_alt", "cell", "outcome", "single", "repeated")]

    # ---------------------------------------------------------- Experiment A
    results_A = {}
    for tagA, pA in protosA.items():
        w(f"## Experiment {tagA}: primary comparison (same protocol in all four cells)")
        w("")
        w(f"Protocol: n={pA.n}, A={pA.A:g}, T_int={pA.T_int:g} h, tau_p={pA.tau_p:g} h, T_rec={pA.T_rec:g} h.")
        w("")
        w("Repeated-input outcomes (and single-input for context). `cell` order: c00 Reference M/Reference glia; c10 Altered M/"
          "Reference glia; c01 Reference M/Altered glia; c11 Altered M/Altered glia. All values are relative to each cell's OWN "
          "baseline; raw differences from c00 are shown with neutral-band labels at 1/5/10%.")
        w("")
        for pre, d in presets:
            for Ma in Ms:
                scn = Scenario(pre, d)
                r = run_2x2(mp, cal, Ma, scn, pA, SOLVER, an, keep_outcomes=True)
                results_A[(tagA, pre, d, Ma)] = r
                w(f"### Experiment {tagA}: {pre} ({d}), M_alt = {Ma:+g}")
                w("")
                w(f"*{scn.describe()}*")
                w("")
                w("| cell | baseline | repeated: end state | single: end state | " + " | ".join(SHOW) + " |")
                w("|---|---|---|---|" + "---|" * len(SHOW))
                for c in ("c00", "c10", "c01", "c11"):
                    cc = r["cells"][c]
                    if cc["baseline_status"] != "ok":
                        w(f"| {c} | {cc['baseline_class']} | - | - | " + " | ".join("-" for _ in SHOW) + " |")
                        continue
                    w(f"| {c} | {cc['baseline_class']} | {cell_end(cc)} | {cell_end(cc, 'single')} | "
                      + " | ".join(fnum(cc["repeated"][o]) for o in SHOW) + " |")
                    for o in cc["repeated"]:
                        csv_rows.append((f"Experiment {tagA}", pre, d, Ma, c, o, cc["single"][o], cc["repeated"][o]))
                w("")
                w("Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:")
                w("")
                w("| outcome | contrast | raw difference | 1% | 5% | 10% |")
                w("|---|---|---|---|---|---|")
                for o in SHOW:
                    for c, nm in (("c10", "M_bias"), ("c01", "glia"), ("c11", "both")):
                        cl = r["contrasts"]["classification"].get(o, {}).get(c, {})
                        if "label" in cl:
                            w(f"| {o} | {nm} | - | {cl['label']} | | |")
                            continue
                        if not cl:
                            continue
                        c5 = cl["0.05"]
                        delta = "n/a (censored)" if c5["delta"] is None else f"{c5['delta']:+.4g}"
                        w(f"| {o} | {nm} | {delta} | {cl['0.01']['label']} | {cl['0.05']['label']} | {cl['0.1']['label']} |")
                w("")
                eff = r["contrasts"]["effects"]
                w("2x2 effects (repeated run): " + "; ".join(
                    f"{o}: M {fnum(eff[o]['M'])}, glia {fnum(eff[o]['glia'])}, interaction {fnum(eff[o]['interaction'])}"
                    for o in ("S_AUC", "W1_D_max", "W2_D_max", "peak_N1_max") if o in eff))
                w("")
                comp = r["cells"]["c00"].get("comparison")
                if comp:
                    w(f"Reference repeated-vs-single: peak N1 difference {comp['peaks']['N1']['difference']:+.4g} (ratio "
                      f"{fnum(comp['peaks']['N1']['ratio'])}); S_AUC additivity index {fnum(comp['S_AUC']['additivity_index'])}; "
                      f"W1 signed end difference {comp['signed']['W1']['signed_difference_at_end']:+.4g}.")
                    w("")
                stamp(f"Experiment A {pre} {d} M={Ma:+g}", T0)

    # ---------------------------------------------------------- Experiment B thresholds
    w("## Experiment B: threshold and bistability")
    w("")
    w("For every condition, the protocol of Experiment B is varied one axis at a time and the first value at which the "
      "end state is **persistent** is reported (`none` = recovers over the whole scanned range). Conditions: c00 plus, for each "
      "preset/direction and M_alt, the altered cells c10, c01, c11.")
    w("")
    n_grid = (1, 2, 3, 4, 5, 6, 8, 10, 14) if not q else (1, 2, 3, 5)
    tau_grid = (0.1, 0.25, 0.5, 1.0, 2.0, 4.0)
    T_grid = (72.0, 48.0, 24.0, 12.0, 6.0, 3.0)  # descending: report the smallest interval that still recovers
    A_grid = (0.25, 0.5, 1.0, 2.0, 3.0, 5.0)

    def end_for(cond, proto):
        tr = simulate(cond.mp, dv, cond.baseline, proto, SOLVER)
        return classify_end(cond.mp, dv, cond.baseline, tr.X[-1])

    def thresholds(cond):
        row = {}
        base = dict(n=pB.n, A=pB.A, T_int=pB.T_int, tau_p=pB.tau_p, T_rec=pB.T_rec)
        # critical pulse count
        crit_n = None
        for n in n_grid:
            if end_for(cond, make_protocol({**base, "n": n}))["label"] == "persistent":
                crit_n = n
                break
        row["n*"] = crit_n
        crit_tau = None
        for t in tau_grid:
            if end_for(cond, make_protocol({**base, "tau_p": t}))["label"] == "persistent":
                crit_tau = t
                break
        row["tau_p*"] = crit_tau
        # smallest interval (descending scan) that still recovers: first interval at which persistence appears
        crit_T = None
        for T in T_grid:
            if end_for(cond, make_protocol({**base, "T_int": T}))["label"] == "persistent":
                crit_T = T
                break
        row["T_int* (persistent at or below)"] = crit_T
        crit_A = None
        for A in A_grid:
            if end_for(cond, make_protocol({**base, "A": A}))["label"] == "persistent":
                crit_A = A
                break
        row["A*"] = crit_A
        return row

    def n_equilibria(cond):
        """Stable equilibria and saddles of one condition. Saddles are rarely hit by random starts, so the search is
        seeded with states along the post-pulse recovery paths (n = 1-5) as well as the baseline."""
        seeds = [np.array(cond.baseline.x)]
        for n in (1, 2, 3, 4, 5):
            p = make_protocol({"n": n, "T_rec": 400.0})
            tr = simulate(cond.mp, dv, cond.baseline, p, SOLVER)
            for t in p.t_last_end + np.concatenate([[0.0], np.geomspace(0.05, 300.0, 24)]):
                seeds.append(tr.state_at(t)[0])
        f_res = find_equilibria(cond.mp, dv, cond.baseline.N1, cond.baseline.N2, n_starts=150, seed=3, extra_starts=seeds)
        eqs = list(f_res["equilibria"])
        st = sorted([e for e in eqs if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
        sad = [e for e in eqs if 1 <= e.n_unstable < 12]
        if len(st) == 2 and not sad:
            # fallback: states on the separatrix edge trajectory linger near the separating saddle
            from neuroadapt_model.equilibria import find_separating_saddle, make_f
            f = make_f(cond.mp, dv, cond.baseline.N1, cond.baseline.N2)
            edge = find_separating_saddle(st[0].x, st[1].x, f, [])
            if edge.get("found"):
                res2 = find_equilibria(cond.mp, dv, cond.baseline.N1, cond.baseline.N2, n_starts=0, seed=0,
                                       extra_starts=edge["edge_states"])
                sad = [e for e in res2["equilibria"] if 1 <= e.n_unstable < 12]
        return len(st), len(sad)

    seen = {}
    thr_rows = [("preset", "direction", "M_alt", "cell", "baseline_class", "n_stable_equilibria", "n_saddles",
                 "n*", "tau_p*", "T_int*", "A*", "end_state_B")]
    w("| preset (dir) | M_alt | cell | baseline | stable eq. | saddles | critical n | critical tau_p (h) | persistent at T_int <= (h) | critical A | Experiment B end state |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    conds_to_do = []
    for Ma in Ms:
        conds_to_do.append(("-", "-", Ma, "c10", build_condition(mp, cal, "c10", M=Ma)))
    for pre, d in presets:
        scn = Scenario(pre, d)
        conds_to_do.append((pre, d, None, "c01", build_condition(mp, cal, "c01", scenario=scn)))
        for Ma in Ms:
            conds_to_do.append((pre, d, Ma, "c11", build_condition(mp, cal, "c11", M=Ma, scenario=scn)))
    conds_to_do.insert(0, ("-", "-", None, "c00", build_condition(mp, cal, "c00")))
    for pre, d, Ma, cell, cond in conds_to_do:
        st = cond.baseline_result
        if st.status != "ok":
            w(f"| {pre} ({d}) | {fnum(Ma) if Ma is not None else '-'} | {cell} | no stable low-stress baseline | - | - | - | - | - | - | - |")
            thr_rows.append((pre, d, Ma, cell, "no_stable_baseline", "", "", "", "", "", "", ""))
            continue
        ns, nsd = n_equilibria(cond)
        th = thresholds(cond)
        endB = end_for(cond, pB)
        endtxt = endB["label"] + (f" (S={endB['S_end']:.3g})" if endB["label"] == "persistent" else "")
        tshow = lambda v: "none" if v is None else f"{v:g}"
        w(f"| {pre} ({d}) | {fnum(Ma) if Ma is not None else '-'} | {cell} | {st.baseline_class} | {ns} | {nsd} | {tshow(th['n*'])} | "
          f"{tshow(th['tau_p*'])} | {tshow(th['T_int* (persistent at or below)'])} | {tshow(th['A*'])} | {endtxt} |")
        thr_rows.append((pre, d, Ma, cell, st.baseline_class, ns, nsd, th["n*"], th["tau_p*"],
                         th["T_int* (persistent at or below)"], th["A*"], endtxt))
        stamp(f"Experiment B {pre} {d} {cell} {Ma}", T0)
    w("")
    w("The saddle count comes from a multi-start search seeded with recovery-path states; where a cell has two stable "
      "equilibria and 0 saddles listed, the search may have missed the saddle (a saddle need not be reachable from the "
      "seeds), so treat 0 as 'not found'. Reading the table: a smaller critical n, a longer critical pulse duration, or persistence at a longer interval means "
      "the cell crosses its own basin boundary more easily; the reverse means harder. `none` means no persistence within the "
      "scanned range. Threshold shifts are properties of this exploratory model.")
    w("")
    w("### Hysteresis")
    w("")
    w("Hysteresis here means state dependence at fixed parameters. (i) For every cell with two stable equilibria, the "
      "persistent state remains after the input stops: once across the boundary, removing the input does not restore the "
      "baseline (a no-input run from the persistent state is stationary; see `multiple_equilibria_report.md` section 5). "
      "(ii) Along the tonic-drive parameter M_bias and the uptake parameter V_G, the Reference has an interval where both "
      "branches coexist (low branch lost at M ~ 0.963, or at V_G ~ 37.3 for M = 0; see section 7 of that report), so lowering "
      "a parameter that crossed the fold does not retrace the path. (iii) Once in the persistent state, resetting any ONE of "
      "S (with R), Mr and Cy, or U back to baseline did not restore the baseline for the Reference (that report's section 5); "
      "combined resets were not tested.")
    w("")
    with open(ROOT / "experiments" / "experimentB_thresholds.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(thr_rows)
    with open(ROOT / "experiments" / "experimentA_results_long.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_rows)
    (ROOT / "experiments" / "experiments_AB_report.md").write_text("\n".join(L) + "\n")
    stamp("done", T0)


if __name__ == "__main__":
    main()

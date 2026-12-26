"""Decision 2: dopamine mechanistic audit (no equation or default is changed).

    python scripts/run_dopamine_audit.py [--workers N] [--quick]

Outputs: experiments/dopamine_audit.md and audit_*.csv. Exploratory; the Reference is a mathematical
reference condition, not a biologically established typical neural system.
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

from neuroadapt_model.audit import (  # noqa: E402
    ABLATIONS, decompose_over_pulses, make_variant, pathway_integrals, plasticity_summary, worker_variant,
)
from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.params import SolverSettings, make_protocol  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402

SOLVER = {"rtol": 1e-6, "atol": 1e-8}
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
    mp = cfg.model
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    pdoc = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    strip = lambda d: {k: v for k, v in d.items() if k != "note"}
    protos = {"A": strip(pdoc["Experiment_A"]), "A-secondary": strip(pdoc["Experiment_A_secondary"]),
              "B": strip(pdoc["Experiment_B"])}

    w("# Dopamine mechanistic audit (Decision 2)")
    w("")
    w("Exploratory. **No equation, default or protocol was changed.** Counterfactuals are either (i) the existing algebraic relations "
      "evaluated at the same state with one term removed, or (ii) the frozen equations re-run with PARAMETER values changed in a copy. "
      "The Reference is a mathematical reference condition, not a biologically established typical neural system; nothing here is a "
      f"biological claim. Config hash `{config_hash(cfg)[:16]}...`; solver Radau rtol {SOLVER['rtol']:g}.")
    w("")

    # ------------------------------------------------------------ 1-3 decompositions
    w("## 1. Cue-driven vs dopamine-driven contributions to neuronal activity (during the pulses)")
    w("")
    w("`I_i = T_tonic + T_cue + T_DA + T_amb` (identity). T_cue = cue increment of cortical release; T_DA = dopamine term (D1: gain "
      "`W r beta1 d~`; D2: the divisor effect, negative); T_amb = `zeta (G-1)` ambient glutamate. **T_amb is itself cue-driven**: in these equations "
      "`G` is raised only by release `s_G r(t)` and cleared by uptake, so dopamine reaches `G` only slowly through `U` (k_UD) and through the "
      "adenosine feedback. Fractions are shares of the time-averaged excess drive over the Reference baseline drive (signed).")
    w("")
    csv_dec = [("protocol", "pool", "excess_drive_avg", "frac_tonic_change", "frac_cue", "frac_dopamine", "frac_ambient",
                "avg_N", "dN_removing_DA", "dN_removing_cue", "dN_removing_ambient", "dN_removing_adenosine")]
    trajs = {}
    for name, pd in protos.items():
        p = make_protocol(pd)
        tr = simulate(mp, dv, b0, p, SolverSettings(**SOLVER))
        trajs[name] = (tr, p)
        d = decompose_over_pulses(tr, p, b0, mp, dv)
        w(f"### Experiment {name}")
        w("")
        w("| pool | avg excess drive | tonic/W/A1 change | cue | dopamine | ambient | avg N | N change if DA removed | if cue removed | if ambient removed | if adenosine removed |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for pool in ("D1", "D2"):
            r = d[pool]
            fr, ch = r["fraction_of_excess_drive"], r["time_avg_N_change_when_removed"]
            w(f"| {pool} | {r['time_avg_excess_drive']:.4g} | {fr['dT_tonic']:+.3f} | {fr['T_cue']:+.3f} | {fr['T_DA']:+.3f} | {fr['T_amb']:+.3f} | "
              f"{r['time_avg_N']:.3f} | {-ch['d_without_DA']:+.4f} | {-ch['d_without_cue']:+.4f} | {-ch['d_without_ambient']:+.4f} | {-ch['d_without_adenosine']:+.4f} |")
            csv_dec.append((name, pool, r["time_avg_excess_drive"], fr["dT_tonic"], fr["T_cue"], fr["T_DA"], fr["T_amb"], r["time_avg_N"],
                            -ch["d_without_DA"], -ch["d_without_cue"], -ch["d_without_ambient"], -ch["d_without_adenosine"]))
        pk = d["D1"]["peak"]
        w("")
        w(f"Peak D1 firing {pk['N']:.4f} at t = {pk['t']:.3f} h; terms there: " + ", ".join(f"{k} {v:.3f}" for k, v in pk["terms"].items())
          + "; N change when removed: " + ", ".join(f"{k.replace('N_without_', '-')} {v:+.4f}" for k, v in pk["dN_when_removed"].items()) + ".")
        w("")
    w("(Entries are the change in N when the term is removed, N_without - N_full, at the same state: a negative value means the term raises N. Contributions are not additive "
      "because the logistic saturates: D1 firing is near its ceiling in all protocols.)")
    w("")

    w("## 2. Dopamine contributions to plasticity")
    w("")
    w("| protocol | peak s_DA | mean s_DA during pulses | peak eligibility e1 / e2 | integrated potentiation D1 / depression D1 | D1 potentiation share of (potentiation + depression); potentiation is dopamine-gated | integrated potentiation D2 / depression D2 | max abs dW1 / dW2 |")
    w("|---|---|---|---|---|---|---|---|")
    for name, (tr, p) in trajs.items():
        s = plasticity_summary(tr, b0, mp, dv, p)
        it = s["integrated_terms"]
        w(f"| {name} | {s['peak_s_DA']:.3f} | {s['mean_s_DA_during_pulses']:.3f} | {s['peak_e1']:.3f} / {s['peak_e2']:.3f} | {it['pot1']:.4f} / {it['dep1']:.4f} | "
          f"{s['potentiation_share_D1']:.3f} | {it['pot2']:.4f} / {it['dep2']:.4f} | {s['max_abs_dW1']:.4f} / {s['max_abs_dW2']:.4f} |")
    w("")
    w("Eligibility (activity above the cell's own baseline) is produced by the cue-driven release and ambient glutamate; dopamine only gates it (s_DA for D1 "
      "potentiation and D2 depression, 1 - s_DA for D1 depression). At `psi2 = 0` D2 potentiation is zero by construction. The D1 'depression without dopamine' "
      "arm (lambda1) is weighted by `1 - s_DA`, so dopamine REDUCES D1 depression as well as raising potentiation.")
    w("")

    w("## 3. Other dopamine pathways, and where dopamine does NOT enter")
    w("")
    w("| protocol | E3 dopamine drive (integral) | E3 glutamate drive (integral) | E8 exposure (k_UD) suppression | E8 cytokine suppression | E11 stress from glutamate | from activity | from cytokine | hours G > G_S | G peak | Cy peak | U min |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, (tr, p) in trajs.items():
        pi = pathway_integrals(tr, p, b0, mp, dv)
        w(f"| {name} | {pi['E3.dopamine_drive']:.4g} | {pi['E3.glutamate_drive']:.4g} | {pi['E8.exposure_suppression']:.4g} | {pi['E8.cytokine_suppression']:.4g} | "
          f"{pi['E11.glutamate']:.4g} | {pi['E11.activity']:.4g} | {pi['E11.cytokine']:.4g} | {pi['hours_G_above_G_S']:.3g} | {pi['G_peak']:.3f} | {pi['Cy_peak']:.3f} | {pi['U_min']:.3f} |")
    w("")
    w("- Dopamine enters the equations ONLY through: `d~` in the MSN gains (beta1, beta2), the s_DA gate in P1/Q1/P2/Q2, the dopamine term of calcium drive (E3), "
      "and `H_D` in uptake suppression (E8, k_UD). It does **not** enter glutamate release or clearance directly (E2), and **not** stress (E11).")
    w("- With `rho_A = 0` (default) the calcium state `Ca` feeds nothing else, so the dopamine-to-calcium pathway has no downstream effect at the frozen defaults "
      "(verified by the `w_D = 0` ablation below).")
    w("")

    # ------------------------------------------------------------ 4 ablations (parallel)
    w("## 4. Parameter ablations (copies; equations untouched)")
    w("")
    jobs = [{"name": nm, "changes": ch, "pname": pn, "pdict": pd, "solver_kw": SOLVER}
            for nm, ch in ABLATIONS.items() for pn, pd in protos.items()]
    if args.quick:
        jobs = jobs[:6]
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(worker_variant, jobs, chunksize=1))
    print(f"[{time.time() - T0:.0f}s] ablations done", flush=True)
    byk = {(r["name"], r["protocol"]): r for r in results}
    csv_ab = [("ablation", "protocol", "calibration_invariant", "end_class", "first_crossing_pulse", "alpha_star_per_pulse", "critical_n",
               "G_peak", "S_peak", "S_AUC", "W1_D_max", "W2_D_max", "peak_N1", "peak_N2", "hours_G_above_G_S", "Cy_peak", "U_min")]
    for pn in protos:
        w(f"### Experiment {pn}")
        w("")
        w("| ablation | calibration unchanged | end class | first crossing pulse k* | boundary ratio alpha* per post-pulse state | critical n* | G_peak | S_peak | S_AUC | W1 D_max | W2 D_max | peak N1 | peak N2 | hours G > G_S | Cy peak | U min |")
        w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        for nm in ABLATIONS:
            r = byk.get((nm, pn))
            if r is None:
                continue
            f_, pw = r["flat"], r["pathways"]
            al = "-" if not r.get("alpha") else ", ".join("no flip" if a is None else f"{a:.2f}" for a in r["alpha"])
            if r.get("n_stable") == 1:
                al = "single stable state"
            w(f"| {nm} | {r['calibration_invariant']} | {r['end']} | {r['k_star'] or '-'} | {al} | {r['n_star'] or 'none (n<=14)'} | {f_['G_peak']:.3f} | {f_['S_peak']:.4g} | "
              f"{f_['S_AUC']:.4g} | {f_['W1_D_max']:.4g} | {f_['W2_D_max']:.4g} | {f_['peak_N1_max']:.3f} | {f_['peak_N2_max']:.3f} | {pw['hours_G_above_G_S']:.3g} | {pw['Cy_peak']:.3f} | {pw['U_min']:.3f} |")
            csv_ab.append((nm, pn, r["calibration_invariant"], r["end"], r["k_star"], al, r["n_star"], f_["G_peak"], f_["S_peak"], f_["S_AUC"],
                           f_["W1_D_max"], f_["W2_D_max"], f_["peak_N1_max"], f_["peak_N2_max"], pw["hours_G_above_G_S"], pw["Cy_peak"], pw["U_min"]))
        w("")
    w("`alpha*` < 1 means that post-pulse state is already beyond its basin boundary; 'no flip' means the feasible ray from the baseline never reaches the other basin. "
      "Where an ablation has a single stable state there is no boundary.")
    w("")
    with open(ROOT / "experiments" / "audit_ablations.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_ab)
    with open(ROOT / "experiments" / "audit_drive_decomposition.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_dec)

    # ------------------------------------------------------------ dose responses
    w("## 5. Dose-response scans")
    w("")
    dose_jobs = []
    A_vals = (0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0) if not args.quick else (0.0, 2.0, 5.0)
    C_vals = (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0) if not args.quick else (0.0, 0.5, 2.0)
    for pn, pd in protos.items():
        for a in A_vals:
            dose_jobs.append({"name": f"A={a:g}", "changes": {"__A": a}, "pname": pn, "pdict": pd, "solver_kw": SOLVER,
                              "with_alpha": False, "n_scan": False, "axis": "A", "val": a})
        for c in C_vals:
            dose_jobs.append({"name": f"c_cue={c:g}", "changes": {"c_cue": c}, "pname": pn, "pdict": pd, "solver_kw": SOLVER,
                              "with_alpha": False, "n_scan": False, "axis": "c_cue", "val": c})
    tau_vals = (0.1, 0.25, 0.5, 1.0)
    cc_vals = (0.25, 0.5, 1.0, 2.0)
    prod_jobs = []
    if not args.quick:
        for c in cc_vals:
            for t in tau_vals:
                pd = dict(protos["B"]); pd["tau_p"] = t
                prod_jobs.append({"name": f"c_cue={c:g},tau_p={t:g}", "changes": {"c_cue": c}, "pname": "B-base", "pdict": pd,
                                  "solver_kw": SOLVER, "with_alpha": False, "n_scan": False, "c": c, "t": t})
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        dres = list(ex.map(worker_variant, dose_jobs, chunksize=1))
        pres = list(ex.map(worker_variant, prod_jobs, chunksize=1)) if prod_jobs else []
    print(f"[{time.time() - T0:.0f}s] dose scans done", flush=True)
    csv_dose = [("axis", "value", "protocol", "end_class", "first_crossing_pulse", "G_peak", "S_peak", "S_AUC", "W1_D_max", "peak_N1", "hours_G_above_G_S")]
    for axis, vals, label in (("A", A_vals, "pulse amplitude A"), ("c_cue", C_vals, "cue gain c_cue")):
        w(f"### {label}")
        w("")
        w("| value | " + " | ".join(f"{pn}: end / k* / G_peak / S_peak" for pn in protos) + " |")
        w("|---|" + "---|" * len(protos))
        for v in vals:
            cells = []
            for pn in protos:
                j = next(r for r, jb in zip(dres, dose_jobs) if jb["axis"] == axis and jb["val"] == v and jb["pname"] == pn)
                f_ = j["flat"]
                cells.append(f"{j['end']} / {j['k_star'] or '-'} / {f_['G_peak']:.2f} / {f_['S_peak']:.3g}")
                csv_dose.append((axis, v, pn, j["end"], j["k_star"], f_["G_peak"], f_["S_peak"], f_["S_AUC"], f_["W1_D_max"], f_["peak_N1_max"],
                                 j["pathways"]["hours_G_above_G_S"]))
            w(f"| {v:g} | " + " | ".join(cells) + " |")
        w("")
    if pres:
        w("### Cue-exposure product c_cue x tau_p (Experiment B base: n 5, A 2, T_int 24 h; only tau_p and c_cue vary)")
        w("")
        w("| c_cue \\ tau_p | " + " | ".join(f"{t:g} h" for t in tau_vals) + " |")
        w("|---|" + "---|" * len(tau_vals))
        for c in cc_vals:
            cells = []
            for t in tau_vals:
                j = next(r for r, jb in zip(pres, prod_jobs) if jb["c"] == c and jb["t"] == t)
                cells.append(f"product {c * t:.3g}: {j['end']} (k*={j['k_star'] or '-'})")
                csv_dose.append(("product", c * t, f"c={c},tau={t}", j["end"], j["k_star"], j["flat"]["G_peak"], j["flat"]["S_peak"],
                                 j["flat"]["S_AUC"], j["flat"]["W1_D_max"], j["flat"]["peak_N1_max"], j["pathways"]["hours_G_above_G_S"]))
            w(f"| {c:g} | " + " | ".join(cells) + " |")
        w("")
        w("If the end class depended on the product alone, entries with equal product would agree; dopamine's own time course (tau_D, tau_p) "
          "also changes with tau_p, so the product is only an approximate organiser.")
        w("")
    with open(ROOT / "experiments" / "audit_dose_response.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_dose)

    # ------------------------------------------------------------ 5-6 attribution and adequacy
    w("## 6. Relative contribution to the transition into the persistent state (Experiment B and A-secondary)")
    w("")
    for pn in ("B", "A-secondary"):
        base = byk.get(("frozen Reference", pn))
        if base is None:
            continue
        flips = [(nm, byk[(nm, pn)]["end"]) for nm in ABLATIONS if (nm, pn) in byk and byk[(nm, pn)]["end"] != base["end"]]
        w(f"- **{pn}** (frozen Reference: {base['end']}): ablations that change the end class: "
          + (", ".join(f"{nm} -> {e}" for nm, e in flips) if flips else "**none**") + ".")
    w("")
    for pn in protos:
        base, noA, noC = (byk.get((nm, pn)) for nm in ("frozen Reference", "A = 0 (no dopamine, cue only)", "c_cue = 0 (dopamine only, no cue)"))
        if not (base and noA and noC):
            continue
        fb, fa, fc = base["flat"], noA["flat"], noC["flat"]
        w(f"- **{pn}:** removing dopamine (A = 0) changes G_peak {fb['G_peak']:.3f} -> {fa['G_peak']:.3f} and S_peak {fb['S_peak']:.4g} -> {fa['S_peak']:.4g} "
          f"(end class {base['end']} -> {noA['end']}; critical n* {base['n_star'] or 'none'} -> {noA['n_star'] or 'none'}); removing the cue (c_cue = 0) changes G_peak to "
          f"{fc['G_peak']:.3f} and S_peak to {fc['S_peak']:.4g} (end class {noC['end']}).")
    w("")
    w("### 6b. How does dopamine change the build-up? (per-pulse verification, A = 2 vs A = 0, otherwise identical)")
    w("")
    w("An earlier hypothesis (dopamine raises firing -> more adenosine -> A1 lowers release) was CHECKED and is **not** supported by these numbers; "
      "the verified route is below.")
    w("")
    from neuroadapt_model.audit import mechanism_check
    mech_p = {"A-secondary": {"n": 4, "T_int": 24.0, "tau_p": 0.25, "T_rec": 100.0}, "B (first 3 pulses)": {"n": 3, "T_int": 24.0, "tau_p": 0.5, "T_rec": 100.0}}
    verdicts = []
    csv_m = [("protocol", "A", "pulse", "G_peak", "U_onset", "S_onset", "a1_mean", "r_mean", "Nbar_mean", "int_stress_glutamate", "int_stress_activity")]
    for nm, pd in mech_p.items():
        m = mechanism_check(pd)
        w(f"**{nm}**")
        w("")
        w("| A | pulse | G peak | U at onset | S at onset | mean A1 occupancy | mean release drive r | mean Nbar | stress integral: glutamate | stress integral: activity |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for A, rows in m.items():
            for x in rows:
                w(f"| {A:g} | {x['pulse']} | {x['G_peak']:.4f} | {x['U_onset']:.4f} | {x['S_onset']:.3g} | {x['a1_mean']:.4f} | {x['r_mean']:.4f} | {x['Nbar_mean']:.3f} | "
                  f"{x['int_stress_glutamate']:.3g} | {x['int_stress_activity']:.3g} |")
                csv_m.append((nm, A, x["pulse"], x["G_peak"], x["U_onset"], x["S_onset"], x["a1_mean"], x["r_mean"], x["Nbar_mean"],
                              x["int_stress_glutamate"], x["int_stress_activity"]))
        w("")
        d2, d0 = m[2.0], m[0.0]
        last = len(d2) - 1
        verdicts.append((nm, d2[0]["G_peak"] - d0[0]["G_peak"], d2[0]["a1_mean"] - d0[0]["a1_mean"], d2[0]["Nbar_mean"] - d0[0]["Nbar_mean"],
                         d2[0]["int_stress_activity"] / max(d0[0]["int_stress_activity"], 1e-30), d2[last]["U_onset"] - d0[last]["U_onset"],
                         d2[last]["G_peak"] - d0[last]["G_peak"]))
    with open(ROOT / "experiments" / "audit_mechanism_check.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_m)
    for nm, dG1, da1, dN, rat, dU, dGl in verdicts:
        w(f"- **{nm}:** with dopamine vs without, pulse 1 (identical start): G peak {dG1:+.4f}, mean A1 occupancy {da1:+.4f}, mean Nbar {dN:+.3f}, "
          f"activity-driven stress integral x{rat:.2f}; at the last pulse: U at onset {dU:+.4f}, G peak {dGl:+.4f}.")
    w("")
    w("**Reading, conditional on these numbers:** the transition is carried by cue-driven release -> ambient glutamate (G above G_S) -> stress -> reactivity -> "
      "cytokine -> lower uptake. Dopamine does not drive it. Within pulse 1 dopamine changes G only slightly (and, here, in the direction of a slightly higher peak, "
      "because the dopamine-lowered firing produces a little less adenosine). Over the pulse sequence, dopamine's D2-divisor effect LOWERS mean activity Nbar, which "
      "shrinks the activity-driven stress term `sigma_N [Nbar - N_S]+`; less stress means slower loss of uptake U and lower later glutamate peaks. Removing dopamine "
      "therefore raises S_peak and G_peak and lowers the critical pulse count in A-secondary. The net effect of dopamine is thus protective through lower mean "
      "activity in the frozen mathematical Reference; it is not an adenosine effect. This is a property of the equations, not a biological claim.")
    w("")
    w("## 7. Adequacy assessment and structural limitations (no change made)")
    w("")
    w("- **What the equations do:** dopamine (as `d~`) scales D1 gain, divides D2 drive, gates plasticity, drives astrocytic calcium, and suppresses uptake slowly. "
      "The transition into the persistent state runs through glutamate (E2) -> stress (E11) -> reactivity/cytokine (E6, E7) -> uptake (E8).")
    w("- **Limitation 1:** nothing couples dopamine to glutamate release or clearance directly, and nothing couples dopamine to stress except slowly through "
      "`U` (k_UD) and through firing (`sigma_N` term, which is small here). So pulse amplitude `A` can matter only weakly for the transition. This is a property of the "
      "frozen mathematical Reference, not a biological finding.")
    w("- **Limitation 2:** the cue (`c_cue`) is a separate input that co-occurs with each pulse; it is the dominant controller of glutamate. 'Dopamine-related input' and 'cue' "
      "are therefore partially confounded in the protocol parameters (tau_p scales both).")
    w("- **Limitation 3:** with `rho_A = 0` the dopamine-to-astrocytic-calcium pathway is a dead end (Ca feeds nothing).")
    w("- **Limitation 4:** D1 firing is near saturation during pulses (logistic ceiling), so contributions to N are not additive and dopamine's gain effect on N1 is partly hidden.")
    w("- **Options for a FUTURE, separately approved change (none implemented):** (a) a dopamine term on glutamate release (for example presynaptic D2 inhibition of cortico-striatal release; "
      "literature status unverified); (b) a dopamine- or activity-dependent metabolic term in stress; (c) separating the cue from the dopamine pulse in the protocol; "
      "(d) switching `rho_A` on (existing switch, contested mechanism) so that dopamine-evoked calcium has a downstream effect; (e) lowering circuit saturation (`kappa_N`) to make "
      "dopamine gain visible. Each changes the mathematical Reference and must be compared against the frozen one.")
    (ROOT / "experiments" / "dopamine_audit.md").write_text("\n".join(L) + "\n")
    print(f"[{time.time() - T0:.0f}s] done", flush=True)


if __name__ == "__main__":
    main()

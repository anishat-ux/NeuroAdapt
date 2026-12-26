"""Decision 1: Reference recovery classification, confirmation interval, outcome floors and separation.

    python scripts/report_protocol_floors.py

Frozen Reference under Experiment A, A-secondary and B. Reports whether each Reference response is
distinguishable from its outcome floor, and flags that Experiment A's peak stress response is small.
Values of the protocols are NOT changed. "Reference" is a mathematical reference condition, not a
biologically established typical neural system. Exploratory parameters throughout.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.equilibria import classify_end, find_equilibria, make_f, ray_threshold  # noqa: E402
from neuroadapt_model.outcomes import compute_outcomes, flatten  # noqa: E402
from neuroadapt_model.params import AnalysisSettings, SolverSettings, make_protocol  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402

SHOW = [  # (label, key in flat, floor key)
    ("peak N1 (max over pulses)", "peak_N1_max", "peak_N"), ("peak N2", "peak_N2_max", "peak_N"),
    ("G_peak", "G_peak", "peak_G"), ("S_peak", "S_peak", "S_peak"), ("S_AUC", "S_AUC", "S_AUC"),
    ("W1 D_max", "W1_D_max", "D_W"), ("W2 D_max", "W2_D_max", "D_W"),
    ("|U - b_U| at end", "res_abs_U", "residual"), ("|S - b_S| at end", "res_abs_S", "residual")]


def main():
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp, an = cfg.model, AnalysisSettings()
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    pdoc = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    strip = lambda d: {k: v for k, v in d.items() if k != "note"}
    protos = {"A": make_protocol(strip(pdoc["Experiment_A"])),
              "A-secondary": make_protocol(strip(pdoc["Experiment_A_secondary"])),
              "B": make_protocol(strip(pdoc["Experiment_B"]))}
    # attractors for ray margins
    seeds = [np.array(cal.x0), simulate(mp, dv, b0, make_protocol({"n": 5, "T_rec": 600.0})).X[-1]]
    st = sorted([e for e in find_equilibria(mp, dv, cal.N1, cal.N2, n_starts=60, seed=0, extra_starts=seeds)["equilibria"]
                 if e.n_unstable == 0], key=lambda e: e.x[10])
    atts = {"low": st[0].x, "high": st[1].x}
    f = make_f(mp, dv, cal.N1, cal.N2)
    base = np.array(cal.x0)

    L = ["# Protocol recovery, confirmation interval and outcome-floor report (Decision 1)", "",
         "Exploratory; the Reference is a **mathematical reference condition**, not a biologically established typical "
         "neural system. Protocol values are unchanged: Experiment A is provisionally accepted by the user; A-secondary is "
         "retained; B is preserved. No protocol was or will be changed on the basis of altered-condition outcomes.", "",
         f"- Config hash `{config_hash(cfg)}`", f"- Confirmation interval `T_conf` = {an.T_conf:g} h; recovery tolerance "
         f"`|x - b_x| <= max(f * s_x, floor_x)` with f = {an.f_rec:g} (also {', '.join(f'{x:g}' for x in an.f_rec_set)}), "
         "`s_x` = the peak excursion of x in the run (state-specific), floors "
         + ", ".join(f"{k} {v:g}" for k, v in an.floors.items()) + ".",
         "- Outcome floors: " + ", ".join(f"{k} {v:g}" for k, v in an.outcome_floors.items())
         + ". Neutral-band rule: neutral if `|Delta| <= max(f_band * |Y_ref|, floor)`, f_band in 1%, 5%, 10%.",
         "- A run is censored for recovery if it cannot be confirmed within `T_rec - T_conf`.", ""]
    rows = [("protocol", "solver_rtol", "outcome", "reference_value", "floor", "ratio_to_floor",
             "min_detectable_delta_1pct", "min_detectable_delta_5pct", "min_detectable_delta_10pct")]
    flats = {}
    for rtol in (1e-6, 1e-8):
        solver = SolverSettings(rtol=rtol, atol=rtol * 1e-2)
        L.append(f"## Solver rtol {rtol:g} (atol {rtol * 1e-2:g})")
        L.append("")
        for name, p in protos.items():
            tr = simulate(mp, dv, b0, p, solver)
            out = compute_outcomes(tr, b0, b0, an)
            fl = flatten(out, an)
            flats[(name, rtol)] = fl
            end = classify_end(mp, dv, b0, tr.X[-1])
            rec = out["recovery_primary"]
            ov = rec["overall"]
            L.append(f"### Experiment {name}: n={p.n}, A={p.A:g}, T_int={p.T_int:g} h, tau_p={p.tau_p:g} h, T_rec={p.T_rec:g} h")
            L.append("")
            L.append(f"- **End class:** {end['label']}" + (f" (S = {end['S_end']:.4g})" if end["label"] == "persistent" else "")
                     + f"; overall recovery: **{'censored' if ov['censored'] else 'uncensored'}**"
                     + ("" if ov["censored"] else f", {ov['t_rec']:.1f} h, limiting variable {ov.get('limiting_variable')}")
                     + f"; censoring limit T_rec - T_conf = {p.T_rec - an.T_conf:g} h.")
            L.append("")
            L.append("| variable | recovery time (h) | s_x | tolerance | status |")
            L.append("|---|---|---|---|---|")
            for v, r in rec["per_variable"].items():
                tt = "censored" if r["censored"] else f"{r['t_rec']:.1f}"
                L.append(f"| {v} | {tt} | {r['s_x']:.4g} | {r['tol']:.4g} | {'unperturbed' if r['unperturbed'] else ''} |")
            L.append("")
            if rtol == 1e-6:
                L.append("| outcome | Reference value | floor | value / floor | smallest altered |Delta| outside neutral band (1% / 5% / 10%) |")
                L.append("|---|---|---|---|---|")
                for lab, key, fk in SHOW:
                    y, fl_ = fl[key], an.outcome_floors[fk]
                    bands = [max(fb * abs(y), fl_) for fb in an.f_band_set]
                    L.append(f"| {lab} | {y:.4g} | {fl_:g} | {y / fl_:.3g} | {bands[0]:.3g} / {bands[1]:.3g} / {bands[2]:.3g} |")
                    rows.append((name, rtol, lab, y, fl_, y / fl_, *bands))
                L.append("")
                # feasible-ray margins
                ams, als = [], []
                for tk in p.onsets():
                    x = tr.state_at(tk + p.tau_p)[0]
                    r = ray_threshold(x, base, f, atts, "high", mp)
                    ams.append(r["alpha_max"]); als.append(r["alpha_star"])
                L.append("- Boundary margin per post-pulse state: alpha_max = "
                         + ", ".join(f"{a:.2f}" for a in ams) + "; alpha* = "
                         + ", ".join("no flip" if a is None else f"{a:.3f}" for a in als)
                         + (f" -> margin >= {min(ams):.2f} (lower bound)." if all(a is None for a in als)
                            else " (alpha* < 1 = beyond the boundary)."))
                L.append("")
                if name == "B":
                    L.append(f"- Experiment B output hash (solver rtol 1e-8, atol 1e-10) is checked below.")
                    L.append("")
    # B hash
    trB = simulate(mp, dv, b0, protos["B"], SolverSettings())
    rec = json.loads((ROOT / "experiments" / "Reference_five_pulse_persistent_state.json").read_text())
    ok = trB.hash_exact() == rec["hash_exact"] and trB.hash_rounded() == rec["hash_rounded"]
    L.append("## Preserved Experiment B record")
    L.append("")
    L.append(f"Recomputed exact hash `{trB.hash_exact()[:16]}...`, rounded `{trB.hash_rounded()[:16]}`; "
             f"record: `{rec['hash_exact'][:16]}...`, `{rec['hash_rounded'][:16]}`. **Unchanged: {ok}.**")
    L.append("")
    a, a2, b = (flats[(k, 1e-6)] for k in ("A", "A-secondary", "B"))
    L.append("## FLAG: Experiment A's Reference peak stress response is small")
    L.append("")
    L.append(f"- Experiment A: S_peak = {a['S_peak']:.4g} ({a['S_peak'] / an.outcome_floors['S_peak']:.1f}x the {an.outcome_floors['S_peak']:g} floor); "
             f"S_AUC = {a['S_AUC']:.4g} ({a['S_AUC'] / an.outcome_floors['S_AUC']:.1f}x its floor). Neutral band at 5% is the floor itself "
             f"(0.05 x {a['S_peak']:.4g} = {0.05 * a['S_peak']:.2g} < {an.outcome_floors['S_peak']:g}), so **any altered S_peak difference "
             f"smaller than {an.outcome_floors['S_peak']:g} is called neutral**; stress contrasts will often lie inside the floor.")
    L.append(f"- Experiment A-secondary: S_peak = {a2['S_peak']:.4g} ({a2['S_peak'] / an.outcome_floors['S_peak']:.0f}x floor); "
             f"Experiment B: S_peak = {b['S_peak']:.4g} ({b['S_peak'] / an.outcome_floors['S_peak']:.0f}x floor, persistent state).")
    L.append("- Interpretation: Experiment A discriminates glutamate, firing, and synaptic outcomes better than stress outcomes; "
             "use A-secondary for stress-related contrasts. This is reported, not corrected; A is not changed.")
    (ROOT / "experiments" / "protocol_floor_report.md").write_text("\n".join(L) + "\n")
    with open(ROOT / "experiments" / "protocol_floor_report.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(rows)
    pdoc["status_note"] = ("Experiment A provisionally accepted by the user; Experiment A-secondary retained; values unchanged "
                           "(Stage 3 follow-up, Decision 1). No protocol is changed based on altered-condition outcomes.")
    (ROOT / "experiments" / "experiment_protocols.json").write_text(json.dumps(pdoc, indent=2))
    print("\n".join(L[:60]))


if __name__ == "__main__":
    main()

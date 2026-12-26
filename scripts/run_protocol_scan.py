"""Protocol robustness scan on the FROZEN Reference condition only.

    python scripts/run_protocol_scan.py [--quick]

Maps where the Reference returns to baseline ("recovered") versus ends in the persistent
high-stress state, over pulse count, amplitude, interval and pulse duration, with all model
parameters frozen. Reports the distance to the basin boundary for each point. Then applies
the PRE-SPECIFIED rule in docs/protocol_selection_rule.md to nominate the Experiment A
protocol. Altered conditions are NOT used anywhere in this script.

The boundary distance alpha* is measured along the ray from the baseline to a post-pulse
state: alpha* > 1 means the state lies inside the baseline basin and its deviation could be
scaled up by alpha* before reaching the boundary; alpha* < 1 means it is already beyond it.
All results are emergent properties of exploratory parameters.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.equilibria import fate, find_equilibria, make_f, ray_threshold  # noqa: E402
from neuroadapt_model.outcomes import compute_outcomes  # noqa: E402
from neuroadapt_model.params import make_protocol  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402
from neuroadapt_model.state import IDX  # noqa: E402

PRIMARY = {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5}
N_VALUES = (1, 2, 3, 4, 5, 6, 8, 10, 14)
A_VALUES = (0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0)
T_VALUES = (3.0, 6.0, 12.0, 24.0, 48.0, 72.0)
TAU_VALUES = (0.1, 0.25, 0.5, 1.0, 2.0, 4.0)
ALPHA_MIN = 1.5  # safety margin from docs/protocol_selection_rule.md
T_REC_A = 336.0  # Amendment 1: Experiment A recovery duration (see the rule document)
N_MIN_A = 3  # criterion 5: repeated input


def stamp(msg, t0):
    print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)


class Scanner:
    def __init__(self, mp, cal, f, atts, base, T_rec=600.0, quick=False):
        self.mp, self.cal, self.f, self.atts, self.base = mp, cal, f, atts, base
        self.T_rec, self.cache = T_rec, {}
        self.dv, self.b0 = cal.derived, cal.baseline()

    def run(self, n, A, T_int, tau_p, want_alpha=True):
        key = (n, A, T_int, tau_p)
        if key in self.cache and (self.cache[key].get("alpha_done") or not want_alpha):
            return self.cache[key]
        p = make_protocol({"n": n, "A": A, "T_int": T_int, "tau_p": tau_p, "T_rec": self.T_rec})
        tr = simulate(self.mp, self.dv, self.b0, p)
        end_fate, _ = fate(tr.X[-1], self.f, self.atts, T=4000.0)
        post = [tr.state_at(tk + p.tau_p)[0] for tk in p.onsets()]
        fates = [fate(x, self.f, self.atts, T=4000.0)[0] for x in post]
        k_star = next((k + 1 for k, fl in enumerate(fates) if fl == "high"), None)
        rec = {"n": n, "A": A, "T_int": T_int, "tau_p": tau_p, "end_fate": end_fate, "k_star": k_star,
               "S_peak_pulse": [float(x[IDX["S"]]) for x in post], "alpha_last": None, "alpha_kstar": None,
               "alpha_done": False, "post_states": post}
        if want_alpha:
            if end_fate == "low":
                rec["alpha_last"] = ray_threshold(post[-1], self.base, self.f, self.atts, "high", self.mp)["alpha_star"]
            elif k_star is not None:
                rec["alpha_kstar"] = ray_threshold(post[k_star - 1], self.base, self.f, self.atts, "high", self.mp)["alpha_star"]
            rec["alpha_done"] = True
        self.cache[key] = rec
        return rec

    def min_alpha_all_pulses(self, rec):
        out = []
        for x in rec["post_states"]:
            r = ray_threshold(x, self.base, self.f, self.atts, "high", self.mp)
            out.append(r["alpha_star"] if r["alpha_star"] is not None else float("inf"))
        return out


def cell_text(rec):
    if rec["end_fate"] == "low":
        a = rec["alpha_last"]
        return "R" + (f" {a:.2f}" if a is not None else " >max")
    a = rec["alpha_kstar"]
    return f"P k={rec['k_star']}" + (f" {a:.2f}" if a is not None else "")


def grid_slice(L, sc, name, row_name, row_vals, col_name, col_vals, fixed):
    L.append(f"### {name}")
    L.append("")
    L.append(f"Rows: {row_name}; columns: {col_name}; fixed: " + ", ".join(f"{k}={v:g}" for k, v in fixed.items())
             + ". `R a` = recovered, a = boundary ratio of the LAST post-pulse state (`>max` = no flip within the "
             "feasible ray); `P k=m a` = persistent, first post-pulse state beyond the boundary at pulse m "
             "(boundary ratio of that state).")
    L.append("")
    L.append(f"| {row_name} \\ {col_name} | " + " | ".join(f"{c:g}" for c in col_vals) + " |")
    L.append("|---|" + "---|" * len(col_vals))
    rows = []
    for r in row_vals:
        cells = []
        for c in col_vals:
            kw = dict(fixed)
            kw[row_name] = r
            kw[col_name] = c
            rec = sc.run(int(kw["n"]), kw["A"], kw["T_int"], kw["tau_p"])
            cells.append(cell_text(rec))
            rows.append({"slice": name, **{k: kw[k] for k in ("n", "A", "T_int", "tau_p")},
                         "end_fate": rec["end_fate"], "k_star": rec["k_star"],
                         "alpha_last": rec["alpha_last"], "alpha_kstar": rec["alpha_kstar"]})
        L.append(f"| {r:g} | " + " | ".join(cells) + " |")
    L.append("")
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()
    q = args.quick
    T0 = time.time()
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp = cfg.model
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    f = make_f(mp, dv, cal.N1, cal.N2)
    base = np.array(cal.x0)
    # attractors (seeded with recovery-path states so the saddle/high state are found reliably)
    seeds = [base]
    for n in (3, 5):
        tr = simulate(mp, dv, b0, make_protocol({"n": n, "T_rec": 600.0}))
        seeds.append(tr.X[-1])
    res = find_equilibria(mp, dv, cal.N1, cal.N2, n_starts=100, seed=0, extra_starts=seeds)
    stable = sorted([e for e in res["equilibria"] if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    assert len(stable) == 2, f"expected 2 stable equilibria, found {len(stable)}"
    atts = {"low": stable[0].x, "high": stable[1].x}
    sc = Scanner(mp, cal, f, atts, base, T_rec=300.0 if q else 600.0)

    L = []
    L.append("# Protocol transition map (Reference condition only; parameters frozen)")
    L.append("")
    L.append("EXPLORATORY. Emergent behaviour of exploratory parameters; not evidence about human neural systems. "
             "Altered conditions are not used in this scan. Recovery horizon after the last pulse: "
             f"{sc.T_rec:g} h (long enough to separate slow recovery from a persistent state: the slowest linear mode "
             "at baseline is 0.02 /h, so deviations shrink by e^-12 in 600 h); the end state is classified by "
             "integrating the no-input system to its attractor.")
    L.append("")
    L.append(f"- Config hash `{config_hash(cfg)[:16]}...`; attractors: low-stress S = {atts['low'][IDX['S']]:.2g}, "
             f"high-stress S = {atts['high'][IDX['S']]:.4g}.")
    L.append("")
    allrows = []
    n_vals = N_VALUES if not q else (1, 2, 3, 5, 8)
    a_vals = A_VALUES if not q else (0.5, 1.0, 2.0, 4.0)
    t_vals = T_VALUES if not q else (6.0, 24.0, 72.0)
    tau_vals = TAU_VALUES if not q else (0.25, 0.5, 2.0)
    fixed = dict(PRIMARY)

    L.append("## 1. Pulse count x amplitude")
    L.append("")
    allrows += grid_slice(L, sc, "n x A (T_int=24 h, tau_p=0.5 h)", "n", n_vals, "A", a_vals,
                          {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5})
    stamp("n x A done", T0)
    L.append("## 2. Pulse count x inter-pulse interval")
    L.append("")
    allrows += grid_slice(L, sc, "n x T_int (A=2, tau_p=0.5 h)", "n", n_vals, "T_int", t_vals,
                          {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5})
    stamp("n x T_int done", T0)
    L.append("## 3. Pulse count x pulse duration")
    L.append("")
    allrows += grid_slice(L, sc, "n x tau_p (A=2, T_int=24 h)", "n", n_vals, "tau_p", tau_vals,
                          {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5})
    stamp("n x tau_p done", T0)
    L.append("## 4. Amplitude x inter-pulse interval (n = 5)")
    L.append("")
    allrows += grid_slice(L, sc, "A x T_int (n=5, tau_p=0.5 h)", "A", a_vals, "T_int", t_vals,
                          {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5})
    stamp("A x T_int done", T0)

    with open(ROOT / "experiments" / "protocol_scan.csv", "w", newline="") as fh:
        cw = csv.DictWriter(fh, fieldnames=["slice", "n", "A", "T_int", "tau_p", "end_fate", "k_star", "alpha_last", "alpha_kstar"])
        cw.writeheader()
        cw.writerows(allrows)

    # ------------------------------------------------------------------ selection (pre-specified rule)
    L.append("## 5. Experiment A selection (rule fixed in `docs/protocol_selection_rule.md` before any altered run)")
    L.append("")
    primary_rec = sc.run(5, 2.0, 24.0, 0.5)
    L.append(f"- **Experiment B** (threshold challenge): n=5, A=2, T_int=24 h, tau_p=0.5 h -> Reference end fate "
             f"**{primary_rec['end_fate']}** (persistent; preserved as `Reference_five_pulse_persistent_state`); first "
             f"post-pulse state beyond the boundary at pulse **{primary_rec['k_star']}**.")
    L.append("")
    # candidates from the scanned grid: recovered, last-pulse alpha >= ALPHA_MIN
    cands = []
    seen = set()
    for r in allrows:
        key = (r["n"], r["A"], r["T_int"], r["tau_p"])
        if key in seen:
            continue
        seen.add(key)
        if r["n"] >= N_MIN_A and r["end_fate"] == "low" and (r["alpha_last"] is None or r["alpha_last"] >= ALPHA_MIN):
            cands.append(key)
    L.append(f"Stage 1: {len(cands)} scanned protocols recover with last-pulse boundary ratio >= {ALPHA_MIN} "
             "(or no flip within the feasible ray).")
    L.append("")

    def changes_from_B(key):
        n, A, T, tau = key
        return sum(int(a != b) for a, b in zip(key, (5, 2.0, 24.0, 0.5)))

    # stage 2: full checks on candidates ordered by (fewest changes, larger last alpha)
    def sort_key(k):
        rec = sc.cache[k]
        return (changes_from_B(k), -(rec["alpha_last"] if rec["alpha_last"] is not None else 1e9))

    ordered = sorted(cands, key=sort_key)
    max_check = 4 if q else 20
    results = []
    nb = {"A": (0.8, 1.0, 1.2), "T_int": (0.8, 1.0, 1.25), "tau_p": (0.8, 1.0, 1.25)}

    def recovers_168(n, A, T, tau):  # name kept for diff clarity; uses T_rec = T_REC_A (Amendment 1)
        p = make_protocol({"n": n, "A": A, "T_int": T, "tau_p": tau, "T_rec": T_REC_A})
        tr = simulate(mp, dv, b0, p)
        out = compute_outcomes(tr, b0, b0)
        ok = (not out["recovery_primary"]["overall"]["censored"]) and \
            fate(tr.X[-1], f, atts, T=4000.0)[0] == "low"
        return ok, out

    for key in ordered[:max_check]:
        n, A, T, tau = key
        rec = sc.cache[key]
        ok1, out = recovers_168(n, A, T, tau)
        alphas = sc.min_alpha_all_pulses(rec)
        min_alpha = min(alphas)
        # neighbourhood
        nb_fail = []
        for fa, ft, fp in itertools.product(nb["A"], nb["T_int"], nb["tau_p"]):
            A2 = min(A * fa, 5.0)
            T2, tau2 = T * ft, tau * fp
            if T2 < tau2 + 2.0 or not (0.1 <= tau2 <= 4.0) or not (3.0 <= T2 <= 72.0):
                continue
            ok_n, _ = recovers_168(n, A2, T2, tau2)
            if not ok_n:
                nb_fail.append((A2, T2, tau2))
        nontrivial = out["peak"]["N1"]["max"] > 1e-3 and out["S_peak"] > 1e-3
        results.append({"key": key, "recovers_168": ok1, "min_alpha": min_alpha, "nb_fail": len(nb_fail),
                        "nontrivial": nontrivial, "changes": changes_from_B(key),
                        "overall_recovery_h": out["recovery_primary"]["overall"]["t_rec"],
                        "peak_N1": out["peak"]["N1"]["max"], "S_peak": out["S_peak"]})
        stamp(f"candidate {key}: recovers={ok1} min_alpha={min_alpha:.2f} neighbourhood_fail={len(nb_fail)}", T0)

    L.append("Stage 2 (candidates ordered by fewest changes from Experiment B, then largest margin; "
             f"criteria 1-5 of the rule, T_rec = {T_REC_A:g} h; Amendment 1):")
    L.append("")
    L.append("| n | A | T_int | tau_p | changes vs B | recovers (uncensored, T_rec=336) | min alpha* over all post-pulse states | "
             "neighbourhood failures (of 27) | non-trivial response | Reference recovery time (h) | peak N1 | S_peak | qualifies |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    qualified = []
    for r in results:
        n, A, T, tau = r["key"]
        ok = r["recovers_168"] and r["min_alpha"] >= ALPHA_MIN and r["nb_fail"] == 0 and r["nontrivial"]
        if ok:
            qualified.append(r)
        rt = "-" if r["overall_recovery_h"] is None else f"{r['overall_recovery_h']:.1f}"
        L.append(f"| {n} | {A:g} | {T:g} | {tau:g} | {r['changes']} | {r['recovers_168']} | {r['min_alpha']:.3f} | "
                 f"{r['nb_fail']} | {r['nontrivial']} | {rt} | {r['peak_N1']:.3f} | {r['S_peak']:.4f} | {'**yes**' if ok else 'no'} |")
    L.append("")
    if qualified:
        qualified.sort(key=lambda r: (r["changes"], -r["min_alpha"]))
        win = qualified[0]
        n, A, T, tau = win["key"]
        L.append(f"**Nominated Experiment A protocol** (first by the rule; Reference only): n = {n}, A = {A:g}, "
                 f"T_int = {T:g} h, tau_p = {tau:g} h, T_rec = {T_REC_A:g} h; min alpha* = {win['min_alpha']:.3f}; "
                 f"{win['changes']} parameter(s) differ from Experiment B. This nomination is provisional until "
                 "the user reviews it.")
        sel = {"n": n, "A": A, "T_int": T, "tau_p": tau, "T_rec": T_REC_A}
    else:
        L.append("**No scanned protocol met criteria 1-5. The rule is not relaxed; this is reported for the user's decision.**")
        sel = None
    (ROOT / "experiments").mkdir(exist_ok=True)
    (ROOT / "experiments" / "protocol_transition_map.md").write_text("\n".join(L) + "\n")
    import json
    (ROOT / "experiments" / "experiment_protocols.json").write_text(json.dumps({
        "Experiment_B": {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5, "T_rec": 168.0,
                         "note": "Reference_five_pulse_persistent_state (preserved)"},
        "Experiment_A": sel, "alpha_min": ALPHA_MIN, "config_hash": config_hash(cfg),
        "status": "PROVISIONAL until user review"}, indent=2))
    # maps
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        by_slice = {}
        for r in allrows:
            by_slice.setdefault(r["slice"], []).append(r)
        fig, axes = plt.subplots(2, 2, figsize=(12, 9))
        for ax, (name, rows) in zip(axes.ravel(), by_slice.items()):
            keys = [k for k in ("n", "A", "T_int", "tau_p") if len({r[k] for r in rows}) > 1]
            ykey, xkey = keys[0], keys[1]
            ys = sorted({r[ykey] for r in rows})
            xs = sorted({r[xkey] for r in rows})
            Z = np.zeros((len(ys), len(xs)))
            for r in rows:
                Z[ys.index(r[ykey]), xs.index(r[xkey])] = 0 if r["end_fate"] == "low" else 1
            ax.imshow(Z, cmap="RdYlGn_r", vmin=0, vmax=1, origin="lower", aspect="auto")
            ax.set_xticks(range(len(xs)))
            ax.set_xticklabels([f"{v:g}" for v in xs])
            ax.set_yticks(range(len(ys)))
            ax.set_yticklabels([f"{v:g}" for v in ys])
            ax.set_xlabel(xkey)
            ax.set_ylabel(ykey)
            ax.set_title(name, fontsize=9)
            ax.plot([], [], "s", color="#1a9850", label="recovered")
            ax.plot([], [], "s", color="#d73027", label="persistent")
            ax.legend(fontsize=7, loc="upper right")
        fig.suptitle("Reference protocol map (frozen parameters; exploratory)", fontsize=11)
        fig.tight_layout()
        fig.savefig(ROOT / "experiments" / "protocol_transition_map.png", dpi=120)
    except Exception as e:  # report, never hide
        print("plot failed:", e)
    stamp("done", T0)


if __name__ == "__main__":
    main()

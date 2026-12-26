"""M_bias magnitude sensitivity workers (Decision 3).

M_bias is an abstract circuit-bias parameter (it scales tonic cortical drive and cue gain). Every magnitude here is a
HYPOTHETICAL mathematical perturbation: none is an empirically established or clinically calibrated magnitude, an individual
patient, or a validated bipolar-disorder phenotype. The Reference is a mathematical reference condition.
"""

from __future__ import annotations

from typing import Optional

import numpy as np

from .algebra import algebraics
from .baseline import calibrate_reference
from .equilibria import classify_end, find_equilibria, find_separating_saddle, make_f
from .experiment import run_cell
from .outcomes import classify_difference, window_samples
from .params import AnalysisSettings, SolverSettings, make_model_params, make_protocol
from .protocol import single_input_protocol
from .scenarios import Scenario, build_condition
from .simulate import simulate
from .state import IDX, STATE_NAMES

PRESETS = (("G1", "reduce"), ("G2", "increase"), ("G3", "reduce"), ("G4", "increase"))
OUTS = ("peak_N1_max", "peak_N2_max", "G_peak", "S_peak", "S_AUC", "W1_D_max", "W2_D_max", "rec_overall")


def _mean_pulse_N(traj, protocol, baseline, mp, dv):
    n1, n2, tt = 0.0, 0.0, 0.0
    for tk in protocol.onsets():
        t, X, e = window_samples(traj, tk, tk + protocol.tau_p, protocol.tau_p / 100)
        for i in range(len(t) - 1):
            a = algebraics(X[i], e[i], mp, dv, baseline.N1, baseline.N2)
            dt = t[i + 1] - t[i]
            n1 += a.N1 * dt
            n2 += a.N2 * dt
            tt += dt
    return n1 / tt, n2 / tt


def n_equilibria(cond, dv, protocol_pulse_counts=(1, 2, 3, 4, 5)):
    """(#stable, #saddle) for one condition; saddle search seeded with recovery paths and the separatrix edge."""
    solver = SolverSettings(rtol=1e-6, atol=1e-8)
    seeds = [np.array(cond.baseline.x)]
    for n in protocol_pulse_counts:
        p = make_protocol({"n": n, "T_rec": 400.0})
        tr = simulate(cond.mp, dv, cond.baseline, p, solver)
        seeds += [tr.state_at(p.t_last_end + t)[0] for t in np.concatenate([[0.0], np.geomspace(0.05, 300.0, 16)])]
    res = find_equilibria(cond.mp, dv, cond.baseline.N1, cond.baseline.N2, n_starts=100, seed=3, extra_starts=seeds)
    eqs = res["equilibria"]
    st = sorted([e for e in eqs if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    sad = [e for e in eqs if 1 <= e.n_unstable < 12]
    if len(st) == 2 and not sad:
        f = make_f(cond.mp, dv, cond.baseline.N1, cond.baseline.N2)
        edge = find_separating_saddle(st[0].x, st[1].x, f, [])
        if edge.get("found"):
            r2 = find_equilibria(cond.mp, dv, cond.baseline.N1, cond.baseline.N2, n_starts=0, seed=0, extra_starts=edge["edge_states"])
            sad = [e for e in r2["equilibria"] if 1 <= e.n_unstable < 12]
    return len(st), len(sad)


def worker_magnitude(args: dict) -> dict:
    """Everything for one M value: baseline shift, cue response, outcomes under each protocol, cells c10 and c11(G1-G4)."""
    mp = make_model_params()
    cal = calibrate_reference(mp)
    dv, b0 = cal.derived, cal.baseline()
    an = AnalysisSettings()
    solver = SolverSettings(rtol=1e-6, atol=1e-8)
    M = args["M"]
    out = {"M": M}
    cond = build_condition(mp, cal, f"c10 M={M:+g}", M=M)
    r = cond.baseline_result
    out["baseline"] = {"status": r.status, "class": r.baseline_class, "notes": list(r.notes),
                       "u0": 1.0 + mp.mu_g * M, "u_pulse": (1.0 + mp.mu_g * M) * (1.0 + mp.c_cue * (1.0 + mp.mu_c * M)),
                       "x": list(cond.baseline.x) if r.status == "ok" else None,
                       "N1": cond.baseline.N1 if r.status == "ok" else None, "N2": cond.baseline.N2 if r.status == "ok" else None}
    out["reference_baseline"] = {"x": list(cal.x0), "N1": cal.N1, "N2": cal.N2,
                                 "u0": 1.0, "u_pulse": 1.0 + mp.c_cue}
    out["bistability_c10"] = n_equilibria(cond, dv) if r.status == "ok" else None
    out["protocols"] = {}
    conds = {"c10": cond}
    for pre, d in PRESETS:
        conds[f"c11:{pre}"] = build_condition(mp, cal, f"c11 {pre}", M=M, scenario=Scenario(pre, d))
    out["c11_status"] = {k: c.baseline_result.status for k, c in conds.items() if k != "c10"}
    out["bistability_c11"] = {k: (n_equilibria(c, dv) if c.baseline_result.status == "ok" else None) for k, c in conds.items() if k != "c10"}
    for pname, pd in args["protos"].items():
        proto = make_protocol(pd)
        c00 = run_cell(build_condition(mp, cal, "c00"), cal, proto, solver, an, keep_outcomes=True)
        per = {"c00": {"repeated": c00["repeated"], "single": c00["single"], "end_repeated": c00["end_repeated"]["label"],
                       "end_single": c00["end_single"]["label"]}}
        for key, c in conds.items():
            if c.baseline_result.status != "ok":
                per[key] = {"status": c.baseline_result.status}
                continue
            cell = run_cell(c, cal, proto, solver, an, keep_outcomes=True)
            n1, n2 = _mean_pulse_N(cell["traj_repeated"], proto, c.baseline, c.mp, dv)
            entry = {"status": "ok", "repeated": cell["repeated"], "single": cell["single"],
                     "end_repeated": cell["end_repeated"]["label"], "end_single": cell["end_single"]["label"],
                     "end_S": cell["end_repeated"]["S_end"], "mean_N1_pulses": n1, "mean_N2_pulses": n2,
                     "labels": {}}
            for o in OUTS:
                entry["labels"][o] = {f"{fb:g}": classify_difference(o, cell["repeated"][o], c00["repeated"][o], mp, an, f_band=fb)
                                      for fb in an.f_band_set}
            per[key] = entry
        out["protocols"][pname] = per
    return out


def worker_critical_M(args: dict) -> dict:
    """End class of the repeated-input run vs M (Reference-glia cell c10) on a grid; bisect every class change."""
    mp = make_model_params()
    cal = calibrate_reference(mp)
    dv = cal.derived
    solver = SolverSettings(rtol=1e-6, atol=1e-8)
    proto = make_protocol(args["pdict"])

    def cls(M: float) -> str:
        if M == mp.M:
            cond = build_condition(mp, cal, "c00")
        else:
            cond = build_condition(mp, cal, "c10", M=M, verify_hours=200.0)
        if cond.baseline_result.status != "ok":
            return "no_low_baseline"
        tr = simulate(cond.mp, dv, cond.baseline, proto, solver)
        return classify_end(cond.mp, dv, cond.baseline, tr.X[-1])["label"]

    grid = np.round(np.linspace(-1.0, 1.0, 41), 10)
    labs = [cls(float(m)) for m in grid]
    trans = []
    for i in range(len(grid) - 1):
        if labs[i] != labs[i + 1]:
            a, b, la, lb = float(grid[i]), float(grid[i + 1]), labs[i], labs[i + 1]
            for _ in range(18):
                mid = 0.5 * (a + b)
                if cls(mid) == la:
                    a = mid
                else:
                    b = mid
            trans.append({"M_crit": 0.5 * (a + b), "from": la, "to": lb})
    return {"protocol": args["pname"], "grid": [float(g) for g in grid], "labels": labs, "transitions": trans}

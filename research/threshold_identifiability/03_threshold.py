"""Part 3: threshold analysis for V_G and K_G (plus the four other parameters that change class inside their bounds).

Stages
  1  fine scans of V_G and K_G over their full registered range; every class boundary is then located by bisection
  2  behaviour on both sides of the main boundaries as the distance to the boundary shrinks (abrupt or gradual?)
  3  dependence of each boundary on solver method, solver tolerance, fate-classifier settings and baseline-solver tolerance
  4  the other class boundaries found in the one-parameter scan (k_Ad, r7, k_Cy, k_off)
  5  context only: the same boundaries under the other documented protocols (A, B)

A "threshold" here is a boundary between classes of the MATHEMATICAL model's output under the A-secondary protocol: where the
long-run fate of the no-input system after the protocol changes from 'recovered' to 'persistent' (or where no stable resting
baseline exists). It says nothing about any disease.

Writes `threshold_scan.csv` (long format, one row per evaluation) and `threshold_boundaries.csv` (one row per boundary).
Run:  .venv/bin/python research/threshold_identifiability/03_threshold.py
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tia_common as T  # noqa: E402

SOLVERS = {"Radau 1e-6/1e-8": ("Radau", 1e-6, 1e-8), "Radau 1e-8/1e-10 (default)": ("Radau", 1e-8, 1e-10),
           "Radau 1e-10/1e-12": ("Radau", 1e-10, 1e-12), "BDF 1e-8/1e-10": ("BDF", 1e-8, 1e-10),
           "LSODA 1e-8/1e-10": ("LSODA", 1e-8, 1e-10), "DOP853 1e-8/1e-10": ("DOP853", 1e-8, 1e-10)}
FATES = {"fate band 1e-2": dict(tol=1e-2), "fate band 1e-4": dict(tol=1e-4), "fate horizon 2000 h": dict(T=2000.0),
         "fate horizon 8000 h": dict(T=8000.0), "fate integrator rtol 1e-10": dict(rtol=1e-10, atol=1e-12), "fate integrator BDF": dict(method="BDF")}
BASETOLS = {"baseline solve tol 1e-8": 1e-8, "baseline solve tol 1e-12": 1e-12}
DELTAS = (1e-1, 3e-2, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8, 1e-9)


def settings_to_kw(s: dict) -> dict:
    kw = {"protocol": s.get("protocol", T.PRIMARY)}
    if s.get("solver"):
        kw["solver"] = T.make_solver(*s["solver"])
    if s.get("fate"):
        kw["fate_kw"] = dict(s["fate"])
    if s.get("baseline_tol"):
        kw["baseline_tol"] = s["baseline_tol"]
    return kw


def row_of(c: dict, analysis: str, p: str, v: float, **extra) -> dict:
    m = T.metrics(c) if c.get("ok") and "series" in c else {}
    out = {"analysis": analysis, "parameter": p, "value": v, "protocol": c.get("protocol"), "label": T.label(c) if c.get("ok") and "outcomes" in c else (c.get("fate", "invalid")),
           "fate": c.get("fate", "invalid"), "fate_time_h": c.get("fate_time_h"), "S_end_state": c.get("S_end_state"),
           "reason": c.get("reason", ""), "hash_exact": (c.get("hash_exact") or "")[:16]}
    if c.get("ok") and "outcomes" in c:
        o, ov = c["outcomes"], c["recovery"]["overall"]
        out.update(recovery_status="censored" if ov.get("censored") else "recovered", rec_h=None if ov.get("censored") else ov["t_rec"],
                   S_peak=o["S_peak"], G_peak=o["G_peak"], S_AUC=o["S_AUC"], rest_G=c["baseline"]["G"], rest_Mr=c["baseline"]["Mr"])
    elif c.get("ok"):
        out.update(S_peak=c.get("S_peak_fast"), rest_G=c["baseline"]["G"])
    out.update(extra)
    return out


def scan_job(j):
    p, v, s = j
    c = T.case({p: v}, want_series=False, **settings_to_kw(s))
    return row_of(c, "scan", p, v)


def point_job(j):
    p, v, s, tag, extra = j
    c = T.case({p: v}, want_series=False, **settings_to_kw(s))
    return row_of(c, tag, p, v, **extra)


def bisect_job(j):
    p, lo, hi, s, tag = j
    kw = settings_to_kw(s)
    r = T.bisect_flip(p, lo, hi, rel_tol=1e-10, **kw)
    out = {"analysis": tag, "parameter": p, "protocol": kw["protocol"], "bracket_lo_in": lo, "bracket_hi_in": hi, "found": r["found"],
           "label_low_side": r.get("label_lo"), "label_high_side": r.get("label_hi"), "n_eval": r["n_eval"],
           "setting": s.get("name", "default")}
    if r["found"]:
        out.update(x_star=r["x_star"], bracket_width=abs(r["hi"] - r["lo"]), lo=r["lo"], hi=r["hi"])
    return out


def boundaries_from_scan(rows, p):
    pr = sorted([r for r in rows if r["parameter"] == p], key=lambda r: r["value"])
    return [(a["value"], b["value"]) for a, b in zip(pr, pr[1:]) if a["fate"] != b["fate"]]


def classes_of(rows, p):
    pr = sorted([r for r in rows if r["parameter"] == p], key=lambda r: r["value"])
    out = {}
    for lab in ("invalid", "recovered", "persistent", "unsettled"):
        vs = [r["value"] for r in pr if r["fate"] == lab]
        if vs:
            out[lab] = (min(vs), max(vs), len(vs))
    return out


def main() -> None:
    allrows, bounds_rows = [], []
    default = {"name": "default"}

    # ---- stage 1: fine scans over the full registered range
    vg = [float(x) for x in np.arange(20.0, 100.0 + 1e-9, 1.0)]
    kg = [round(float(x), 4) for x in np.arange(0.2, 2.0 + 1e-9, 0.025)]
    scan = T.pmap(scan_job, [("V_G", v, default) for v in vg] + [("K_G", v, default) for v in kg], workers=6)
    allrows += scan
    jobs = []
    for p in ("V_G", "K_G"):
        for lo, hi in boundaries_from_scan(scan, p):
            jobs.append((p, lo, hi, default, "boundary"))
    # ---- the other parameters with a class change inside their bounds (from the one-parameter scan)
    op = list(csv.DictReader(open(T.HERE / "one_parameter_sensitivity.csv")))
    others = ("k_Ad", "r7", "k_Cy", "k_off")
    for p in others:
        pr = sorted([r for r in op if r["parameter"] == p and r["status"] in ("ok", "invalid")], key=lambda r: float(r["value"]))
        lab = lambda r: "invalid" if r["status"] != "ok" else r["fate"]  # noqa: E731
        for a, b in zip(pr, pr[1:]):
            if lab(a) != lab(b):
                jobs.append((p, float(a["value"]), float(b["value"]), default, "boundary_other"))
    res = T.pmap(bisect_job, jobs, workers=6)
    bounds_rows += res
    print("stage 1: boundaries found:", [(r["parameter"], r["label_low_side"], r["label_high_side"], r.get("x_star")) for r in res])

    star = {}
    for r in res:
        if r["analysis"] == "boundary" and r["found"]:
            star.setdefault(r["parameter"], []).append(r)
    # ---- stage 2: approach to the recovered/persistent boundary
    pj = []
    for p, lst in star.items():
        rp = [r for r in lst if {r["label_low_side"], r["label_high_side"]} == {"recovered", "persistent"}]
        for r in rp:
            xs = r["x_star"]
            rec_side = +1 if r["label_high_side"] == "recovered" else -1       # direction (in value) that leads to 'recovered'
            for d in DELTAS:
                for side, sign in (("recovered side", rec_side), ("persistent side", -rec_side)):
                    pj.append((p, xs * (1 + sign * d), default, "approach", {"side": side, "delta_rel": d, "x_star": xs}))
    allrows += T.pmap(point_job, pj, workers=6)
    print("stage 2: approach points:", len(pj))

    # ---- stage 3: dependence on numerical settings (V_G and K_G, recovered/persistent boundary)
    variants = [dict(name=n, solver=s) for n, s in SOLVERS.items()] + [dict(name=n, fate=f) for n, f in FATES.items()] \
        + [dict(name=n, baseline_tol=t) for n, t in BASETOLS.items()]
    jobs3 = []
    for p, lst in star.items():
        for r in [r for r in lst if {r["label_low_side"], r["label_high_side"]} == {"recovered", "persistent"}]:
            lo, hi = r["x_star"] * (1 - 1e-3), r["x_star"] * (1 + 1e-3)
            for v in variants:
                jobs3.append((p, lo, hi, v, "boundary_numerics"))
    res3 = T.pmap(bisect_job, jobs3, workers=6)
    bounds_rows += res3
    print("stage 3: numerical-settings variants:", len(res3))

    # ---- stage 5: context, other documented protocols
    jobs5, scan5 = [], []
    for proto in ("A", "B"):
        s = {"protocol": proto, "name": f"protocol {proto}"}
        scan5 += [("V_G", v, s) for v in np.arange(20.0, 100.0 + 1e-9, 4.0)] + [("K_G", round(float(v), 4), s) for v in np.arange(0.2, 2.0 + 1e-9, 0.1)]
    sc5 = T.pmap(scan_job, scan5, workers=6)
    for r in sc5:
        r["analysis"] = "protocol_context_scan"
    allrows += sc5
    ref_by_proto = {}
    for proto in ("A", "B"):
        c = T.case({}, light=True, protocol=proto)
        ref_by_proto[proto] = c["fate"]
        allrows.append({"analysis": "protocol_context_reference", "parameter": "(Reference)", "value": None, "protocol": proto, "fate": c["fate"], "label": c["fate"]})
        for p in ("V_G", "K_G"):
            for lo, hi in [(a["value"], b["value"]) for a, b in zip(*(lambda pr: (pr, pr[1:]))(sorted([r for r in sc5 if r["parameter"] == p and r["protocol"] == proto], key=lambda r: r["value"]))) if a["fate"] != b["fate"]]:
                jobs5.append((p, lo, hi, {"protocol": proto, "name": f"protocol {proto}"}, "boundary_protocol_context"))
    res5 = T.pmap(bisect_job, jobs5, workers=6)
    bounds_rows += res5
    print("stage 5: protocol context boundaries:", [(r["protocol"], r["parameter"], r["label_low_side"], r["label_high_side"], r.get("x_star")) for r in res5], "| Reference fate:", ref_by_proto)

    T.write_csv(T.HERE / "threshold_scan.csv", allrows)
    T.write_csv(T.HERE / "threshold_boundaries.csv", bounds_rows)
    print("wrote threshold_scan.csv:", len(allrows), "rows; threshold_boundaries.csv:", len(bounds_rows), "rows")


if __name__ == "__main__":
    main()

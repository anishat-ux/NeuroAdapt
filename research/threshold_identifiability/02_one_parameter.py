"""Part 2: one-parameter sensitivity of all 16 adjustable parameters on the primary protocol.

For each parameter, alone (all others at Reference):
  * "standard" points: Reference x {0.5, 0.8, 0.9, 0.95, 1.05, 1.1, 1.2, 1.5} (those inside the registered bounds);
  * "range" points: 17 values from the lower to the upper registered bound (log-spaced for log-scale parameters).
No parameter is excluded because an earlier probe found it inert.

Writes `one_parameter_sensitivity.csv` (one row per run) and `one_parameter_summary.csv` (one row per parameter).
Effect size = |change| / max(|Reference value|, the output's floor): a change in a quantity that is ~0 at Reference is not
turned into a huge percentage. Classes (a convention, stated in the report): negligible < 1%; moderate 1% to < 25%;
substantial >= 25% or any qualitative change (label change or no stable resting baseline).

Run:  .venv/bin/python research/threshold_identifiability/02_one_parameter.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tia_common as T  # noqa: E402

STD = (0.5, 0.8, 0.9, 0.95, 1.05, 1.1, 1.2, 1.5)
NEGLIGIBLE, SUBSTANTIAL = 0.01, 0.25
SOLVER_NOISE = 1e-4          # solver-level noise floor seen in 01_baseline.py is below this for every output


def jobs():
    out = []
    for p in T.PARAMS:
        seen = {}
        for m in STD:
            for v in T.param_values(p, [m]):
                seen[v] = ("standard", m)
        for v in T.range_grid(p, 17):
            if all(abs(v - u) > 1e-9 * max(abs(v), abs(u), 1e-12) for u in seen) and abs(v - T.REF[p]) > 1e-12 * max(abs(v), 1e-12):
                seen[v] = ("range", v / T.REF[p] if T.REF[p] else float("nan"))
        out += [(p, v, d, m) for v, (d, m) in sorted(seen.items())]
    return out


def run_job(j):
    p, v, design, mult = j
    c = T.case({p: v})
    m = T.metrics(c)
    row = {"parameter": p, "value": v, "multiplier": mult, "design": design, "status": c["status"], "reason": c.get("reason", ""),
           "label": T.label(c), "fate": c.get("fate", ""), "recovery_status": T.recovery_status(c), "baseline_class": c.get("baseline_class", ""),
           "hash_exact": (c.get("hash_exact") or "")[:16], "warnings": "; ".join(c.get("warnings", []))[:120]}
    if c["ok"]:
        b = c["baseline"]
        row.update({f"rest_{n}": b[n] for n in ("G", "U", "S", "R", "Mr", "Cy", "Ca", "D", "W1", "W2", "N1", "N2")})
    row.update({k: m[k] for k in T.KEYS})
    return row


def monotonic(vals, ys, key):
    """'increasing' | 'decreasing' | 'flat' | 'non-monotonic' for valid points sorted by parameter value (steps below the
    solver noise floor count as flat; censored recovery times are skipped)."""
    pts = [(v, y) for v, y in zip(vals, ys) if y is not None]
    if len(pts) < 3:
        return "n/a (too few valid points)"
    scale = max(abs(pts[0][1]), T.FLOORS[key])
    steps = [(b[1] - a[1]) / scale for a, b in zip(pts, pts[1:])]
    signs = {np.sign(s) for s in steps if abs(s) > SOLVER_NOISE}
    return "flat" if not signs else ("increasing" if signs == {1} else ("decreasing" if signs == {-1} else "non-monotonic"))


def main() -> None:
    ref_case = T.case({})
    ref = T.metrics(ref_case)
    ref_label = T.label(ref_case)
    rows = T.pmap(run_job, jobs(), workers=6)
    for r in rows:
        for k in T.KEYS:
            d, rel = T.rel_effect(k, r[k], ref[k])
            r[f"{k}__abs_change"], r[f"{k}__rel_change"] = d, rel
        r["qualitative_change"] = r["label"] != ref_label
    T.write_csv(T.HERE / "one_parameter_sensitivity.csv", rows)

    summ = []
    for p in T.PARAMS:
        pr = sorted([r for r in rows if r["parameter"] == p], key=lambda r: r["value"])
        row = {"parameter": p, "reference_value": T.REF[p], "lower_bound": T.BOUNDS[p][0], "upper_bound": T.BOUNDS[p][1], "n_runs": len(pr),
               "n_invalid": sum(r["status"] != "ok" for r in pr)}
        for tag, ms in (("pm20", (0.8, 1.2)), ("pm50", (0.5, 1.5))):
            sel = [r for r in pr if r["design"] == "standard" and any(abs(r["multiplier"] - m) < 1e-9 for m in ms)]
            effs = {k: max([abs(r[f"{k}__rel_change"]) for r in sel if r[f"{k}__rel_change"] is not None] or [0.0]) for k in T.KEYS}
            top = max(effs, key=effs.get)
            qual = any(r["qualitative_change"] for r in sel)
            e = effs[top]
            row.update({f"{tag}_n_points": len(sel), f"{tag}_max_effect": e, f"{tag}_most_affected_output": top, f"{tag}_qualitative_change": qual,
                        f"{tag}_class": "substantial" if (qual or e >= SUBSTANTIAL) else ("moderate" if e >= NEGLIGIBLE else "negligible"),
                        f"{tag}_above_solver_noise": e > SOLVER_NOISE})
        full = [r for r in pr if r["status"] == "ok"]
        row["labels_over_range"] = "; ".join(sorted({r["label"] for r in pr}))
        for lab in sorted({r["label"] for r in pr}):
            vs = [r["value"] for r in pr if r["label"] == lab]
            row[f"range_{lab.replace(' ', '_').replace('(', '').replace(')', '')}"] = f"{min(vs):.6g} to {max(vs):.6g} ({len(vs)} points)"
        row["max_effect_over_full_range"] = max([abs(r[f"{k}__rel_change"]) for r in full for k in T.KEYS if r[f"{k}__rel_change"] is not None] or [0.0])
        for k in ("S_peak", "G_peak", "rec_h", "W1_Dmax", "Mr_peak_exc", "N1_peak"):
            row[f"monotonic_{k}"] = monotonic([r["value"] for r in full], [r[k] for r in full], k)
        summ.append(row)
    T.write_csv(T.HERE / "one_parameter_summary.csv", summ)
    print("runs:", len(rows), "| invalid:", sum(r["status"] != "ok" for r in rows), "| reference label:", ref_label)
    for s in summ:
        print(f"{s['parameter']:7s} +-20%: {s['pm20_class']:11s} max {s['pm20_max_effect']:.2e} ({s['pm20_most_affected_output']:11s}) qual={s['pm20_qualitative_change']!s:5s} | "
              f"+-50%: {s['pm50_class']:11s} max {s['pm50_max_effect']:.2e} | labels over range: {s['labels_over_range']}")


if __name__ == "__main__":
    main()

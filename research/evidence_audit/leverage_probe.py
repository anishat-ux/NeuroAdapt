"""READ-ONLY model-leverage probe for the evidence audit.

Question answered: under the frozen Reference and the locked primary protocol (A-secondary), how much does each ADJUSTABLE
model parameter move the simulated outcomes? This tells us where literature evidence could matter at all.

It changes nothing: it calls the frozen engine through `app.core.engine_bridge.run` on in-memory copies of a Custom Brain
profile, writes only the CSV files next to this script, and never touches `profiles/`, `results/` or any model file.
The values tried are probes (x0.7 and x1.5 of the Reference value, clipped to the registered range). They are NOT proposed
parameter values and carry no biological meaning.

Run:  .venv/bin/python research/evidence_audit/leverage_probe.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from app.core import engine_bridge as eb  # noqa: E402
from app.core import profiles as PR  # noqa: E402


def run(param: str, value: float) -> eb.RunResult:
    return eb.run(PR.custom_brain().with_values({param: float(value)}).request())


def row(param: str, mult: float, value: float, r: eb.RunResult, ref: eb.RunResult) -> dict:
    if not r.ok:
        return {"parameter": param, "multiplier": mult, "value": value, "run_ok": False, "note": "; ".join(r.errors)[:160]}
    o, o0 = r.outcomes, ref.outcomes
    t, t0 = r.recovery["overall"]["t_rec"], ref.recovery["overall"]["t_rec"]
    pct = lambda a, b: None if not b else 100.0 * (a - b) / b  # noqa: E731
    return {"parameter": param, "multiplier": mult, "value": value, "run_ok": True, "end_state": r.end_class.get("label"),
            "baseline_G": r.baseline["G"], "S_peak": o["S_peak"], "S_peak_change_pct": pct(o["S_peak"], o0["S_peak"]),
            "G_peak": o["G_peak"], "G_peak_change_pct": pct(o["G_peak"], o0["G_peak"]),
            "recovery_h": t, "recovery_status": "recovered" if t is not None else "censored",
            "recovery_change_pct": pct(t, t0) if (t is not None and t0 is not None) else None, "note": ""}


def main() -> None:
    ref = eb.run(PR.custom_brain().request())
    refv = PR.reference_values()
    rows = [dict(row("Reference", 1.0, 0.0, ref, ref), note="Reference")]
    for p in PR.MODEL_PARAMS:
        lo, hi = PR.bounds(p)
        for m in (0.7, 1.5):
            v = min(max(refv[p] * m, lo), hi)
            if v != refv[p]:
                rows.append(row(p, m, v, run(p, v), ref))
    cols = list(dict.fromkeys(k for r in rows for k in r))
    with (HERE / "model_leverage_probe.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    scan = []
    for p, vals in (("V_G", [60, 59, 58, 57, 56, 55.5, 55.3, 55.2, 55, 54, 52, 50, 48, 46, 44, 42, 40, 38, 36]),
                    ("K_G", [0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.72, 0.74, 0.75, 0.8, 1.0])):
        for v in vals:
            scan.append(row(p, round(v / refv[p], 4), float(v), run(p, float(v)), ref))
    cols = list(dict.fromkeys(k for r in scan for k in r))
    with (HERE / "model_threshold_scan.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(scan)
    print("wrote model_leverage_probe.csv and model_threshold_scan.csv;", len(rows), "probe rows,", len(scan), "scan rows")


if __name__ == "__main__":
    main()

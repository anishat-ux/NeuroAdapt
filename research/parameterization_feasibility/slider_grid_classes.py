"""For each adjustable slider, count how many of its actual slider positions lie in each model class when only that slider
is moved from the Reference (A-secondary). Uses the boundaries already found in research/threshold_identifiability/
threshold_boundaries.csv (one-parameter, bisected). Read-only; writes slider_grid_classes.csv here."""
from __future__ import annotations
import csv
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from app.core import controls as C  # noqa: E402

B = {}   # param -> sorted list of (x_star, label_low_side, label_high_side)
for r in csv.DictReader((ROOT / "research/threshold_identifiability/threshold_boundaries.csv").open()):
    if r["analysis"] in ("boundary", "boundary_other") and r["setting"] == "default":
        B.setdefault(r["parameter"], []).append((float(r["x_star"]), r["label_low_side"], r["label_high_side"]))
rows = []
for p in C.MODEL_CONTROL_PARAMS:
    opts = C.BY_PARAM[p].options()
    ref = C.BY_PARAM[p].default
    bl = sorted(B.get(p, []))
    def cls(x):
        if not bl:
            return "recovered"
        lab = bl[0][1]
        for xs, lo, hi in bl:
            if x > xs:
                lab = hi
        return lab
    counts = {}
    for x in opts:
        counts[cls(x)] = counts.get(cls(x), 0) + 1
    rows.append(dict(parameter=p, n_slider_positions=len(opts), reference=ref, slider_min=opts[0], slider_max=opts[-1],
                     boundaries="; ".join(f"{xs:.6g} ({lo}->{hi})" for xs, lo, hi in bl) or "none found",
                     positions_recovered=counts.get("recovered", 0), positions_persistent=counts.get("persistent", 0),
                     positions_invalid=counts.get("invalid", 0)))
with (HERE / "slider_grid_classes.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)

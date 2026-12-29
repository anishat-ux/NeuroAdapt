"""Read-only scan of the M_bias slider range on the locked primary protocol (A-secondary), Reference values for all other
parameters. Goes through the app's own request path (profiles.Profile.request -> engine_bridge.run); writes only
mbias_scan.csv next to this script. The values are probes of the slider range, NOT proposed parameter values."""
from __future__ import annotations
import csv
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from app.core import engine_bridge as eb, profiles as PR, controls as C  # noqa: E402

rows = []
ref = PR.custom_brain()                                   # unsaved working profile that starts at the Reference
for m in C.M_OPTIONS:                                     # exactly the slider's allowed values
    p = ref.with_values(M_bias=float(m))
    res = eb.run(p.request(PR.PRIMARY_PROTOCOL))
    o = res.outcomes if res.ok else {}
    rows.append(dict(M_bias=m, ok=res.ok, errors="; ".join(res.errors)[:120], end_class=(res.end_class or {}).get("label") if res.ok else "",
                     S_peak=o.get("S_peak"), G_peak=o.get("G_peak"), recovery_h=o.get("rec_overall"), warnings=len(res.warnings)))
with (HERE / "mbias_scan.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(r)

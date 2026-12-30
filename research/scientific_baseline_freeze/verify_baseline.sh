#!/bin/sh
# verify_baseline.sh — read-only integrity check for NeuroAdapt Baseline NAB-1.
# Re-hashes every file in the manifest and re-checks the certified scientific facts.
# Makes NO changes. Exit 0 if the baseline is intact, non-zero otherwise.
#
# Usage (from the repository root):
#   sh research/scientific_baseline_freeze/verify_baseline.sh

set -u
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT" || { echo "cannot cd to repo root"; exit 2; }

MANIFEST="research/scientific_baseline_freeze/baseline_content_manifest.txt"
PY=".venv/bin/python"
fail=0

echo "== 1. Content-hash check against the manifest =="
# Each manifest data line is: <sha256>  <path>. Comment/blank/section lines are skipped.
while IFS= read -r line; do
  case "$line" in
    ''|\#*|'## '*) continue ;;
  esac
  sum=$(printf '%s' "$line" | awk '{print $1}')
  path=$(printf '%s' "$line" | awk '{$1=""; sub(/^  */,""); print}')
  [ -z "$sum" ] && continue
  [ -z "$path" ] && continue
  if [ ! -f "$path" ]; then
    echo "  MISSING: $path"; fail=1; continue
  fi
  actual=$(shasum -a 256 "$path" | awk '{print $1}')
  if [ "$actual" != "$sum" ]; then
    echo "  CHANGED: $path"
    echo "    expected $sum"
    echo "    actual   $actual"
    fail=1
  fi
done < "$MANIFEST"
[ "$fail" -eq 0 ] && echo "  all manifest files match."

echo "== 2. Certified scientific facts =="
"$PY" - <<'EOF' || exit 3
import csv, collections, sys
ok = True

# 2a. all five profiles identical to Reference (0 changed settings)
try:
    from app.core import profiles as P
    allp = P.load_primary_all()
    bad = []
    for pr in allp:
        k = getattr(pr, 'key', getattr(pr, 'name', '?'))
        s = pr.settings if hasattr(pr, 'settings') else {}
        if len(s) != 0:
            bad.append((k, len(s)))
    if bad:
        print("  PROFILES NOT IDENTICAL:", bad); ok = False
    else:
        print("  profiles: all 5 identical to Reference (0 changed settings).")
except Exception as e:
    print("  PROFILE CHECK ERROR:", e); ok = False

# 2b. matrix: 68 rows, 4x17, 0 A/B, 0 numeric estimates, dist C1/D6/E61
try:
    f = 'research/disorder_specific_parameter_calibration/disorder_parameter_calibration_matrix.csv'
    R = list(csv.DictReader(open(f, newline='')))
    dist = collections.Counter(r['class'] for r in R)
    ab = sum(1 for r in R if r['class'] in ('A', 'B'))
    num = sum(1 for r in R if r['proposed_numeric_estimate'] not in ('none', ''))
    dis = collections.Counter(r['disorder'] for r in R)
    params = len(set(r['parameter'] for r in R))
    checks = [
        (len(R) == 68, f"rows={len(R)} (want 68)"),
        (all(v == 17 for v in dis.values()) and len(dis) == 4, f"disorders={dict(dis)}"),
        (params == 17, f"params/disorder={params}"),
        (ab == 0, f"A/B cells={ab} (want 0)"),
        (num == 0, f"numeric estimates={num} (want 0)"),
        (dict(dist) == {'C': 1, 'D': 6, 'E': 61}, f"dist={dict(dist)} (want C1 D6 E61)"),
    ]
    for good, msg in checks:
        if not good:
            print("  MATRIX FAIL:", msg); ok = False
    if all(g for g, _ in checks):
        print("  matrix: 68 rows, 4x17, 0 A/B, 0 numeric, C1/D6/E61.")
except Exception as e:
    print("  MATRIX CHECK ERROR:", e); ok = False

# 2c. proposed values: every disorder == reference, all not_calibrated
try:
    f = 'research/disorder_specific_parameter_calibration/proposed_profile_parameter_values.csv'
    PV = list(csv.DictReader(open(f, newline='')))
    mis = [(r['parameter'], c) for r in PV
           for c in ('bd_inspired', 'mdd_inspired', 'scz_inspired', 'adhd_inspired')
           if r[c] != r['reference_value']]
    allnc = all(r['status'] == 'not_calibrated' for r in PV)
    if mis or not allnc:
        print("  PROPOSED-VALUES FAIL: mismatches", mis, "all_not_calibrated", allnc); ok = False
    else:
        print("  proposed values: all disorder columns == Reference; all not_calibrated.")
except Exception as e:
    print("  PROPOSED-VALUES CHECK ERROR:", e); ok = False

sys.exit(0 if ok else 4)
EOF
rc=$?
[ "$rc" -ne 0 ] && fail=1

echo "== 3. reference.yaml fingerprint =="
if command -v md5 >/dev/null 2>&1; then
  echo "  reference.yaml md5: $(md5 -q configs/reference.yaml)  (expected 3bd485bd24de5430160ef8327dd36dbd)"
elif command -v md5sum >/dev/null 2>&1; then
  echo "  reference.yaml md5: $(md5sum configs/reference.yaml | awk '{print $1}')  (expected 3bd485bd24de5430160ef8327dd36dbd)"
fi

echo ""
if [ "$fail" -eq 0 ]; then
  echo "RESULT: BASELINE NAB-1 INTACT."
  exit 0
else
  echo "RESULT: BASELINE INTEGRITY FAILURE — see messages above. Do not proceed; re-declare or revert."
  exit 1
fi

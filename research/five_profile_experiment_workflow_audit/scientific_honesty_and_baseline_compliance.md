# Scientific honesty and NAB-1 compliance

Read-only. The NAB-1 verifier was run (it is read-only); no frozen file or manifest was changed.

## NAB-1 verification (run this stage)

`sh research/scientific_baseline_freeze/verify_baseline.sh` → **"BASELINE NAB-1 INTACT"**, exit 0:
- All manifest files match their recorded SHA-256.
- Profiles: all 5 identical to Reference (0 changed settings).
- Matrix: 68 rows, 4×17, **0 A/B**, 0 numeric, **C1 / D6 / E61**.
- Proposed values: all disorder columns == Reference; all `not_calibrated`.
- `reference.yaml` md5 `3bd485bd24de5430160ef8327dd36dbd` (expected).

## Required confirmations

| Requirement | Status | Evidence |
|---|---|---|
| Frozen Reference config unchanged | ✅ | md5 matches; `git log` shows no change since initial commit; `save_primary` locks it |
| All five profiles consistent with the freeze | ✅ | live `load_primary_all()` → 0 changed settings each; verifier profile check |
| Corrected calibration matrix authoritative | ✅ | `disorder_parameter_calibration_matrix.csv` hashed in the manifest; verifier matches |
| Classification A=0, B=0, C=1, D=6, E=61 | ✅ | verifier recomputed the distribution and matched |
| No unsupported disorder-specific numbers introduced | ✅ | proposed-values table all `not_calibrated`; disorder JSONs have 0 changed values |
| Scientific caveats visible | ✅ (code-level) | `clinically_validated: False`; `parameterization_status`; diagnosis-word guard; Explore/Calcium notes; "not a biologically normal brain" framing |

## Does the app distinguish the four claim levels?

**Verified (code-level):**
- **Mathematical simulation outputs:** stored series/metrics, labeled normalized (resting=1), model hours.
- **Exploratory profile configurations:** `hypothetical=True`, `parameterization_status`, `comparison_group="exploratory"` for Custom/altered runs.
- **Published biological evidence:** confined to the research record (evidence matrices, `source_verification_log.md`), not asserted as model calibration.
- **Validated clinical findings:** explicitly none — `clinically_validated: False` everywhere; no diagnosis labels on profiles.
The app does not present simulation differences as disease mechanisms or clinical predictions (and currently there are no differences, by design).

## Note on downstream count references

A prior consistency pass updated the authoritative sub-counts to **C1/D6/E61** (headline unchanged: 0 of 68 defensibly calibrated). Implementation of this workflow must not reintroduce the superseded 6C/4D/58E or interim 3C/5D/60E counts into any user-facing material.

## Status classification

- **Verified:** NAB-1 intact; Reference frozen; five profiles compliant; matrix authoritative with the corrected distribution; no unsupported values; caveats present in code; four claim levels distinguished.
- **Recommended next step:** keep NAB-1 `verify_baseline.sh` as a pre-merge gate for any implementation stage (acceptance criterion in the plan).
- **No failures found.** No frozen artifact required investigation.

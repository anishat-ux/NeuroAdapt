# Implementation gap analysis

Consolidated status for the five-brain workflow. Legend: **V** verified working · **P** partially implemented · **M** missing · **U** unverified (not demonstrable this stage).

## Capability matrix

| # | Capability | Status | Notes |
|---|---|---|---|
| 1 | Reference is the central, locked baseline | **V** | consistent use; config frozen/unchanged |
| 2 | Reference user-facing name "Typical (Normal) Neural-System Baseline" | **P** | mathematical-baseline framing present; exact string to set in `reference.json` name/description (text only) |
| 3 | Five profiles exist and are selectable | **V** | 5 JSON presets + Custom Brain in the selectbox |
| 4 | Four disorder profiles identical to Reference | **V** | 0 changed settings each; NAB-1 compliant |
| 5 | Profiles independently identifiable despite identical values | **V** | identity via key/name/kind in records |
| 6 | Exploratory status communicated | **V/P** | enforced in code; confirm judge-facing wording |
| 7 | 16 model-parameter sliders, registry bounds/units | **V** | `controls.CONTROLS`; assertion locks to engine whitelist |
| 8 | M_bias control | **V/P** | adjustable in Custom Brain / Experiments only, by design (no Explore slider) |
| 9 | Values routed + validated into engine | **V** | `ADJUSTABLE_MODEL_PARAMS` guard |
| 10 | Custom Brain save/run independent | **V** | separate dir; `run_experiment` path |
| 11 | Custom Brain cannot overwrite official profile | **V** | key-collision + Reference-lock guards |
| 12 | Return to original preset without loss | **V** | `_reset`; edits only in session state |
| 13 | Run five independent experiments | **V** | `run_all_primary` + single-run; tested |
| 14 | Independent write-once records, full snapshot/metrics/series/version/sha256 | **V** | schema `neuroadapt-experiment/1` |
| 15 | No overwrite between experiments | **V** | `_commit` refuses existing id |
| 16 | Saved results survive slider/profile change | **V** | snapshot isolation |
| 17 | Individual Results: identity/params/metrics/graphs | **V** | from saved output |
| 18 | Reopen after navigation | **V** | `load_experiment` |
| 19 | Reopen after app restart | **U** | by design + tests; production store empty, so not demonstrated on real data |
| 20 | Saved graphs from saved output (not live sliders) | **V** | key correctness property holds |
| 21 | Compare five saved experiments | **V** | `build_set`, overlay, metric table |
| 22 | Subset comparison (<5) | **V** | multiselect view; `len>1` |
| 23 | Per-series profile identification | **V** | `comparison.labels()` |
| 24 | Detect incompatible protocols | **V** | `same_protocol`/`same_grid` |
| 25 | No silent rerun / no live-slider substitution in comparison | **V** | reads saved records only |
| 26 | NAB-1 compliance + caveats | **V** | verifier intact; claim levels distinguished |

## The real gaps (small)

Most of the target workflow is **already implemented and verified**. The genuine gaps are presentation/wording and verification-coverage, not missing engine capability:

1. **G1 (text):** set the Reference display name to communicate "Typical (Normal) Neural-System Baseline" while retaining the "mathematical baseline, not a validated healthy brain" caveat — in `profiles/primary/reference.json` name/description only, no value change.
2. **G2 (UX clarity):** ensure the comparison view prominently shows (a) the protocol-incompatibility warning when present, and (b) an "all five currently identical by design" note so overlapping series are read correctly.
3. **G3 (UX clarity):** confirm the single-experiment Results view presents a compact metrics table + per-figure "normalized (resting=1), model hours" captions.
4. **G4 (consistency):** keep user-facing materials on the corrected count framing (headline "0 of 68"; sub-counts C1/D6/E61); do not reintroduce superseded counts.
5. **G5 (verification only):** produce real saved records to demonstrate reopen-after-restart on actual data (item 19) — a test/demo artifact, not a code change.
6. **G6 (labeling nuance):** make explicit, where the "17 adjustable parameters" claim appears, that 16 are Explore sliders and M_bias is Custom-Brain-only.

No P0 functional defect (missing run/save/compare capability) was found.

## What is explicitly NOT a gap

- Overwrite protection, snapshot isolation, integrity hashing, write-once storage, protocol-incompatibility detection, subset comparison, and NAB-1 compliance are all present and verified.

# Final workflow verification

Verification of the complete intended user workflow after the G1–G6 changes. Checks were run read-only against temporary/demo stores; production `results/experiments/` stayed empty and untouched.

## A. Select a profile — VERIFIED
- `profiles.PRIMARY_KEYS` exposes all five; `saved_experiments._options()` lists the five + "Custom Brain (new, starts from the Reference)" in the selectbox.
- Reference now displays as "Reference — Typical (Normal) Neural-System Baseline" (verified via `load_reference().name`).

## B. Adjust parameters — VERIFIED
- 16 process-grouped model sliders + M_bias render on Explore (altered condition) and in Custom Brain; bounds/units from the registry (`controls.Control.bounds`→`REGISTRY[param].sample_range`).
- `controls` assertion `MODEL_CONTROL_PARAMS == eb.ADJUSTABLE_MODEL_PARAMS` still holds (import succeeded).
- Simulation receives selected values via `RunRequest`; `engine_bridge` rejects non-adjustable overrides.
- Official profiles cannot be overwritten: Reference is locked in `save_primary`; `save_custom` rejects primary keys and diagnosis names. (Covered by `test_profiles.py`, all passing.)

## C. Run experiments — VERIFIED
- Single-run ("Run this profile and save" → `run_experiment`) and run-all ("Run all five primary profiles" → `run_all_primary`).
- Demo (store `/tmp/neuroadapt_demo_store`): five records, **unique IDs**, all `completed`, write-once (`_commit` refuses existing ids).

## D. Open individual results — VERIFIED
- Each of the five reopened via `load_experiment`, with `series_sha256` re-verified on load.
- Saved parameter snapshot, metrics (`outcomes`/`recovery`/`end_class`), and graphs are rendered from the **saved series**, not current sliders (the key correctness property; enforced because `load_experiment` rebuilds `RunResult` from disk).

## E. Compare experiments — VERIFIED
- `build_set` on the five demo ids: n=5, `same_protocol=True`, `reference_index=0`, `identical_trajectories=True`.
- Reference distinguished (grey-dashed by `kind`); each series labeled with its profile name; metrics table shows raw value + Δ-from-Reference.
- Identical configuration explained by the updated `NOT_PARAMETERIZED_NOTE` (NAB-1 framing + counts) and the identical-trajectories info box.
- Protocol-incompatibility path present (`same_protocol` → error, table-only). Subset comparison present (`exploratory_comparison_view`, multiselect, `len>1`).

## F. Restart and reopen — VERIFIED
- A **fresh Python process** (simulating app restart) pointed at the demo store listed all 5 records (`problems=[]`), reopened each, and rebuilt a valid comparison (`cs.ok=True`). Persistence across restart confirmed on real on-disk records.

## Status classification
- **Implemented and verified:** A, B, C, D, E, F (all workflow steps).
- **Implemented but not fully verified in a live browser this stage:** the Streamlit click-through (buttons/radios) — verified at the engine/store/comparison API level and by the existing UI/persistence tests, and the app boots headless (HTTP 200). A full Playwright click-through remains an optional extra check.
- **Not changed:** comparison calculations, metric definitions, model behavior.

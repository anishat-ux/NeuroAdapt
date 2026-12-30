# Recommended implementation plan

Staged plan prioritizing the user's objective (run → save → results → compare for five profiles + Custom Brain). Because the core workflow is already implemented and verified, most stages are **confirmation + small presentation/wording work**, not new engine development. **Do not begin until explicitly approved.**

Global constraints for every stage: no change to model code/equations, parameter registry, bounds/values, official profile *values*, `reference.yaml`, frozen baseline files, or existing records. Run `verify_baseline.sh` before and after each stage.

---

## Stage A — Official profiles and Reference selection
- **Goal:** clear Reference baseline label + four identifiable disorder presets with correct caveats.
- **Files likely affected:** `profiles/primary/reference.json` (name/description text only), possibly `profiles/primary/<disorder>.json` description text; display in `app/views/saved_experiments.py` (labels only).
- **Dependencies:** none.
- **Acceptance criteria:** Reference reads "Reference — Typical (Normal) Neural-System Baseline" with the mathematical-baseline caveat adjacent; four disorder profiles show "-inspired" + exploratory status; **all five parameter value sets unchanged (0 changed vs Reference)**; NAB-1 verifier still INTACT.
- **Tests:** `tests/test_profiles.py`; a new assertion that disorder profiles remain 0-changed; verifier.
- **Risks:** editing a JSON could accidentally touch a value → mitigate by diffing `changed_vs_reference` before/after.
- **Scientific approval needed:** YES (any profile text that could imply calibration).

## Stage B — Parameter controls and Custom Brain
- **Goal:** confirm complete controls, registry bounds/units, Custom Brain save without overwrite; clarify M_bias scope.
- **Files likely affected:** `app/ui/param_ui.py`, `app/views/saved_experiments.py`, `app/views/experiment.py` (wording/labels only); no change to `controls.py` logic expected.
- **Dependencies:** A.
- **Acceptance criteria:** 16 Explore sliders + M_bias (Custom Brain/Experiments) all present with registry bounds/units; Custom Brain save blocked from primary keys and diagnosis names; reset restores preset; a visible note that M_bias is Custom-Brain-only.
- **Tests:** `tests/test_explorer.py`, `tests/test_profiles.py`; UI test that `save_custom` rejects a primary-colliding name and a diagnosis name.
- **Risks:** accidental bounds edit → forbidden; assert `MODEL_CONTROL_PARAMS == ADJUSTABLE_MODEL_PARAMS` stays true.
- **Scientific approval needed:** NO (unless wording).

## Stage C — Five independent experiment runs
- **Goal:** confirm run-each-separately and run-all-five produce five independent records.
- **Files likely affected:** none expected (logic exists); possibly `saved_experiments.py` button copy.
- **Dependencies:** A, B.
- **Acceptance criteria:** five records, unique ids, write-once, full snapshot/metrics/series/sha256; single-run and run-all both work; production data never overwritten.
- **Tests:** `tests/test_experiment_store.py`; a temp-store end-to-end run (as performed in this audit).
- **Risks:** writing to production store during testing → always use `NEUROADAPT_RESULTS_DIR` temp dir.
- **Scientific approval needed:** NO.

## Stage D — Individual Results pages
- **Goal:** reopen saved experiments; show saved metrics/graphs; survive restart; add compact metrics table + unit captions (G3).
- **Files likely affected:** `app/ui/results_views.py`, `app/views/visualize.py`, `app/views/saved_experiments.py` (presentation).
- **Dependencies:** C.
- **Acceptance criteria:** saved graphs render from saved output (never live sliders); identity/params/metrics shown; reopen after navigation and after app restart verified on real records (G5); each figure captioned "normalized (resting=1), model hours."
- **Tests:** `tests/test_app_visualize.py`, `tests/test_comparison.py` (metrics); a persistence test that writes a record, restarts a fresh process, and reloads it.
- **Risks:** a refactor could couple rendering to widget state → add a regression test asserting saved-render ignores session values.
- **Scientific approval needed:** NO (unless caption wording).

## Stage E — Five-experiment comparison
- **Goal:** confirm five-way + subset comparison; surface incompatibility warning and "all five identical by design" note (G2).
- **Files likely affected:** `app/views/saved_experiments.py`, `app/ui/results_views.py` (presentation); `app/core/comparison.py` only if a warning surface is missing (verify first).
- **Dependencies:** D.
- **Acceptance criteria:** select five (or a subset), overlay the 8 panels, metric table with vs-Reference deltas, per-series labels; protocol/grid incompatibility warned before plotting; identical-series note shown; comparison reads only saved records.
- **Tests:** `tests/test_comparison.py`; a test that mixed-protocol sets set `same_protocol=False` and the view warns.
- **Risks:** silently overlaying incompatible protocols → covered by `same_protocol` check; keep it.
- **Scientific approval needed:** NO (unless the identical-series wording).

## Stage F — Full verification
- **Goal:** automated + UI + persistence + comparison + scientific-integrity checks green.
- **Files likely affected:** `tests/` additions only.
- **Dependencies:** A–E.
- **Acceptance criteria:** full suite (911+) passes; new persistence/restart and incompatibility tests pass; `verify_baseline.sh` INTACT; protected-file hashes unchanged; a headless Playwright/UI smoke of the run→save→results→compare path.
- **Tests:** full `pytest`; `verify_baseline.sh`; optional Playwright UI run on a temp store.
- **Risks:** UI tests writing to production → enforce temp `NEUROADAPT_RESULTS_DIR`.
- **Scientific approval needed:** YES for final sign-off (confirm no claim drift, counts correct).

---

## Sequencing rationale
A→B→C→D→E→F matches the user's workflow and the task's Stage A–F. Because the engine/storage/comparison already work, the critical-path effort is **presentation/wording (G1–G4, G6) and verification coverage (G5)** rather than new functionality — lowering risk. Every stage keeps NAB-1 and the frozen Reference untouched.

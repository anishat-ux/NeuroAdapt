# Five-experiment comparison audit

Read-only. Comparison logic verified in `app/core/comparison.py`, by the 126-test subset (incl. `tests/test_comparison.py`), and by the temp-store five-run.

## Can the app compare the five saved experiments?

**Verified — yes.** `comparison.build_set(ids)` loads the selected saved records and returns a `ComparisonSet` (experiments, problems, `same_protocol`, `same_grid`, identical-trajectory flag, `ref`). UI: `saved_experiments.py` view `"Compare all five experiments"`; `latest_primary(rows)` / `primary_batches(rows)` select the five most recent primary experiments (or a batch).

| Intended capability | Status | Evidence |
|---|---|---|
| Select Reference + 4 disorder experiments | Verified | `latest_primary()`/`primary_batches()` gather the five primary ids; Reference set as `ref` |
| Display graphs together | Verified | `results_views._graphs(exps, ...)` overlays the 8 `PANELS` across selected experiments |
| Compare quantitative metrics | Verified | `comparison_rows(cs)` + `experiment_metrics()` build a metric table; `difference()` gives vs-Reference deltas |
| Identify which profile is which series | Verified | `comparison.labels()` label each series by profile name (+ time); legend per experiment |
| Inspect saved parameters per experiment | Verified | each record's `profile_snapshot`/`changed_vs_reference` available in the comparison view |
| Detect incompatible protocols | Verified | `build_set` computes `same_protocol` from each record's `request.protocol`+`sample_dt`; `ComparisonSet.ok` is false if protocols differ — the view can warn before plotting |
| Based on saved records, not live sliders | Verified | `build_set` reads only stored experiments; current widgets are not used |
| No silent rerun | Verified | comparison never calls the engine; it reads saved series |

## Subset comparison (fewer than five)

**Verified — supported.** `build_set` works for any `len(exps) > 1`; the separate view `"Compare selected experiments"` uses a multiselect so the user can compare an arbitrary subset. `ComparisonSet.ok` requires ≥1 experiment and a single protocol.

## Graph types that cannot be meaningfully overlaid

- **Protocol-incompatible runs:** overlaying experiments with different pulse protocols or sample grids is flagged (`same_protocol`/`same_grid` false) because the time axes/inputs differ; the comparison should warn rather than imply a like-for-like difference. This is handled.
- **Exploratory vs primary mixing:** a Custom Brain or altered-condition run (group `exploratory`) overlaid on primaries is allowed but is not a "five official profiles" comparison; labels/`comparison_group` keep them distinguishable.
- **Identical-series case (current reality):** because all five profiles are identical, every panel's five series coincide exactly (`identical trajectory hash` flag is true). This is correct and expected, not a rendering fault — the comparison's value here is proving the workflow and providing the honest baseline.

## Status classification

- **Verified existing:** five-experiment and subset comparison from saved records; overlaid graphs; metric table with vs-Reference deltas; per-series profile identification; protocol/grid incompatibility detection; no silent rerun; identical-series handled honestly.
- **Partially implemented / to confirm at implementation:** that the incompatibility warning is surfaced prominently in the UI before plotting (logic exists; confirm the view renders it), and that the "all five identical" note appears on the comparison so judges read overlap correctly.
- **Do not:** modify comparison code or the UI in this stage.

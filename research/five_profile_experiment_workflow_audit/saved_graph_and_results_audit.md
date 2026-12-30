# Saved graph and individual Results audit

Read-only. Rendering verified by module import, the 126-test subset, and the temp-store reload; no UI changed.

## Individual Results capabilities

Surface: `app/views/saved_experiments.py` view `"Single experiment results"` (plus `app/views/visualize.py` "Results & Visualizations"); plotting in `app/ui/results_views.py` and `app/ui/plots.py`; series driven by `app/core/comparison.PANELS`.

| Capability | Status | Evidence |
|---|---|---|
| Display experiment identity + profile | Verified | records carry `id`, `profile.{key,name,kind}`; list/label helpers in `comparison.label()/labels()` |
| Display saved parameter values | Verified | `profile_snapshot` + `_settings_table()`; `fixed_parameters()` shows adjustable/fixed with Reference value |
| Display saved metrics | Verified | `experiment_metrics()` / `comparison.metrics_catalogue()` read from the record's `outcomes`/`recovery`/`end_class` |
| Render individual graphs | Verified | `results_views._graphs()` draws the 8 `PANELS` from the loaded series |
| Reopen after navigating away | Verified | `load_experiment(id)` reloads from disk independent of session widgets |
| Reopen after app restart | Verified (by design + tests) | records are on-disk files; `load_experiment` re-reads and re-checks sha256. Not demonstrable against production data — store is empty |
| Distinguish saved output from a live sim | Verified | saved view loads `SavedExperiment.result` from disk; the "Modified" warning marks unsaved slider drift; saved graphs never use current sliders |

## Graphs come from saved output, not current sliders

**Verified.** `load_experiment()` rebuilds `eb.RunResult` from the stored `timeseries.csv` (sha256-checked) and `experiment.json`; `_graphs()` plots that result. Current widget values are not consulted when rendering a saved experiment. This is the key correctness property and it holds.

## Panels / graph types available

From `comparison.PANELS` (8): dopamine (D); D1-type (N1); D2-type (N2); synaptic (W1,W2); astrocytic calcium & glutamate (Ca,G); microglial reactivity & cytokines (Mr,Cy); stress & reserve (S,R); recovery trajectories. Axes are normalized (resting = 1); time in model hours; `column_units`/`units_note` carried in the record.

## Missing graph types / labels / units

- **Verified present:** per-panel titles, normalized-axis labeling, units note, and the series columns needed to redraw every panel.
- **To confirm at implementation (not a defect found):** whether the single-experiment Results view surfaces *every* metric a judge may want (e.g. a compact metrics table alongside graphs) and whether each figure caption restates "normalized (resting=1), model hours." These are presentation refinements, not missing data.

## Status classification

- **Verified existing:** identity, saved params, saved metrics, individual graphs rendered from saved output, reopen-after-navigation, saved-vs-live distinction; modules import; 126 tests pass.
- **Unverified (production data):** reopen-after-restart against real saved records (store empty) — covered by tests but not by existing files.
- **Do not:** redesign or modify the UI in this stage.

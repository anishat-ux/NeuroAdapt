# Independent experiment storage audit

Read-only. Tested in a temporary store (`NEUROADAPT_RESULTS_DIR=/tmp/...`), cleaned up. Production `results/experiments/` was not touched.

## Can the app run and save five separate experiments?

**Verified — yes.** `app/core/experiment_store.run_all_primary()` ran all five profiles this stage, producing five independent `completed` records with unique IDs; `list_experiments()` returned 5, `problems=[]`; all `changed_vs_reference=0`. A single profile also saves independently via `run_experiment()` (UI: "Run this profile and save").

## Record contents vs the required fields

Each `experiment.json` (schema `neuroadapt-experiment/1`), verified in `run_experiment()`:

| Required | Present | Field |
|---|---|---|
| Unique experiment ID | ✅ | `id` = `<UTC timestamp>_<profile.key>_<uuid8>` |
| Profile identity | ✅ | `profile.{key,name,kind,hypothetical,parameterized}` |
| Experiment name | ✅ | profile `name` (+ optional `note`); batch via `batch_id` |
| Creation timestamp | ✅ | `run_started_utc`, `run_finished_utc` (ISO 8601) |
| Complete parameter snapshot | ✅ | `profile_snapshot` (immutable copy incl. `changed_vs_reference`) |
| Protocol + inputs | ✅ | `protocol_snapshot`, `request` |
| Output/time-series | ✅ | `timeseries.csv` (t, eps, 12 states, algebraic outputs; full float precision) |
| Quantitative metrics | ✅ | `outcomes`, `recovery`, `end_class`, `record`, `baseline` |
| Graph-ready data | ✅ | `timeseries.csv` + `series_columns`/`column_units` |
| Model/version metadata | ✅ | `model_version`, `deterministic`, `random_seed`, git state |
| Integrity info | ✅ | `series_sha256` (verified on load); files set read-only (0o444) |

Also recorded: `comparison_group` (+reason), `unsaved_modifications`, `units_note`, `warnings`, `errors`, `non_finite_replaced_by_null`.

## Does running one experiment overwrite another?

**Verified — no.** `_commit()` writes to a hidden `.tmp_<id>` dir then `os.rename`s into place, and **raises `StoreError` if the target exists** ("results are never overwritten"). Each run gets a fresh timestamp+uuid id. Files are chmod `0o444` after writing.

## Do saved results survive later slider changes / profile switches?

**Verified — yes.** `run_experiment()` takes `profile.snapshot()` (an independent copy) before running, so later edits cannot reach a stored run. The UI states: "Changing a slider afterwards never changes a saved experiment." `load_experiment()` rebuilds from disk and re-checks `series_sha256`.

## Sequence of five runs without manual file manipulation?

**Verified — yes.** One click ("Run all five primary profiles") executes the sequence via `run_all_primary()`, each from its saved file with frozen-Reference guards; or five single "Run this profile and save" clicks. No manual file work required.

## Status classification

- **Verified existing:** independent write-once records with full snapshots, metrics, series, version metadata and sha256 integrity; no overwrite; snapshot isolation from later edits; one-click five-run and single-run paths.
- **Unverified (by production data):** the production store is currently **empty (0 experiments)**, so persistence is confirmed by tests and temp-store runs, not by existing on-disk production records. (This is expected; `results/experiments/` is git-ignored.)
- **Do not:** modify or delete existing/production records.

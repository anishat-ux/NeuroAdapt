# Five-experiment workflow audit

Scope: does the code in the working tree support the intended workflow? Method: code reading (`app/core/profiles.py`, `experiment_store.py`, `comparison.py`, `app/views/saved_experiments.py`, `app/ui/results_views.py`) plus an end-to-end run using only temporary directories. The script is `workflow_check.py` in this folder (it writes only to a temporary directory; steps and output are reproduced below). The real `profiles/` folder was hashed before and after and did not change, and no `results/` directory was created.

Important context: **this workflow is in the local working tree only.** GitHub `main` (`5afae24`) does not contain `profiles/`, `profiles.py`, `experiment_store.py`, `comparison.py`, `results_views.py`, `saved_experiments.py` or their tests.

## 1. Requirement-by-requirement

| # | Original requirement | Status | Basis |
|---|---|---|---|
| 1 | One Reference (baseline) brain | **Met** | `configs/reference.yaml` is the only source; hash `57c5fec3b47f18f3…` checked on every batch; the Reference profile is locked against saving; no tracked frozen file changed |
| 2 | Four disorder-inspired presets: BD, MDD, schizophrenia, ADHD | **Met structurally; not yet parameterized** | Four files in `profiles/primary/`, each with all 16 values and `M_bias` stored explicitly. Every value equals the Reference by decision, so these are placeholders, not differentiated presets |
| 3 | Adjustable sliders for each disorder profile | **Met** | The profile editor shows 16 model sliders and `M_bias` (Custom Brain only) with the registry bounds. Changes apply to a working copy and are saved only after an explicit overwrite confirmation (old version kept in `history/`) |
| 4 | Five separately executable experiments | **Met** | "Run this profile and save" runs one profile; "Run all five primary profiles" runs the five saved profiles in sequence under one batch id. In my test, five separate single-profile calls each saved an independent experiment |
| 5 | Persistent storage of each experiment's graphs and numerical results | **Met for numbers and for graph data; not for image files** | Each experiment folder holds `experiment.json` (profile snapshot, protocol, config hash, solver, hashes, outcomes, recovery analysis, end state, warnings) and `timeseries.csv` (12 states plus algebraic outputs, full precision). Files are read-only. The graphs are redrawn from the stored series. No PNG or figure is saved |
| 6 | Results interface that compares all five experiments | **Met** | `primary_comparison_view` compares the latest primary batch (Reference first): metric table with differences from the Reference, eight overlaid panels, CSV and ZIP export. An exploratory view handles Custom Brain and other protocols separately |

## 2. Independence requirements

| Requirement | Result | Evidence |
|---|---|---|
| Changing BD parameters must not modify MDD, schizophrenia, ADHD or Reference | **Met** | After a BD edit and save in the temporary copy, the files that changed were `['bd_inspired.json']` only; the other three primary files and `reference.json` kept identical hashes; the Reference profile hash still matched |
| A saved experiment preserves the exact parameter configuration used | **Met** | `profile_snapshot` stores all values, the profile content hash and the changes versus the Reference. The snapshot is an independent copy made before the run |
| Editing a profile afterward must not change an already saved experiment | **Met** | After the BD edit, the five saved experiments' `experiment.json` and `timeseries.csv` were byte-identical to before. The saved BD record kept `tau_Ca` = 0.05 while the profile held 0.06 |
| Saved results are never overwritten | **Met by design** | `_commit` refuses to replace an existing id; each rerun gets a new id; files are made read-only |
| Unsaved slider changes cannot pass as a saved profile | **Met** | A primary profile run with unsaved changes is placed in the "exploratory" group (`comparison_group`), and the Results page says so |
| Retrieval later, in another session | **Met** | A fresh Python process listed all six experiments with no problems, selected the five latest primary runs, built the comparison (`ok` true, five experiments, 115 rows) and generated graph data |
| Tampering or damage is detected | **Met** | `load_experiment` checks the series SHA-256 and the schema and id; problems are reported by `list_experiments` and not hidden |

## 3. The end-to-end test

Steps and observations (temporary profiles copy, temporary results store):

1. Loaded the Reference (config hash matched). Loaded four primary profiles: `editable` true, `parameterized` false, 0 values different from the Reference, `M_bias` 0.
2. Ran each of the five profiles with its own call. Each saved with group "primary", status "completed". All five trajectory hashes were `03e87f640e07781d…`, as expected when all values equal the Reference.
3. Edited the BD copy (a test fixture: `tau_Ca` 0.05 to 0.06, **not a proposed value**), saved with overwrite confirmation. Result: `bd_inspired.json` changed and `history/bd_inspired_<timestamp>.json` was created.
4. Tried to save the Reference over: refused ("the Reference profile is locked and cannot be saved").
5. Re-ran BD: new experiment id, different reproducibility record from the first BD experiment.
6. In a new process: 6 experiments listed, 0 problems; five latest primary runs selected; comparison `ok`; 115 comparison rows; graph panels built.
7. Real repository: `profiles/` hashes unchanged, no `results/` directory.

## 4. Test suite

The repository has tests for these modules: `tests/test_profiles.py`, `tests/test_experiment_store.py`, `tests/test_comparison.py`. The full suite was run in this session: 911 passed in 8 min 45 s, the same count as the last stage.

## 5. What the workflow does not do (gaps)

1. **Not on GitHub** (see above).
2. **No image export of graphs.** Graph data can be exported (CSV and ZIP); figure images cannot.
3. **Identical results by design.** With all profiles equal to the Reference, the comparison shows five identical trajectories. The page states that this is expected and does not demonstrate biological equivalence.
4. **No saved experiments exist in the default store yet** (`results/` is absent). First use will create it. The directory is git-ignored.
5. **No pre-run warning for class boundaries** in the profile editor (see `slider_range_assessment.md`).
6. **One protocol only for the primary group.** This is a design decision (A-secondary locked). Results under other protocols can be saved only as "exploratory" experiments. The Reference ends in a different class under protocol B, so conclusions about class may not transfer between protocols.
7. **A single-profile run uses the working copy.** If a user moves a slider and presses "Run this profile and save" without saving the preset, the run is saved as exploratory with the actual values. That is correct and labelled, but a user comparing "five profiles" must use "Run all five" or run each profile only from saved values, so that the experiments land in the primary group.

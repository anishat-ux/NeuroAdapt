# Test and verification report

Every test below was actually run this stage (read-only; data writes went to temporary `NEUROADAPT_RESULTS_DIR` dirs that were deleted). Production `results/experiments/` and all protected files were untouched.

## Tests performed

### T1 — Git / remote state (read-only)
- Commands: `git branch --show-current`, `git log -1`, `git remote -v`, `git ls-remote origin refs/heads/main`, `git rev-list --left-right --count origin/main...HEAD`, `git status --short`.
- Result: branch `main`; HEAD `aa52e55`; remote tip `aa52e55` (identical); 0 ahead / 0 behind; clean tree. **PASS.**

### T2 — NAB-1 baseline verifier (read-only)
- Command: `sh research/scientific_baseline_freeze/verify_baseline.sh`.
- Result: "BASELINE NAB-1 INTACT", exit 0 — manifest hashes match; profiles all identical to Reference; matrix 68 rows C1/D6/E61, 0 A/B, 0 numeric; proposed-values all `not_calibrated`; `reference.yaml` md5 `3bd485bd24de5430160ef8327dd36dbd`. **PASS.**

### T3 — Frozen engine set (read-only)
- Command: `find src configs experiments evidence docs -type f ! -name '*.pyc' | shasum -a 256 | diff checkpoint_architecture_start/frozen_hashes.txt -`.
- Result: `FROZEN_CLEAN`. **PASS.**

### T4 — Five-experiment workflow in a temp store
- Setup: `NEUROADAPT_RESULTS_DIR=/tmp/na_audit_store_*`.
- Action: `experiment_store.run_all_primary()`, then `list_experiments()` and `load_experiment()`.
- Result: 5 experiments, unique ids, all `status=completed`, all `changed_vs_reference=0`; list returned 5, `problems=[]`; reload verified series (30 columns) and outcomes present. Temp store deleted. **PASS.**

### T5 — Targeted test suite (temp store)
- Command: `pytest -q tests/test_experiment_store.py tests/test_comparison.py tests/test_profiles.py tests/test_app_visualize.py tests/test_baseline.py`.
- Result: **126 passed** in ~62 s. Temp store deleted. **PASS.**

### T6 — Module import smoke
- Imported `app.core.{profiles,experiment_store,comparison,controls,engine_bridge}` and `app.ui.{param_ui,results_views,plots}`.
- Result: all OK. **PASS.**

### T7 — Headless Streamlit startup (temp store, temp port)
- Command: `streamlit run app/streamlit_app.py --server.headless true --server.port 8731`.
- Result: "You can now view your Streamlit app"; `curl` returned HTTP **200**; no errors/tracebacks in the log. Process stopped; temp store deleted. **PASS.**

### T8 — Protected-file integrity (pre/post)
- `shasum app/views/saved_experiments.py app/ui/results_views.py app/ui/param_ui.py configs/reference.yaml` before and after.
- Result: identical hashes before and after; `git status` clean; HEAD unchanged. **PASS.**

### T9 — Full test collection
- Command: `pytest --collect-only -q`.
- Result: **911 tests collected** (not all executed this stage). **PASS (collection).**

## Tests recommended but NOT run this stage
- Full 911-test suite execution (only the 126-test relevant subset was run).
- Persistence-across-restart on real production records (store is empty).
- A Playwright/UI click-through of run → save → open results → compare on a temp store.
- A mixed-protocol comparison test asserting the incompatibility warning renders in the UI.

## Verification coverage by workflow step

| Step | Verified by |
|---|---|
| Profile selection | T4, T5 (`test_profiles`), T6 |
| Parameter controls / Custom Brain | T5 (`test_explorer`/`test_profiles`), source inspection |
| Run + save five independent experiments | T4, T5 (`test_experiment_store`) |
| Individual Results rendering from saved output | T5 (`test_app_visualize`), source inspection |
| Five-experiment + subset comparison | T5 (`test_comparison`), source inspection |
| App boots | T7 |
| Scientific integrity | T2, T3 |
| No protected-file changes | T8 |

## Environment
- Python: repo `.venv`. Data isolation: all writes via `NEUROADAPT_RESULTS_DIR` temp dirs, deleted after use. No production data created or modified.

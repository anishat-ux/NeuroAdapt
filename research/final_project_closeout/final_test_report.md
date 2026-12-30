# Final test report

All results below are from runs performed in this stage. Data-writing tests used temporary `NEUROADAPT_RESULTS_DIR` stores, deleted afterward; the demo store is `/tmp/neuroadapt_demo_store`. Production `results/experiments/` stayed empty and untouched.

## Full suite
- Command: `NEUROADAPT_RESULTS_DIR=/tmp/<temp> .venv/bin/python -W error::SyntaxWarning -m pytest -q -p no:cacheprovider --tb=short`
- Result: **911 passed in 532 s (~8m52s), exit 0. 0 failed.**

## Targeted pre-check (after edits, before the full run)
- `tests/test_comparison.py tests/test_profiles.py tests/test_experiment_store.py tests/test_app_visualize.py tests/test_baseline.py tests/test_registry_config.py` → **149 passed.**

## Failure found and fixed (caused by this stage's G1 rename)
- `tests/test_comparison.py::test_every_graph_shows_all_five_conditions_with_the_reference_distinguished` failed initially.
- Cause: the test hardcoded the literal trace name `"Reference"`. The G1 rename changed the Reference display name; the plotting code distinguishes the Reference by **profile `kind`**, not by name, so the behavior was still correct.
- Fix: the test now reads `PR.load_primary("reference").name` dynamically (consistent with how it already derives `labels`). Behavioral assertions unchanged (grey-dashed Reference, four distinct colors, Reference drawn on top). Re-run: passes; full suite green.
- No other test referenced the Reference display name (checked: `test_registry_config` uses the lowercase key `"reference"`; `test_app_explore_persistence` matches the Explore radio label `"Reference (frozen defaults)"`; `test_experiment_sensitivity` uses the scenario filename — none affected).

## Coverage of the minimum-required areas
| Area | Covered by |
|---|---|
| Profile selection | `test_profiles` |
| Reference locking | `test_profiles` (save_primary refuses Reference) |
| Custom Brain saving | `test_profiles` (save_custom guards) |
| Parameter validation | `test_explorer`, `test_registry_config`, engine override guard |
| Experiment storage | `test_experiment_store` + demo-store run |
| Experiment integrity | `test_experiment_store` (sha256, write-once) |
| Individual Results rendering | `test_app_visualize` + demo reopen |
| Comparison calculations | `test_comparison` |
| Protocol compatibility checks | `test_comparison` (same_protocol) |
| Restart persistence | demo-store fresh-process reopen (see `final_workflow_verification.md`) |
| Scientific baseline verification | `verify_baseline.sh` → INTACT |

## G5 demonstration run (demo store)
- Five profiles run + saved: unique IDs, all `completed`.
- Individual reopen of all five with series-sha256 verification.
- `build_set`: n=5, `same_protocol=True`, `reference_index=0`, `identical_trajectories=True`.
- Fresh-process ("restart") reopen: 5 records listed, `problems=[]`, comparison `ok=True`.

## Baseline + integrity checks (end of stage)
- NAB-1 verifier: **BASELINE NAB-1 INTACT.**
- `configs/reference.yaml` md5: `3bd485bd24de5430160ef8327dd36dbd` (unchanged).
- Engine `config_hash == FROZEN_CONFIG_HASH`: true.

## Not run this stage (optional)
- Full Playwright in-browser click-through; `app/tools/check_responsive_browser.py`. App boot was confirmed headless (HTTP 200) in the prior audit; module imports and the test suite cover the logic.

# Test results

All tests run after the three UI edits. App served headless on a temporary results store (port 8732); interface driven with Playwright (Chrome).

## 1. Automated test suite

- **911 passed** (0 failed) in ~8.4 min — identical pass count to the pre-change baseline.
- During development one test (`test_experiment_store.py::test_page_runs_one_profile_and_all_five_and_lists_them`) failed because the auto-jump moved the run-confirmation message off the runs view; fixed by surfacing the message at the top-level dispatch. Re-ran that test and the 91 UI/store/profile/comparison tests: all pass. Then the full suite: 911 passed.

## 2. Application launch

- `streamlit run` started cleanly; `/_stcore/health` returned 200; home renders; no console errors on any page.

## 3. Playwright end-to-end (acceptance checks, all PASS)

| Check | Result |
|---|---|
| A. "Compare all five experiments" view tab present | pass |
| B. Run-all auto-jumps to the comparison with 8 graphs | pass (8) |
| C. "Saved 5 primary experiments" confirmation still shown after the jump | pass |
| D. Units note "simulation hours" visible | pass |
| E. "not a clinically normal brain" note visible | pass |
| F. "persistent ... mathematical outcome" note visible | pass |
| G. Identical-configuration note visible | pass |
| H. Metric comparison table present | pass |
| I. Single-experiment results view renders 8 graphs | pass |
| J. "Compare all five experiments" button present in the runs area | pass |
| Console errors | none |

Slider group hints verified present (the KaTeX-rendered symbols split the literal word in a naive text search, but the hint text - "are coupled", "product of ... capacity state", "abrupt boundary", "only their product" - is on the page).

## 4. Data integrity and protected state

- Run-all created five independent experiments (unique ids, separate directories) in the temporary store; rerun creates a new id (no overwrite) - unchanged behavior.
- Protected trees (`src/`, `configs/`, `experiments/`, `profiles/`): identical SHA-256 before/after.
- Core modules (`experiment_store.py`, `comparison.py`, `profiles.py`, `controls.py`, `param_guide.py`): identical SHA-256.
- Frozen 83-file set: no diff. `configs/reference.yaml`: md5 unchanged (`3bd485bd...`).
- No saved experiment overwritten or modified: the default `results/` store does not exist; all testing used temporary stores, since removed.

## 5. Scope confirmation

`git status` shows only three modified files, all UI: `app/views/saved_experiments.py`, `app/ui/results_views.py`, `app/ui/param_ui.py`. No other file changed.

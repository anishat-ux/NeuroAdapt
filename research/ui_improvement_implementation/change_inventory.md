# Change inventory

UI-only implementation stage. Three files modified; no engine, Reference, profile, slider range/default, registry, or storage file changed. Nothing committed, pushed, stashed or discarded.

## Files modified

| File | Lines (net) | What changed |
|---|---|---|
| `app/views/saved_experiments.py` | +23 / -8 | P2: relabeled/reordered the View selector ("Compare all five experiments" second), auto-jump to the comparison after Run-all, a "Compare all five experiments" button in the saved-experiments area, and moved the run-confirmation message to the top-level dispatch so it survives the view jump. P4: calls `PU.group_hint(cat)` under each slider group. |
| `app/ui/results_views.py` | +8 / -2 | P3: extended `UNITS_NOTE` with model-time-vs-real-time, baseline-not-clinically-normal, persistent-is-mathematical, and identical-curves-not-equivalence sentences (one shared note, already surfaced on the comparison and individual views). |
| `app/ui/param_ui.py` | +29 | P4: added `GROUP_HINTS` (concise, documented cross-parameter notes) and `group_hint(category)` to render them. |

## Exact edits

### P2 - comparison discoverability (`saved_experiments.py`)
- `VIEWS` dict: `"compare"` relabeled from "Five-condition comparison" to **"Compare all five experiments"** and moved to the second position (right after "Profiles & runs"); `"results"` relabeled "Single experiment results".
- Run-all handler sets `SS["se_view_pending"] = "compare"` then reruns; the top-level dispatch consumes `se_view_pending` before the View radio is created, so the jump actually takes effect.
- Added a primary **"Compare all five experiments"** button and caption in section 6 (saved experiments), also using `se_view_pending`.
- Moved the run-confirmation message (`se_run_msg`) out of `profiles_and_runs()` to the top-level dispatch, so "Saved N primary experiments" stays visible after the view jumps to the comparison.

### P3 - graph interpretation (`results_views.py`)
- `UNITS_NOTE` now reads: model time is simulation hours (not necessarily real biological hours); variables are dimensionless (not concentrations/clinical measurements); the Reference baseline is a mathematical reference point, not a clinically normal brain; a persistent high-stress end state is a mathematical outcome, not a prediction of persistent symptoms; similar/identical curves reflect parameter values, not biological equivalence. It is shown once on the comparison view (`_set_notes`) and once on the individual view, not per graph.

### P4 - slider interpretation hints (`param_ui.py`, used in `saved_experiments.py`)
- `GROUP_HINTS` for three slider groups, drawn from the model's own equations and the documented identifiability results:
  - Astrocytic: V_G and K_G are coupled (a single curve fixes a combination); uptake depends on the product of V_G and the capacity state U; V_G/K_G sit near an abrupt recovery/persistent boundary; calcium is observational at the default.
  - Purinergic: r7 and k_X7 are locally near-degenerate and nearly silent near the Reference.
  - Synaptic plasticity: eta2 and lambda2 are structurally degenerate (only their product enters); eta1/kappa1 affect mainly W1 and recovery time.
- Rendered once per group under its sliders via `group_hint`.

## What was NOT changed (verified by hash)
- `src/`, `configs/`, `experiments/`, `profiles/` (whole trees): identical hashes before/after.
- `app/core/experiment_store.py`, `comparison.py`, `profiles.py`, `controls.py`, `param_guide.py`: identical hashes.
- Frozen 83-file set and `configs/reference.yaml` (md5 `3bd485bd...`): unchanged.
- No saved experiment: the default `results/` store does not exist; all testing used temporary stores.

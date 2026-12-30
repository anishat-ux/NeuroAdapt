# UI improvement implementation report

Authorized, narrowly scoped UI stage. Objectives: P2 comparison discoverability, P3 graph interpretation, and (from the audit's P3/P4) identical-configuration communication and slider interpretation hints. No scientific or mathematical change. Nothing committed/pushed.

## What changed and why

### P2 - Make the five-condition comparison easy to discover
Problem (from the audit): the comparison worked but was hidden behind a View selector whose default was "Profiles & runs". Changes:
- The comparison view is now the **second** option and is labeled **"Compare all five experiments"** (clear wording), so it reads as an obvious destination rather than a jargon label.
- After **Run all five primary profiles**, the page now **jumps straight to the comparison** (8 overlay graphs + metric table), so a first-time user does not have to guess which selector option to choose.
- A primary **"Compare all five experiments" button** was added in the saved-experiments area as an obvious second path.
- Individual results remain available ("Single experiment results" view), and the existing comparison implementation and its same-protocol requirement are untouched.
- The missing-experiment case is handled by the existing comparison view, which names the missing profiles and points to "Run all five primary profiles"; nothing here implies the five profiles have different numerical configurations.

### P3 - Graph interpretation and model-limitation communication
Extended the single shared `UNITS_NOTE` (shown once per results view, not per graph) to state: model time is simulation hours (not necessarily real biological hours); variables are dimensionless, not concentrations or clinical measurements; the Reference baseline is a mathematical reference point, not a clinically normal brain; a persistent high-stress end state is a mathematical outcome, not a prediction of persistent symptoms; similar/identical curves reflect parameter values, not biological equivalence. This keeps one readable note instead of repetitive per-graph disclaimers.

### Identical-configuration communication
Already present and preserved: the comparison shows the "not yet parameterized / identical values expected / not biological equivalence" note and an identical-trajectories info message when all curves coincide. The run-confirmation message now also survives the auto-jump, so the user sees "Saved 5 primary experiments" on the comparison view. No artificial parameter differences were introduced.

### P4 - Slider interpretation hints
Added concise, group-level hints under the slider groups, drawn only from the model's own equations and the documented identifiability results (no new science): V_G/K_G coupling and their abrupt boundary, the V_G*U product, calcium being observational, r7/k_X7 local near-degeneracy, and the eta2/lambda2 structural degeneracy. Per-parameter limitations (already shipped) are unchanged. Slider behavior, bounds and defaults are untouched.

## Scope discipline
Only navigation/label/layout, explanatory text, graph captions, and small supporting UI code were changed - exactly the permitted categories. No engine, solver, Reference, profile value, slider range/default, registry definition, or storage format was modified. The parameter registry was read, not edited.

## Verification summary (details in `test_results.md`)
- Full automated suite: **911 passed** (unchanged from pre-change).
- App launches; all pages load; no console errors.
- Playwright end-to-end: comparison discoverable (tab + button + auto-jump), Run-all saves five independently, comparison renders 8 graphs + table, individual results render 8 graphs, new interpretation text visible and accurate.
- Protected files, frozen 83-file set, `reference.yaml`, profiles, and core modules: unchanged by hash. No saved experiment touched.

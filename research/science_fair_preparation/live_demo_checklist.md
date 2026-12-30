# Live demo checklist

A reproducible, safe sequence validated against the running application. Uses a temporary results store so existing user data is never touched.

## Before the demo (starting conditions)

- [ ] Python environment ready: `.venv/bin/streamlit` and `plotly` present.
- [ ] Decide the results store. For a clean demo that does not touch any real experiments, run with a dedicated store:
      `NEUROADAPT_RESULTS_DIR=/tmp/demo_results .venv/bin/streamlit run app/streamlit_app.py`
      (Validated with a temporary store on port 8733.) If using the default store, do not delete anything in it.
- [ ] Start the app; confirm `http://localhost:8501/_stcore/health` (or your port) returns 200 and the Home page shows the NeuroAdapt title.
- [ ] Open the browser full-screen; pre-load the pages once so first-render caching is warm.

## Configuration to select

- Primary demo: on **Saved Experiments & Comparison**, use the profile selector to show Reference and each disorder-inspired profile; then use **Run all five primary profiles**.
- Exploration demo: on **Explore the Model**, use "Hypothetical altered condition".

## Controls to demonstrate

- Profile selector (Reference vs the four disorder profiles) - shows identical values.
- Model-parameter sliders (grouped; each has a plain-language name, effect, and a stated limitation; group hints explain coupling/degeneracy).
- "Run all five primary profiles" button.
- The "Compare all five experiments" view/button.
- On Explore: Condition = Hypothetical, one slider step on V_G, "Run simulation". Keep this exploration separate from the named disorder profiles: it is an un-named hypothetical, not a disorder simulation. Do not move a named disorder profile's sliders live and present the result as that disorder.

## Experiments to run

1. Run all five primary profiles (one click) -> auto-jumps to the comparison.
2. (Optional) One exploratory Explore run with V_G lowered one step.

## Graphs to display

- The five-condition comparison: 8 overlay panels + the numerical metric table.
- On Explore: the altered-vs-Reference overlay (grey-dashed Reference).

## Expected behavior (validated)

- Home loads in ~1-4 s; navigation ~0.2 s; single run ~0.8 s; five-run batch ~4 s; 8-panel render ~8 s.
- After Run-all: five independent saved records, auto-jump to comparison, 8 graphs + table, identical-configuration note shown, no console errors.
- Explore altered run: altered curve overlays the Reference; lowering V_G raises glutamate and can flip to persistent near the boundary.

## If an experiment fails

- An invalid configuration (e.g. V_G at the low extreme) is rejected with a clear "no stable low-stress baseline" message and stored as a `failed` record with no graphs; other experiments are unaffected. Simply pick a valid value and rerun.
- If a page looks blank, wait a few seconds for Plotly to finish, or re-click the view; there are no console errors in normal operation.
- If the app process is lost, restart it with the same command; saved experiments persist on disk and reappear.

## Restore to the starting state (without deleting user data)

- Preferred: run the demo against a throwaway store (`NEUROADAPT_RESULTS_DIR=/tmp/demo_results`); to reset, stop the app and remove only that temporary directory. Never delete the default `results/` store if it holds real experiments.
- No profile edits are needed for the demo; if you edited a Custom Brain or moved sliders, they do not affect saved experiments and reset on reload. The Reference and the four primary profiles cannot be overwritten by the demo actions used here.

## Safety confirmations

- The demo never modifies the engine, Reference, or profile values.
- Running experiments only appends new records; nothing is overwritten.
- Using a temporary store leaves any real user experiments untouched.

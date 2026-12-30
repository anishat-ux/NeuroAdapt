# Complete application audit

**Status: inspection and testing only.** No engine, Reference, profile, slider, UI or experiment-storage file was changed. No fixes implemented. No user experiment was touched (the app had no `results/` directory; all testing used temporary stores). Nothing committed. Files in `research/application_functionality_audit/`.

## How the audit was run

- **Live app:** launched headless (`streamlit run`, port 8731) on a temporary results store. Served HTTP 200, `_stcore/health` 200.
- **Real interface tests:** driven with Playwright (Chrome) against the running app - navigation, the five-experiment Run-all, the comparison and individual views, console-error capture, and render timing.
- **Backend behavior tests:** exercised the exact functions the UI calls (`experiment_store`, `comparison`, `profiles`, `controls`, `engine_bridge`) for storage integrity, slider-to-engine wiring, and graph-data provenance.

Verified behavior is labeled as such; where a UI probe was inconclusive I re-tested until resolved and say so.

## Pages (all nine present and load)

Playwright confirmed all nine navigation links render with no console errors: Home, Tutorial & Guide, Explore the Model, Model Modules, Model Architecture, Experiments, Results & Visualizations, Saved Experiments & Comparison, About the Model. Home shows the NeuroAdapt title and intro; title is "NeuroAdapt (exploratory model)".

## The five-experiment workflow (verified end to end)

- **Run all five** (button on the Saved Experiments page) created five saved experiments in the live store in ~4 s total (~0.8 s each), confirmed by five `experiment.json` files on disk.
- **Individual results view** renders 8 Plotly graphs per experiment.
- **Five-condition comparison view** renders 8 overlay graphs plus the numerical comparison table; backend `graph_data` produced 40,280 rows across the 8 panels for the 5 experiments, `same_protocol=True`, `ok=True`.
- The five profile names (Reference, BD, MDD, Schizophrenia, ADHD) appear, and the "not yet parameterized / identical" note is shown.

One navigation subtlety (I01): the comparison graphs appear only after the user switches the on-page "View" radio from "Profiles & runs" to "Five-condition comparison". This is a discoverability point, not a defect - once selected, all 8 graphs render.

## Storage integrity (7/7 verified)

1. Five runs saved, unique ids; identical profiles give identical trajectory hashes (expected).
2. Editing a profile left all five saved experiments byte-identical; the saved BD snapshot kept `tau_Ca=0.05` while the live profile moved to 0.06 (immutable snapshots).
3. Rerun creates a new id; `_commit` refuses to overwrite an existing id (`StoreError`).
4. Experiments survive reload (fresh `list_experiments` found all; comparison rebuilt, 115 rows).
5. Tampering with a saved `timeseries.csv` is detected on load (SHA-256 mismatch -> `StoreError`).
6. A malformed record is reported as a problem and the good records still list.
7. Comparison labels are correct per experiment.

## Slider behavior (verified)

- Slider values pass through to the engine unchanged (V_G, K_G, k_Cy round-trip exact).
- Slider ranges equal the registry `sample_range`.
- A sensitive slider changes outputs (V_G 55 -> S_peak 0.11 to 41.9); an observational one does not (phi_Ca 2.0 -> S_peak unchanged).
- Known identifiability facts hold at the engine level: eta2 and lambda2 that share a product give an identical trajectory hash (confirmed structural degeneracy).

## Graphs

- Panels: dopamine, D1, D2, synaptic (W1/W2), astrocytic Ca and glutamate, microglia and cytokines, stress and reserve, recovery - eight, each drawn from the stored series (comparison module computes "everything from STORED data", not live sliders; confirmed in code and by the build_set signature).
- Variables are normalized (baseline = 1) and time is model hours; this is documented but not restated on every plot (I02, I03).

## Robustness

- Empty store: lists 0, reports 5 missing primaries, no crash.
- Invalid configuration (V_G=25): rejected with a clear "no stable low-stress baseline" message; a failed experiment stores a `failed` record with no time series.
- No console errors or page exceptions seen on any page.

## Performance (measured on this machine)

- Home interactive: 1.3 s. Navigation between pages: ~0.2 s. Single simulation: ~0.8 s. Five-run batch: ~4 s. First render of an 8-panel view: ~8 s.

## Issue summary

See `prioritized_issue_register.csv`. **No P0, no P1.** One P2 (comparison discoverability) and five P3 (presentation/optional). The application reliably delivers the intended five-experiment workflow and does not mislead the user; the open items are polish and clarity, not correctness or data integrity.

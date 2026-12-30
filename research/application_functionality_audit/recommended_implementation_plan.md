# Recommended implementation plan

Planning only - no fixes implemented in this stage. Ordered by value for a public science-fair demo. Each item notes the files it would touch; none is required for correctness or data integrity.

## Before a public demo (recommended, low risk)

1. **Make the comparison view discoverable (P2, I01).**
   - What: after "Run all five", either auto-select the "Five-condition comparison" view or add a prominent "View the five-condition comparison ->" button/link.
   - Touches: `app/views/saved_experiments.py` (the View radio / post-run flow).
   - Risk: low; UI-only. Test: Playwright - after Run-all, graphs visible without manually switching the radio.

2. **Add one normalization + model-time note on the plots (P3, I02/I03).**
   - What: a single caption near the time-series graphs: "All variables are normalized (baseline = 1), not measured concentrations; time is model hours, not calibrated to real time."
   - Touches: `app/ui/results_views.py` (panel captions) or a shared plot caption.
   - Risk: low; wording only.

## Optional polish (after the demo)

3. **Identical-result reminder at run time (P3, I04).** A one-line note when a primary batch starts. Touches `saved_experiments.py`.
4. **Live confound/boundary hints on sliders (P3, I05).** Inline note when a user moves V_G+K_G, eta2+lambda2, or k_Cy+k_off, or crosses a class boundary. Touches `saved_experiments.py` / `explore.py`; the content already exists in the research and `param_guide`.
5. **Graph render latency (P3, I06).** Optionally show fewer panels by default or lazy-load; the current ~8 s is acceptable.

## Explicitly not needed

- No data-integrity, calculation, or workflow fix (no P0/P1 found).
- No change to engine, Reference, profiles, slider ranges, or storage.
- No new disorder-specific numbers (the identical-profile state is correct and must stay until evidence supports a change).

## Suggested verification for any fix

- Re-run the Playwright five-experiment walkthrough (this audit's scripts are a template): Run-all -> comparison shows 8 graphs + table -> individual view shows 8 graphs -> no console errors.
- Re-run the storage-integrity backend checks (independent save, no overwrite, tamper detection, malformed handling).
- Confirm the frozen 83-file hash and profiles hashes are unchanged.

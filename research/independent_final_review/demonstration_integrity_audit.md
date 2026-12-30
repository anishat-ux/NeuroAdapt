# Demonstration integrity audit

Checks that the demonstration guide, script, and checklist describe the actual application. Verified against the code and the prior live (Playwright) validation. The application was not modified.

## Claims checked against source/behavior

| Demo claim | Verification | OK? |
|---|---|---|
| Nine navigation pages load | prior live run: all 9 links load, no console errors | yes |
| "Run all five primary profiles" button exists and saves five independent records | `run_all_primary` + button in `saved_experiments.py`; live: five records, ~4 s | yes |
| After Run-all the app jumps to the comparison | `se_view_pending="compare"` logic; live: auto-jump, 8 graphs | yes |
| Comparison shows 8 overlay panels + a metric table | `comparison.PANELS` has exactly 8; `_comparison_body` renders graphs + `_comparison_table`; live: 8 graphs + table | yes |
| The 8 panels are dopamine, D1, D2, synaptic, astro, microglia, stress, recovery | confirmed from `comparison.PANELS` | yes |
| Explore page = altered-vs-Reference overlay, "Run simulation" | `explore.py`: hypothetical-altered radio, grey-dashed Reference overlay, `Run simulation` submit | yes |
| Custom Brain path (starts from Reference, "Save as new") | `saved_experiments.py`: `CUSTOM_BRAIN_KEY` option, `_save_custom` | yes |
| Saved experiments survive restart, never overwritten, independent | `experiment_store`: immutable records, new id per run, hash-checked (verified in the functionality audit) | yes |
| Failure handling: invalid config rejected, stored as `failed`, others intact | prior test: V_G=25 rejected with clear message, `failed` record | yes |
| Restore via a throwaway `NEUROADAPT_RESULTS_DIR` | env var honored by `experiment_store`; checklist uses it | yes |

## What the graphs actually measure (vs what the demo says they show)

The demo guide (step 8) and script tell the judge the graphs are normalized multiples of baseline over model time, that all five coincide now, and that persistent is mathematical. This matches the data the panels plot (stored series of the 12 states / algebraic outputs). No panel is described as showing a physical concentration or a clinical measure. Accurate.

## Does any demo step risk presenting an exploratory slider run as an established disorder simulation?

This was the key risk to check. Findings:
- **Step 10 (parameter change on Explore)** lowers V_G and shows the effect. The guide explicitly labels it "an exploratory, uncalibrated change showing model behavior, not a disorder", and the script repeats "clearly labeled as an exploratory, uncalibrated change, not a disorder". The Explore page itself frames everything as a "hypothetical altered condition" and never attaches a disorder name. **No misrepresentation risk**, provided the presenter keeps the guide's wording (which the script enforces).
- **Steps 4-7 (the five primary profiles)**: these use the actual saved profiles, which are identical to Reference; the demo tells the judge so. A slider experiment is never labeled with a disorder name in the primary workflow. Safe.
- One residual presenter risk (not a document defect): if a presenter improvises and moves a disorder profile's sliders live and calls the result "the BD condition", that would misrepresent. The script does not do this; the checklist should keep the Explore exploration clearly separate from the named profiles. Optional emphasis added as corrections item O3.

## Discoverability

The prior-checkpoint P2 fix (comparison tab relabeled "Compare all five experiments", auto-jump, and a button) is present and was validated live. The demo relies on it and it works.

## Verdict

The demonstration documents accurately describe the running application. Every step was verified against code or prior live behavior. No step misrepresents an exploratory run as an established disorder simulation, and the one presenter-side risk is covered by the script's own wording. No demonstration-blocking defect found, so no application change is warranted.

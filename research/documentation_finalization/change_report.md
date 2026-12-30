# Documentation finalization - change report

Documentation-only stage. Edited only files in `research/science_fair_preparation/`, per the independent review's corrections. No application, simulation, parameter, profile, configuration, saved-experiment, prior-dataset, or independent-review file was changed. Nothing committed, pushed, stashed, discarded, or deleted. Pre-edit hashes recorded in `prep_docs_before.txt`.

## Files edited (5 of 8)

| File | Change |
|---|---|
| `judge_questions_and_answers.md` | M1 reword (disorder selection); registry qualification in the "how do you know the equations..." answer; six new Q&A entries (falsifiability, registry status, observational calcium, biological validation, trust-identical-profiles, requirements-before-a-biological-claim). 13 -> 19 questions. |
| `final_project_readiness_report.md` | O1: scoped "originality" to distinctive project features (no field-priority claim) and labeled the bistability a mathematical property, not an experimentally demonstrated biological one. |
| `scientific_evidence_summary.md` | O2: split the cloned-EAAT Km into its two reported ranges (~18-28 microM oocytes; ~48-97 microM cells) instead of the merged "18-97". |
| `judge_presentation_script.md` | O3: added a delivery note to keep the live parameter change on Explore as an un-named hypothetical, never presenting a named disorder profile's live slider move as that disorder. |
| `live_demo_checklist.md` | O3: same separation note on the Explore exploration step. |

## Files NOT edited (3 of 8)
`complete_demonstration_guide.md` (already consistent - step 10 already says "not a disorder"), `limitations_and_future_research.md` (limitations intact; no change needed), `scientific_explanation_reference.md` (accurate as audited).

## M1 - exact correction

Before: "They are the conditions most discussed in the neuron-glia and reward-circuit literature we reviewed, and ones where altered glutamate/immune signaling has been proposed. We built them as named slots to investigate; we did not assume they belong in the model until evidence said so - and it largely did not."

After: "They were selected as the project's predefined scope at the outset - conditions in which altered glutamate and immune signaling have been *proposed*. Their inclusion is not a ranking of scientific importance, prevalence, or how much they appear in the neuron-glia literature; we did not run such a ranking. We built them as named slots to investigate, then tested, parameter by parameter, whether the evidence supported modeling any of them - and it largely did not."

## Registry qualification (C1)

Added to the mechanism-forms answer and as a dedicated Q&A: the registry began as a tracking list whose entries were "recalled, unverified"; later stages verified specific DOIs and abstracts (a few full texts) and recorded the level per source; a registry entry or citation alone does not establish that a parameter is biologically calibrated; not every record received the same verification.

## New Q&A entries (titles)
1. How could this project be falsified or shown to be wrong?
2. What does the evidence registry's verification status mean?
3. Why is calcium observational rather than a calibrated causal mechanism?
4. How would the model be validated against actual biological measurements?
5. Why should a judge trust a simulation whose disorder-inspired profiles currently have identical values?
6. What would be required before claiming a disorder-specific profile represents a biological condition?

## Recommendations deliberately not implemented
- None withheld. All mandatory (M1) and recommended (C1, the six Q&A additions) items were implemented; the three optional items (O1-O3) were also implemented because they directly serve the stage's consistency and script-accuracy goals. No proposed improvement required unsupported claims or new numbers, so nothing had to be left out for lack of evidence.

## Consistency review
- No residual "most discussed / most studied / ranking" claim remains except the corrected sentence, which explicitly disclaims a ranking.
- The script's new Explore-separation note matches the guide's existing step 10 wording ("not a disorder").
- The readiness report never referenced M1, so no stale "outstanding correction" claim exists.
- Scientific distinctions preserved throughout: mathematical baseline vs normal brain; hypothetical vs calibrated profile; mathematical persistent state vs clinical symptoms; simulation vs biological time; normalized variables vs concentrations; mathematical vs experimentally demonstrated bistability; demonstration vs scientific validation. No limitation was weakened.
- No claim was made more confident than the evidence allows; the new entries all reinforce "not validated / model behavior only".

## Verification
- M1 corrected: confirmed (0 "most discussed"; new wording present).
- Registry qualification accurate: confirmed.
- Six Q&A additions present: confirmed (19 total questions).
- Script consistent with the application: unchanged behavioral claims; only a presenter-discipline note added.
- Frozen 83-file set, profiles, reference.yaml: unchanged. Only the three prior-checkpoint UI files remain modified in the tree (not touched this stage). Independent review folder untouched.

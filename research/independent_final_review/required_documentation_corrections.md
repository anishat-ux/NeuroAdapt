# Required documentation corrections

Proposed corrections only. Per the audit-only restriction, the original eight preparation documents were NOT edited; these are recommendations for approval. Each gives the exact file, location, the problem, and proposed wording.

## Mandatory (should be fixed before presenting)

### M1 - Unsupported disorder-selection rationale
- **File / location:** `research/science_fair_preparation/judge_questions_and_answers.md`, first Q&A ("Why these four disorders?"); the same claim echoes in `complete_demonstration_guide.md` step 4 only implicitly.
- **Problem:** the answer states the four disorders are "the conditions most discussed in the neuron-glia and reward-circuit literature we reviewed." No research document establishes a selection or ranking; this overstates the basis for the choice. A methodology judge could ask for the ranking and find none.
- **Proposed wording:** "They were the scope chosen for the project at the outset - conditions in which altered glutamate and immune signaling have been *proposed*. We did not rank disorders by how much they are studied. We then tested, parameter by parameter, whether the evidence supported modeling any of them, and found it did not yet justify disorder-specific values."
- **Severity:** one sentence; honesty, not correctness of the model. Mandatory because it is the one unsupported claim in the set.

## Recommended (strengthen before a methodology-literate judge; not blocking)

### C1 - Registry citation status
- **File / location:** `judge_questions_and_answers.md`, "How do you know the equations represent biological processes?"
- **Problem:** "tied to literature in our evidence registry" could imply verified citations; all 27 registry rows are `recalled_unverified` (DOIs and abstracts were verified in later stages, recorded per source).
- **Proposed add:** "- the registry citations were initially recalled and unverified; we later verified DOIs and read abstracts (a few full texts), recording the verification level for each source."

### Missing-Q additions (`judge_questions_and_answers.md`)
- **Q4 (registry verification):** add the answer from the skeptical-judge review.
- **Q8 (calcium does nothing):** add the observational-calcium answer.
- **Q9 (falsifiability):** add the "mathematically tested, biologically not-yet-testable because uncalibrated" answer.

## Optional (polish)

### O1 - Scope the word "originality"
- **File:** `final_project_readiness_report.md`, section 5 ("features that best demonstrate originality").
- **Add one line:** "We have not run a field-wide priority search, so 'originality' here means distinctive project features, not a claim of being first in the literature."

### O2 - Km range shorthand
- **File:** `scientific_evidence_summary.md` and `judge_questions_and_answers.md` where "cloned EAAT Km 18-97 microM" appears.
- **Clarify:** Arriza 1994 reports ~18-28 microM (oocytes) and ~48-97 microM (mammalian cells); cite both ranges rather than the merged span.

### O3 - Keep Explore separate from named profiles
- **File:** `live_demo_checklist.md` and `judge_presentation_script.md` step 10.
- **Add a presenter note:** never move a named disorder profile's sliders live and call the result "the BD/MDD/... condition"; the live parameter change belongs on the Explore page as a hypothetical, un-named exploration.

## Summary

- **Mandatory: 1** (M1, reword the disorder-selection answer).
- **Recommended: 4** (C1 + three missing Q&A entries).
- **Optional: 3** (O1-O3).

None requires any change to the engine, parameters, profiles, configuration, saved experiments, or the UI. All are text edits to the preparation documents, to be made only after approval.

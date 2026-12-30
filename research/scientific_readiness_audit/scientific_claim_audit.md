# Scientific claim audit

**Status: research/documentation only.** No engine, Reference, profile, slider, UI or experiment file was changed. Nothing committed. All files in `research/scientific_readiness_audit/`.

## What I audited

The claim-bearing text that a judge or user actually sees: `README.md`, `profiles/README.md`, the app's `home.py` intro, `app/core/param_guide.py` (the per-parameter dictionary shown in the UI), `app/core/comparison.py` (the `NOT_PARAMETERIZED_NOTE` shown on the comparison page), `results_views.py` captions, and the profile metadata (`hypothetical`, `clinically_validated`, candidate-direction records).

## Overall finding

**The existing wording is already careful and largely defensible.** The app and repository state explicitly that the model is not validated, makes no diagnosis or individual prediction, uses generic (not substance-specific) input, treats emergent behaviour as not-biology, and marks the disorder profiles as hypothetical and not clinically validated. The disorder profiles store `hypothetical=True` and `clinically_validated=False`, candidate directions carry `magnitude=null` and `applied=false`, and the comparison page shows a note that identical outputs do not demonstrate biological equivalence.

So this audit is mostly a **confirmation plus a short list of residual risks**, not a rewrite. The full table is `recommended_scientific_language.csv`; the items below are the ones worth watching.

## Residual risks and accurate replacements

| # | Risk | Where | Why problematic | Accurate wording | Status |
|---|---|---|---|---|---|
| 1 | "normal / healthy brain" for Reference | casual description, talks | implies a validated normal human brain | "the model's fixed mathematical baseline configuration" | handled in docs; keep out of spoken framing |
| 2 | "the BD brain / depression model" | spoken framing, slides | implies diagnosed patients / validated disease | "the BD-inspired exploratory configuration" | handled in profile metadata; watch slides |
| 3 | graph axis labels read as concentrations | plots of G, Cy, etc. | abstract normalized states look like measured concentrations | add one general note: "all model variables are normalized (baseline = 1), not measured concentrations" | partial - ParamGuide notes K_G; a general axis note would help |
| 4 | "studies show reduced uptake, so set V_G" | any future parameterization talk | direction becomes a number | "literature suggests a direction only; no defensible model value" | handled (candidate directions, this research) |
| 5 | "the four disorders are the same" | reading identical graphs | identical numbers misread as biology | the `NOT_PARAMETERIZED_NOTE` wording | handled in app |
| 6 | "calcium drives the result" | explaining E3 | Ca is uncoupled at rho_A=0 | "calcium is observational at the default" | handled (ParamGuide phi_Ca) |
| 7 | "persistent = the brain is damaged" | reading the end state | an equilibrium read as pathology | "a mathematical equilibrium of the equations, not a disease state" | handled (captions, README) |

## One wording correction to the research record itself

Earlier research stages (now superseded by the conversion-audit revision) at one point described a measured adenosine transient duration as if it were a first-order clearance constant and called the Reference k_Ad "too slow". That biological conclusion was retracted in `research/quantitative_parameter_conversion_audit/biological_transferability_revision.md`. No app text ever carried that claim; it is noted here so the audit record is complete.

## Conclusion

No misleading claim is currently shipped in the application. The main presentation risk is **spoken or slide framing** that drops the qualifiers the app already carries (items 1, 2, 5). Recommended controls: use the `recommended_scientific_language.csv` phrasings in talks, and consider one general "normalized variables, not concentrations" note on the plots (a future UI change, not made here).

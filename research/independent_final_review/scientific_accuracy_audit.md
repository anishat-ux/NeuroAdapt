# Scientific accuracy audit

Independent, skeptical review of the scientific claims in the eight science-fair preparation documents, verified against the engine source, the profile files, the evidence CSVs, and the prior research. Audit only; nothing was changed.

## Method

Each claim is classified: **A** established mechanism accurately represented at the stated level; **B** simplified representation of an established mechanism; **C** plausible modeling assumption not sufficiently established for the specific implementation; **D** mathematical behavior of the simulation, not an established biological phenomenon; **E** unsupported/misleading/incorrect, needs correction.

## Claim-by-claim

| # | Claim (document) | Class | Verification |
|---|---|---|---|
| 1 | Astrocytes clear extracellular glutamate; model uses a saturating uptake term (`scientific_explanation_reference.md`) | B | E2 in `equations.py` is `V_G*U*G/(K_G+G)` - a correct, explicitly lumped Michaelis-Menten form; the doc calls it "lumped, phenomenological". Accurate. |
| 2 | Microglia sense the environment and shift to a reactive state and resolve; model uses one abstract reactivity index (same) | B | E6 is a single scalar `Mr`; the doc says "abstract index", not cells. Accurate. |
| 3 | Glutamate uptake = V_G x U x G/(K_G+G), with G normalized, V_G max rate, K_G half-saturation (same) | A (for the math) | Exact match to source; K_G described as "normalized, not a concentration". Accurate. |
| 4 | Astrocytic calcium is observational at the default (rho_A off) (same; Q&A) | A | Confirmed: `rho_A` default off; calcium has no downstream effect. Accurate and important. |
| 5 | Cytokine signaling represents presence/feedback, not a measured concentration (same) | B | E7 is one lumped index; correctly qualified. Accurate. |
| 6 | The system has two stable no-input states; persistent = settling on the second (explanation; Q&A) | A/D | Verified in `experiments/reference_bistability_diagnostic.md`: the persistent state is a genuine root of the no-input RHS (max\|f\|=3.6e-15). The bistability is real **in the model** (class D as biology, class A as a verified model property). The docs frame it as "a mathematical property ... not a prediction that symptoms persist" - correct. |
| 7 | Dopamine input is a generic elevation, no drug/dose (script; explanation) | A | Matches E1 and the protocol design. Accurate. |
| 8 | D1/D2 dopamine-gated plasticity (explanation; Q&A) | B | E9/E10 implement a three-factor, dopamine-gated rule; the doc calls the forms standard and the numbers exploratory. Accurate. |
| 9 | V_G/K_G abrupt recovery/persistent boundary; small change can flip the outcome (explanation; evidence summary) | D | Verified in `threshold_identifiability`: boundary at V_G=55.2649 (-7.9%), numerically sharp. A model property, correctly labeled as such. |
| 10 | Normalized variables are multiples of baseline, not concentrations; model time is simulation hours, not real time (explanation; UI note) | A | Matches the normalization in `baseline.py` (G0=U0=1 imposed) and the registry; the UI `UNITS_NOTE` says the same. Accurate. |
| 11 | "Mechanisms ... tied to literature in our evidence registry" (Q&A) | C (phrasing) | True that each term maps to a registry row, but all 27 registry rows are `source_status = recalled_unverified`. The phrasing could imply more verification than exists. Minor qualification needed (see `required_documentation_corrections.md`, item C1). |
| 12 | "These four disorders are the conditions most discussed in the neuron-glia and reward-circuit literature we reviewed" (Q&A, first answer) | E (mild) | **No research document establishes a disorder-selection rationale.** The four disorders were a given of the project scope; no review ranked "most discussed". This is an unsupported justification. Recommend rewording to the honest version: the four were the project's chosen scope, and the research then tested whether evidence supported parameterizing them. (Corrections item M1.) |

## Statements that could imply real-disorder reproduction

I specifically searched for wording implying the simulation reproduces psychiatric disorders or real brain behavior. **None found** in the eight documents. The docs consistently say: not validated, not a healthy brain, no diagnosis/prediction, identical profiles do not imply biological equivalence, persistent is mathematical. The "validated" occurrences all refer to *demonstration/UI validation* (Playwright), not scientific validation, which is accurate usage.

## Summary

- Classes A/B (accurate or accurately-simplified): claims 1-10, the core of the scientific content.
- Class C (needs a small qualification): claim 11 (registry citations are recalled-unverified).
- Class E (needs rewording): claim 12 (unsupported disorder-selection rationale).
- No claim misrepresents the model as a validated or disorder-reproducing system.

Two corrections total, both minor and in `judge_questions_and_answers.md`; neither blocks the demonstration. Details and proposed wording in `required_documentation_corrections.md`.

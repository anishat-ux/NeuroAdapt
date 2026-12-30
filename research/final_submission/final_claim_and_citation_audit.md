# Final claim and citation audit

Audit of every major scientific claim in the final submission package (`project_abstract.md`, `final_poster_content.md`, `judge_handout.md`, `technical_appendix.md`). For each claim: its supporting source, its claim **type** (established biological mechanism / modeling assumption / mathematical result / software result), whether the wording is proportional to the evidence, and any missing citation or qualification.

Claim types:
- **BIO** — established biological mechanism (literature-supported, general).
- **ASSUM** — modeling assumption / choice (not a measured fact).
- **MATH** — mathematical result verified in this model.
- **SOFT** — software/engineering result.

Rule enforced: no original study is cited as support for a claim it did not directly establish; a citation supports a mechanism's *form* or the evidence review, never a calibrated parameter value.

---

## A. Claims about biology (background/motivation)

| Claim | Type | Source | Proportional? | Missing qualification |
|---|---|---|---|---|
| Astrocytes clear glutamate so it does not build up | BIO | General neuroscience; uptake kinetics (Arriza 1994, Thomas 2009) | Yes — stated as general background, not a model result | None |
| Microglia sense their environment and can become reactive/inflammatory | BIO | General neuroscience; neuroinflammation models (Vaughan 2018) | Yes — general background | None |
| Many brain conditions are *thought to* involve neuron–glia teamwork | BIO (hypothesis-level) | Framed as motivation, not established for specific disorders | Yes — "thought to," not asserted | None; the hedge is required and present |

All three are scoped as literature motivation and explicitly separated from project results. No disorder-specific biological claim is made.

## B. Glutamate evidence

| Claim | Type | Source | Proportional? | Note |
|---|---|---|---|---|
| Uptake uses a Michaelis–Menten (saturating) *form* | BIO/ASSUM (form) | Transporter kinetics (Arriza 1994); striatal clearance (Thomas 2009) | Yes — "form," not value | The form is supported; the specific V_G/K_G are not |
| Cloned EAAT Km ~tens of µM | BIO | Arriza 1994 | Yes | Poster gives a rounded range; the appendix says "tens of micromolar." The research record uses 18–28 µM (oocytes)/48–97 µM (cells); keep that split available if a judge checks (flagged in the independent review as optional clarification) |
| Striatal clearance resting ~1.5 µM, uptake ~7.4 µM/s, T80 ~3.2 s | BIO | Thomas 2009 | Yes — verbatim from source, labeled applied-bolus/seconds | None |
| Perisynaptic decay ~3.4 ms (WT) / ~11.3 ms (HD) | BIO | Dvorzhak 2019 | Yes — labeled synaptic-cleft/ms, "not the ambient pool" | Values match source (3.39/11.28 rounded) |
| These measurements cannot calibrate V_G/K_G (different compartment/scale/timescale) | MATH + reasoning | Identifiability analysis; model's s_G recomputation | Yes — central, correctly stated | None |

**Key discipline check:** none of Arriza/Thomas/Dvorzhak is cited as establishing a parameter *value*. Each is cited for the *form* or as a quantity on the *wrong scale*. Correct.

## C. The 68-cell disorder evidence matrix

| Claim | Type | Source | Proportional? |
|---|---|---|---|
| 68 disorder-parameter combinations reviewed; none justified a disorder-specific value | Evidence-review result | Corrected baseline `disorder_specific_parameter_calibration/disorder_parameter_calibration_matrix.csv` (68 rows; classification 0 A, 0 B, 1 C, 6 D, 61 E). (The earlier `cross_disorder_parameter_evidence` matrix had 0 A, 0 B, 6 C, 4 D, 58 E; the calibration stage and its independent audit reclassified several cells. The headline — 0 of 68 defensibly calibrated — is unchanged.) | Yes — exact count, verified |
| 68 = four disorders × seventeen adjustable parameters | Arithmetic | Same | Yes — 4 × 17 = 68 |
| The single functional striatal glutamate-uptake study in schizophrenia reported no change | BIO (null result) | O'Donovan 2024 (null), via evidence summary | Yes — cited as a null, not as support for a value |

The matrix result is a **negative/identifiability result**, worded as "no defensible numbers yet," not "no biological difference exists." Proportional and correctly framed.

## D. The bistability finding

| Claim | Type | Source | Proportional? |
|---|---|---|---|
| The equations have two stable no-input states | MATH | `reference_bistability_diagnostic.md`; verified this stage | Yes |
| The persistent state is a true no-input equilibrium (residual ~1e-15) | MATH | Bistability diagnostic (verified anchor ~3.6e-15) | Yes — appendix uses "on the order of 1e-15," which covers 3.6e-15; poster uses the same order-of-magnitude phrasing |
| Boundary stable to <~1 part in a million across solvers/tolerances | MATH | Diagnostic | Yes |
| It is mathematical, **not** experimentally demonstrated biological bistability | Qualification | — | Present in abstract, poster, handout, appendix |

No overstatement: every mention pairs the result with the "not biological" qualifier.

## E. The V_G / K_G boundary and confounding

| Claim | Type | Source | Proportional? |
|---|---|---|---|
| V_G/K_G only jointly identifiable; single curve fixes a combination | MATH | Identifiability analysis; `baseline.py` recomputes s_G | Yes |
| Uptake enters as V_G × U, so V_G confounded with U | MATH | Engine term E2 = V_G·U·G/(K_G+G) | Yes — matches source |
| eta2 and lambda2 enter only as a product (psi2 off); structurally inseparable | MATH | Verified: equal-product settings give identical hash | Yes |
| V_G/K_G sit near an abrupt recovery/persistent boundary | MATH | Identifiability analysis | Yes |

All identifiability claims are model-structural facts, correctly scoped and matched to the engine.

## F. The five-profile comparison

| Claim | Type | Source | Proportional? |
|---|---|---|---|
| Five profiles; four disorder-inspired identical to Reference | SOFT + decision | `profiles.py`: all four have 0 changed values, M_bias=0, not parameterized (verified this stage) | Yes |
| Comparison shows 8 panels + table | SOFT | `comparison.PANELS` = 8 (verified this stage) | Yes |
| Identical outputs are intentional and reflect identical inputs | Reasoning | — | Yes — stated everywhere with the "not biologically equivalent" qualifier |
| Workflow is reproducible (independent, immutable, checksum-verified) | SOFT | `experiment_store`; audit | Yes |

## G. Originality claims

| Claim | Type | Source | Proportional? |
|---|---|---|---|
| Integrated neuron–astrocyte–microglia reward-circuit model is distinctive | Project-level contribution | `originality_and_novelty_assessment.md` | Yes — scoped as "implementation/distinctive," **not** "first." No field-priority search done, and the package says so |
| The honesty/identifiability method is the core contribution | Project-level contribution | Same | Yes — defensible, not a novelty claim |
| 911 automated tests pass | SOFT | Prior full-suite run (911 passed) | Yes — labeled software validation, not biological |

**Discipline check:** the package never calls the model or any mechanism "novel" or "first." Every originality statement is scoped to project-level distinctiveness. Correct.

## H. Software/reproducibility claims

| Claim | Type | Source | Proportional? |
|---|---|---|---|
| Deterministic; fixed trajectory hashes | SOFT | Engine design; tests | Yes |
| Saved experiments write-once, checksum-verified | SOFT | `experiment_store`; functionality audit | Yes |
| Software validation ≠ biological validation | Qualification | — | Present and explicit in appendix and handout |

---

## Missing citations / qualifications found

1. **Km range shorthand (B):** the poster rounds EAAT Km to "tens of micromolar." This is not wrong but less precise than the research record's 18–28 / 48–97 µM split. **Action:** keep the split ready verbally; optional to add. Flagged (not mandatory) — matches independent-review item O2.
2. **911 test count (G/H):** cited from the prior full-suite run, not re-executed this stage (no executable file changed, so re-running was not warranted). **Action:** present it as "previously passed 911 automated tests" if pressed on recency — the package wording ("911 passing") is accurate as of the last run.
3. No claim was found that cites an original study for something it did not establish. No disorder-specific biological claim exists to audit.

## Verdict

Every major claim traces to a verified source and is typed correctly (BIO form / ASSUM / MATH / SOFT). Wording is proportional to the evidence; mathematical results are consistently separated from biology; originality is scoped to project level; and no citation is stretched beyond what its source established. One optional precision item (Km range) and one recency note (911 tests) are the only findings; neither is a mandatory correction.

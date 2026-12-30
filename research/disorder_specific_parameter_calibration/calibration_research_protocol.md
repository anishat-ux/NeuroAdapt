# Calibration research protocol

Research-only stage. No engine, equation, parameter, profile, config, UI, or saved experiment was changed; nothing was committed. All outputs live in `research/disorder_specific_parameter_calibration/`.

## Objective

Determine whether any of the four disorder-inspired profiles (BD, MDD, schizophrenia, ADHD) can receive a scientifically defensible, quantitative parameter change relative to the Reference. A justified "cannot calibrate" is an acceptable and preferred outcome over an unsupported numerical assignment. This stage re-opens (does not merely restate) the prior "evidence insufficient" conclusion with a fresh, verification-first literature search.

## Source-quality and verification standard

This protocol is bound by a strict honesty rule: **a source is "verified" only if it was actually accessed in this stage and the relevant text read.**

- Primary access tool: Europe PMC (`research/cross_disorder_parameter_evidence/tools/epmc.py`) for abstracts and open-access full text; Crossref (`api.crossref.org/works/DOI`) for DOI/title/year/abstract metadata.
- Verification levels recorded per source: `verified_fulltext` (OA full text passages read), `verified_abstract` (abstract or Crossref abstract read), `verified_metadata` (DOI/title/year confirmed, abstract empty), `recalled_unverified` (named from memory, not retrievable this stage — numbers NOT trusted).
- Paywalled full texts were not accessed; effect sizes behind a paywall are recorded only if present in the abstract, otherwise marked unverified.
- No DOI, author, year, sample size, or effect size was fabricated. Where a prior-stage number could not be re-verified, it was demoted, not carried forward as fact.

## Inclusion criteria (per disorder, per mechanism)

Prioritized, in order:
1. Primary experimental studies with quantitative measurements.
2. Meta-analyses / systematic reviews reporting quantitative effect estimates.
3. Published computational models with explicit parameter values, equations, or distributions.
4. Studies with adequately described population, condition, and method to judge relevance.

Mechanisms searched (the model's implemented processes): glutamate release/uptake/clearance/transporter; astrocyte function and calcium; adenosine/purinergic; microglial activation/inflammation; cytokine production/clearance; dopaminergic/reward; neuronal plasticity/recovery. These are directions to investigate, not assumptions that every mechanism is altered in every disorder.

## Evidence-to-parameter mapping rule

A measurement supports a parameter only if BOTH hold:
1. **Process match** — the measured biological process is the one the parameter governs (not merely a related molecule).
2. **Unit/scale compatibility** — the measurement can be translated into the parameter's units with a defensible, stated conversion.

Explicitly forbidden equivalences (each was enforced):
- concentration ≠ uptake/clearance rate;
- mRNA/protein expression ≠ transporter kinetics (Vmax/Km);
- cytokine level ≠ cytokine production/feedback rate;
- receptor/transporter density ≠ signaling-strength gain;
- a measured time constant (ms/s) ≠ a model time constant (hours);
- animal-model value ≠ human-disorder value;
- numerical existence or fitting inside slider bounds ≠ support.

## Classification standard (per disorder–parameter cell)

- **A — Direct quantitative calibration:** strong, directly applicable evidence yields a value/change translatable to the parameter with defensible assumptions.
- **B — Strong indirect quantitative calibration:** multiple converging quantitative sources + a transparent, defensible translation.
- **C — Directional only:** a plausible direction, no defensible magnitude.
- **D — Contradictory / context-dependent:** findings differ by study, subgroup, medication, preparation, or compartment.
- **E — Insufficient:** no adequate evidence for a direction or a number.

Only A and B may carry a proposed number (with value, uncertainty/range, calculation, sources, assumptions). C, D, E carry no number. A value is never chosen because it fits the slider range or produces interesting dynamics; no arbitrary percentages or round numbers.

## Range vs point estimate

Where a point estimate is unjustified, a defensible interval is considered only if it can be (a) attributed to a specific source of variability (experimental, translational, or population), (b) justified for a deterministic model, and (c) mapped into the parameter's bounds, and only if the model can distinguish values inside it. A confidence interval for a measured biological outcome is NOT an allowable model-parameter range.

## Identifiability gate

Before any numeric proposal, the parameter must pass four distinct tests (not interchangeable): biologically measurable; mathematically identifiable in NeuroAdapt; estimable from available evidence; calibrated-and-validated. The known confounds (V_G·U product; V_G/K_G joint; k_Cy/k_off; eta2/lambda2 exact degeneracy; r7/k_X7 near-degeneracy; k_E with frozen k_T) are applied as hard filters — a combined-effect-only constraint never licenses separate values.

## Deliverables

The eleven files listed in the task, all in this directory. The matrix preserves all 68 disorder–parameter cells; the proposed-values table marks every unsupported value as unchanged/not-calibrated.

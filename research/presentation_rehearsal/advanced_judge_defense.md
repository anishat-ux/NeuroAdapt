# Advanced judge defense

28 challenging questions in eight categories, each with a 15-30 s short answer and a 45-90 s detailed answer. All answers are consistent with the finalized evidence and limitations; none claims biological validation or disorder reproduction. Where evidence is insufficient, the answer says so and names what would be needed.

---

## A. Neuroscience and biological mechanisms

**A1. Why include astrocytes and microglia at all?**
Short: Because neurons don't act alone - astrocytes clear glutamate and microglia modulate the environment, and those interactions are exactly what the project is about. Most models leave them out.
Detailed: The research question is whether neuron-glia communication changes vulnerability to repeated input. You can only ask that if glia are in the model. Astrocytes clear the main excitatory signal and carry a calcium signal; microglia sense nucleotides and can become reactive and produce cytokines. Including them lets me turn those specific mechanisms on and off and watch the whole-circuit consequence, which a neuron-only model cannot do.

**A2. Your glutamate handling is one lumped pool. Isn't real glutamate handling far more complex?**
Short: Yes - it's a deliberate simplification of an ambient extracellular pool, not synaptic-cleft dynamics, and I label it that way.
Detailed: Real clearance happens in milliseconds at the synaptic cleft with multiple transporter subtypes. My G variable is a slow, ambient, extrasynaptic pool with one saturating uptake term. That's a standard modeling abstraction, but it means a millisecond cleft measurement is not the same quantity as my variable - which is one reason I don't claim to have calibrated it.

**A3. Why is calcium in the model if it does nothing?**
Short: It's observational - the coupling that would let it affect the circuit is switched off in the frozen configuration, so it's a readout, not a driver, and I say so.
Detailed: Astrocyte calcium is biologically central, so I track it. But turning on its downstream coupling (rho_A) is a contested assumption I can't justify, so it's off. Rather than quietly ship a variable that does nothing or turn on an unjustified pathway, I keep it visible and explicitly label it observational. It's honest about an open question.

**A4. Microglial "reactivity" is a single number. Real microglia have many states - isn't that misleading?**
Short: It's an abstract index, not a cell count or phenotype, and it's labeled as such.
Detailed: Microglia have complex, graded phenotypes and resolve over days. My Mr is one scalar in 0-1 representing an overall reactive tendency. That is a simplification I disclose; I never equate it with a marker or a cell fraction. It captures a drive-up / resolve-down behavior, not the full biology.

## B. Mathematical modeling

**B1. What evidence supports the specific equations you chose?**
Short: The functional forms are standard textbook ones; the numbers are exploratory. I keep that split explicit.
Detailed: Saturable transporter uptake, first-order clearance, and a three-factor dopamine-gated plasticity rule are conventional and each maps to a line of code and a literature note. I don't claim the forms are uniquely correct or that the parameter values are measured - the forms are conventional, the values are placeholders.

**B2. How do you know the bistability isn't a numerical artifact?**
Short: I checked it directly - the second state is a genuine equilibrium of the no-input equations, and it's stable across solvers and tolerances.
Detailed: I solved for the no-input steady state from the persistent end-state and found a true root (residual about 3.6e-15), and the recovery/persistent boundary moves by less than about one part in a million across five solvers and tolerance settings. So it's a property of the equations, not of the numerical method. It is still mathematical bistability, not experimentally demonstrated biological bistability.

**B3. Your system is deterministic. Real biology is noisy - does that invalidate it?**
Short: It's a deliberate choice to study the underlying dynamics cleanly; noise would be a reasonable future extension.
Detailed: A deterministic model makes the mechanisms and tipping points visible and reproducible, which is what I wanted for an honest first analysis. Adding noise could change basin boundaries and is a sensible next step, but it wouldn't change the identifiability conclusions, which are about structure, not noise.

## C. Parameter selection and calibration

**C1. Why should anyone trust a model whose parameters aren't biologically calibrated?**
Short: Trust it as a transparent, reproducible exploration tool and an honest evidence review - not as a calibrated predictor, which I never claim it is.
Detailed: The value isn't a prediction; it's (1) a tool whose every assumption is documented and testable, and (2) a result about what the evidence does and doesn't support. I'm explicit that the numbers are exploratory. A model you can fully inspect and that tells you its own limits is more trustworthy than one with impressive but unjustified numbers.

**C2. Where did the parameter values come from?**
Short: They're exploratory placeholders chosen so the model has a self-consistent resting state, not measurements.
Detailed: The registry labels every default as exploratory. I picked values that give a stable, sensible baseline, then studied the model's behavior and sensitivity. I did not fit them to data, and I say so - calibration would require measurements and unit mappings I don't have.

**C3. Your evidence registry - were those citations actually verified?**
Short: They started as recalled, unverified entries; later I verified DOIs and read abstracts, recording the level per source. A citation alone never means a parameter is calibrated.
Detailed: The registry began as a tracking list written from memory. In later stages I verified specific DOIs through a public database and read abstracts, and a few full texts, and recorded the verification level for each source. Not every entry got the same scrutiny, and I treat the registry as a starting point, not as evidence that any parameter is biologically set.

**C4. Why didn't the four disorder profiles get different values?**
Short: Because across 68 disorder-parameter combinations, none had evidence strong enough to justify a specific number - so I kept them identical rather than invent differences.
Detailed: For each parameter and disorder I asked whether a measurement of the same process, in the same compartment, in compatible units, supported a value. The answer was none: a few directions, several contradictions (the one functional uptake study in schizophrenia found no change), mostly no data. Faking multipliers to separate the graphs would be bad science, so I documented the gap instead.

## D. Model validation

**D1. How would you validate this against real human or animal measurements?**
Short: Put the variables on real scales, then test predictions against data the model wasn't fitted to - starting with a glutamate-uptake curve.
Detailed: Validation would need (1) a physical concentration scale (e.g. real resting glutamate), (2) a model-time-to-real-time mapping, (3) a functional measurement of the key process in the right region, and (4) comparison of the model's clearance/recovery to independent data. None of that is done, which is exactly why I report model behavior, not biological predictions.

**D2. What experiment could disprove one of your model's predictions?**
Short: A striatal glutamate-uptake measurement that, once the scale is fixed, contradicts the model's clearance behavior would falsify that part.
Detailed: As a biological claim the model isn't yet testable because it's uncalibrated - which is why I make no biological predictions. As a mathematical object it's falsifiable and tested by 911 automated checks. The first genuinely biological test would be calibrating glutamate uptake and then checking whether the model's recovery dynamics match data; a mismatch would disprove that mechanism's implementation.

**D3. How can you distinguish a mathematical artifact from a biologically meaningful behavior?**
Short: I can only confirm the first directly; the second I can't claim yet, and I don't.
Detailed: For mathematical behaviors - bistability, the boundary, identifiability - I test robustness across solvers, tolerances, and step sizes, so I can tell a real model property from a numerical glitch. Whether a model property is biologically meaningful is a separate question that needs calibration and comparison to data, which I haven't done, so I present those behaviors as model properties only.

## E. Psychiatric-disorder interpretation

**E1. Does this diagnose, predict, or reproduce psychiatric disorders?**
Short: No - no diagnosis, no individual prediction, no disorder reproduction. Generic input, abstract variables.
Detailed: The stimulation is a generic pulse train with no drug or dose; the variables are normalized; the disorder profiles are identical to the baseline. The project explicitly makes no clinical or individual claim. The disorder names mark where future evidence would go, not where I claim to be.

**E2. A persistent high-stress state looks like a disease outcome. Why isn't it?**
Short: It's a second stable mathematical state of the equations, not a claim about anyone's symptoms.
Detailed: The model has two no-input equilibria; "persistent" means the trajectory settled on the high-stress one. I verified it's a true equilibrium. Calling it a disease would require biological calibration and validation I don't have, so I describe it strictly as a mathematical outcome.

**E3. Then isn't the whole disorder framing misleading?**
Short: It would be if I faked differences. I did the opposite - kept them identical and said why - so the framing is honest about being aspirational.
Detailed: The disorders define the project's intended scope and show the method for how one would eventually be parameterized. Because I refuse to invent values, the framing can't mislead a judge who reads the on-screen note: identical means "not yet," not "modeled."

## F. Originality and scientific contribution

**F1. What is genuinely original here?**
Short: An integrated neuron-astrocyte-microglia reward-circuit model plus a disciplined, reproducible evidence-and-identifiability review that concluded "no defensible disorder values yet" and refused to fabricate them.
Detailed: The equations use standard forms and standard techniques, so I don't claim a new method. What's distinctive at the project level is combining the three cell types in one reward-circuit model and, more importantly, the rigor: a documented review of 68 disorder-parameter cells, identifiability proofs, and the decision to stay honest. I haven't done a field-wide priority search, so I call these distinctive project features, not field firsts.

**F2. What's the strongest criticism a computational neuroscientist could make?**
Short: That it's an uncalibrated toy model whose parameters and timescale aren't tied to data - which is fair, and exactly what I disclose.
Detailed: A specialist could say the lumping is severe, the parameters are arbitrary, time isn't mapped, and so no biological conclusion follows. I agree, and that's precisely my stated position: the contribution is the transparent framework and the honest identifiability analysis, not biological results. The criticism strengthens, rather than undermines, the restraint.

**F3. Isn't "we found we can't calibrate it" just a failure?**
Short: No - it's a rigorous negative result that prevents false claims and points to the exact missing measurement.
Detailed: Negative and identifiability results are underreported precisely because they're not flashy. Establishing that current evidence can't justify disorder-specific values - and showing structurally why, and what single experiment would change it - is a genuine, defensible outcome that keeps the project honest.

## G. Experimental design and future research

**G1. What would make this project scientifically unsuccessful?**
Short: Assigning disorder-specific numbers it can't justify, or presenting model behavior as biology.
Detailed: The failure mode is overclaiming - faking differences, calling the baseline a healthy brain, or reading a persistent state as a symptom. I built the documentation and the on-screen notes specifically to avoid that. Success is an honest, reproducible tool with a clear map of the unknowns.

**G2. What's the single most valuable next experiment?**
Short: A striatal, astrocyte-specific glutamate-uptake curve across several concentrations, plus the resting glutamate level.
Detailed: That measurement, with a model-time mapping, would let me put the two glutamate parameters on a real scale (jointly, since they're coupled) and begin testing disorder directions quantitatively. It's the highest-leverage step because glutamate uptake is the most influential and most nearly measurable mechanism in the model.

**G3. Why can't you just use published Km/Vmax numbers for glutamate?**
Short: They're on the transporter/cleft scale and timescale, while my variable is a normalized ambient pool - different quantities.
Detailed: Published kinetics (e.g. cloned-transporter Km of tens of micromolar) describe the protein or the synaptic cleft. My K_G is a half-saturation of a normalized ambient pool whose physical scale isn't fixed, and my calibration holds the resting level at 1 regardless of the value - so a single number or a resting level can't pin it. I'd need a concentration-response curve plus a scale.

## H. Software reliability and reproducibility

**H1. How do I know the results are reproducible and not a bug?**
Short: The engine is deterministic with fixed trajectory hashes, 911 automated tests pass, and experiments are saved immutably.
Detailed: Each run produces a fixed hash, so identical inputs give identical, verifiable outputs. The test suite checks mathematical invariants. Saved experiments are written once, never overwritten, and verified by checksum on load, so a stored result can't silently drift. That's software validation - it confirms the code does what the equations say, not that the equations are biologically right.

**H2. Isn't the identical-profiles comparison pointless if everything matches?**
Short: It proves the workflow and is the honest baseline any future, evidence-based change would depart from.
Detailed: The comparison demonstrates independent saving, retrieval, and side-by-side analysis - real engineering - and establishes the baseline. The moment a defensible disorder value exists, it will show up as a departure from this identical baseline, recorded with its evidence. So the identical comparison is the control, not a dead end.

**H3. Could a demo failure embarrass you, and how do you handle it?**
Short: Failures are handled gracefully - invalid runs are rejected clearly and stored as "failed" without affecting others; I'd just pick a valid value.
Detailed: I tested the failure paths: an invalid configuration gives a clear "no stable baseline" message and a failed record; the empty-store and malformed-record cases don't crash. If a panel is slow to draw I wait the few seconds for Plotly. There's no data loss path, so a hiccup is recoverable live.

---

## Questions that remain genuinely hard (flagged honestly)
- **D1/D2 (validation/falsification):** the honest answer is "not yet testable biologically because uncalibrated." This is defensible but will not satisfy a judge who wants a biological result; the right move is to own it and name the calibration experiment.
- **F1 (originality):** without a priority search I can only claim project-level distinctiveness, not a field first. Say exactly that.
- **A2/G3 (glutamate scale):** the compartment/timescale mismatch is subtle; lead with the plain version ("the resting level is always 1, so measuring it tells you nothing about these knobs; you'd need to measure uptake across several glutamate levels").
No question in this set lacks a defensible answer, provided the answer stays within "model behavior + honest unknowns" and never claims biology.

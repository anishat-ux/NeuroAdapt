# Judge questions and answers

Honest, defensible answers. They do not overstate the project. Each draws on the frozen model and the prior research stages.

**Q. Why these four disorders (BD, MDD, schizophrenia, ADHD)?**
They were selected as the project's predefined scope at the outset - conditions in which altered glutamate and immune signaling have been *proposed*. Their inclusion is not a ranking of scientific importance, prevalence, or how much they appear in the neuron-glia literature; we did not run such a ranking. We built them as named slots to investigate, then tested, parameter by parameter, whether the evidence supported modeling any of them - and it largely did not.

**Q. Why are all five primary configurations currently identical?**
Because we reviewed the evidence parameter by parameter and found no disorder-specific number defensible: across 68 disorder-parameter combinations, none reached direct or indirect quantitative support. Rather than invent differences, we kept them equal to the Reference.

**Q. If they're identical, what's the point of comparing them?**
Three things. First, it proves the five-experiment workflow (independent runs, saving, retrieval, comparison) works and is reproducible. Second, it is the honest scientific baseline: any future, evidence-supported change will show up as a departure from this identical baseline, recorded with its evidence. Third, it demonstrates the method - how we would evaluate a disorder-specific claim - without faking a result.

**Q. Does this model a normal human brain?**
No. The Reference is a self-consistent mathematical baseline, not a clinically verified healthy brain. We say this in the app and the documentation.

**Q. Where did your parameter values come from?**
They are exploratory placeholders chosen so the model has a self-consistent resting state, not measured values. The registry labels every default as exploratory. We were explicit rather than implying calibration we don't have.

**Q. Why haven't you assigned different values to each disorder?**
Because doing so defensibly needs a measurement of the same process in the same compartment, in compatible units. The literature gives directions (e.g. possibly reduced astrocytic glutamate uptake in depression) and sometimes contradictions (the one functional uptake study in schizophrenia found no change), but no numbers we could justify. Inventing multipliers to separate the graphs would be bad science.

**Q. How do you know the equations represent biological processes?**
We don't claim they're validated. The equations encode well-established *qualitative* mechanisms - saturable astrocytic glutamate uptake, microglial reactivity and resolution, dopamine-gated D1/D2 plasticity - each tied to its place in the code and to the literature. The *forms* are standard; the *numbers* are exploratory. We keep that distinction explicit. (On the citations: our internal evidence registry began as a tracking list whose entries were "recalled, unverified"; later research stages verified specific DOIs and read abstracts, and a few full texts, recording the verification level per source. A registry entry or a citation by itself never establishes that a parameter is biologically calibrated.)

**Q. What evidence supports the glutamate-uptake mechanism?**
The saturable (Michaelis-Menten) *form* is standard and supported by transporter kinetics (e.g. cloned EAAT Km measurements) and striatal clearance measurements. But those are on the transporter or synaptic-cleft scale and timescale, while our variable is a normalized ambient pool on a model timescale - so they support the shape, not our specific V_G and K_G.

**Q. Why can't existing measurements directly calibrate your parameters?**
Two missing links: a physical reference concentration (our baseline is defined as 1, not measured) and a mapping from model time to real time. Also, the model's calibration recomputes a release term so the resting glutamate stays at 1 for any V_G/K_G - so a resting level tells you nothing about them, and a single clearance curve fixes only a combination of V_G and K_G, not each separately. We proved this in our identifiability analysis.

**Q. What does a persistent state actually mean?**
The equations have two stable no-input states. "Persistent" means that after stimulation the trajectory settles on the high-stress one instead of returning to rest. It is a mathematical property of the system, not a claim that a person's symptoms persist.

**Q. Can the simulation predict an individual's psychiatric condition?**
No. It makes no diagnosis and no individual prediction. It uses a generic stimulation, no drug or dose, and abstract normalized variables.

**Q. What are the biggest scientific limitations?**
Not validated; exploratory parameter values; normalized variables and an uncalibrated timescale; lumped single-pool representations of complex cell biology; several parameters confounded or structurally inseparable; and no defensible disorder-specific values, so the four disorder profiles are identical to the baseline.

**Q. What would you investigate next?**
The single highest-value measurement: a striatal, astrocyte-specific glutamate-uptake curve across several concentrations, plus the resting ambient glutamate level in the same tissue, and a decision on the model-time mapping. That would let us place V_G and K_G on a real scale and start testing disorder directions quantitatively.

**Q. How could this project be falsified or shown to be wrong?**
Two levels. As a *mathematical* object it is fully testable and tested: 911 automated tests check its invariants, and its behavior - the two stable states, the sharp V_G/K_G boundary, the identifiability results - is reproducible, so a bug or a wrong derivation would show up. As a *biological* claim it is not yet testable, precisely because it is uncalibrated - which is why we make no biological claims. It would become falsifiable once we calibrate the glutamate parameters against a real uptake measurement; we specify exactly that experiment.

**Q. What does the evidence registry's verification status mean?**
The registry is an internal tracking list of mechanisms and candidate citations. Its original entries were marked "recalled, unverified" - written from memory and not yet checked. In later stages we verified specific DOIs through a public database and read the abstracts (a few full texts), recording the verification level for each source. The registry is a starting point, not evidence that a parameter is calibrated; the support for any statement comes from the specific studies we later checked, not from the registry entry itself, and not every record received the same level of verification.

**Q. Why is calcium observational rather than a calibrated causal mechanism?**
Astrocytic calcium is central to astrocyte biology, so the model tracks it. But the pathway that would let calcium influence the rest of the circuit (a coupling we call rho_A) is switched off in the frozen configuration. With it off, calcium is computed and displayed but changes no outcome - a readout, not a driver. We left it visible and labeled it "observational" rather than quietly including a variable that does nothing or turning on a contested coupling we cannot justify.

**Q. How would the model be validated against actual biological measurements?**
It is not validated now. Validation would require placing the model's variables on real scales and then comparing its predictions to independent data: measure a striatal astrocytic glutamate-uptake curve (and the resting glutamate level) to fix the glutamate parameters, decide how model time maps to real time, then check whether the model's clearance and recovery behavior matches data it was not fitted to. Until that is done we report model behavior, not biological predictions.

**Q. Why should a judge trust a simulation whose disorder-inspired profiles currently have identical values?**
Trust it as an *honest, reproducible tool*, not as a disorder model. The identical values are the result we are most confident in: we reviewed the evidence for every parameter and every disorder (68 combinations) and found none strong enough to justify a different number, so we did not invent one. What a judge can trust is that the workflow is reproducible, the mathematics is tested, and the project states exactly what it does and does not know. Faked differences would be the thing *not* to trust.

**Q. What would be required before claiming a disorder-specific profile represents a biological condition?**
A chain we have not completed: (1) a physical scale for the model's variables (e.g. the real resting glutamate level), (2) a model-time-to-real-time mapping, (3) a *functional* measurement of the relevant process in the right brain region in that disorder - not expression levels or a different compartment, (4) a defensible way to separate confounded parameters, and (5) independent data to check the result against. Only then would a disorder profile be a calibrated hypothesis - and even then a research model, not a clinical one.

## The three questions judges are most likely to ask
1. "If the five are identical, what's the point?" - answered above (workflow proof + honest baseline + method demonstration).
2. "Does this represent a real/normal brain?" - no; mathematical baseline, exploratory values.
3. "Where did the numbers come from / why no disorder values?" - exploratory placeholders; no defensible disorder number exists yet, and we refused to invent them.

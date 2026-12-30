# Final poster content

Proposed poster text, ready to lay out per `research/presentation_rehearsal/science_fair_display_plan.md`. Written for a general science-fair judge while retaining real technical detail. Simulation results are clearly separated from biological conclusions. The results section uses only verified findings; no data, percentages, graph values, or biological measurements are invented.

Honesty rules held throughout: the Reference is a mathematical baseline (not a normal brain); the four disorder-inspired profiles are hypothetical and currently identical to the Reference; "persistent" is a mathematical state (not a symptom); variables are normalized (resting = 1), not concentrations; time is simulation hours (not real time); bistability is a verified model property (not demonstrated biology); the 911 tests validate software, not biology.

---

## 1. Title

**NeuroAdapt: an exploratory neuron–astrocyte–microglia model of a reward circuit, and an honest test of what its parameters can support**

*An interactive mathematical model and a disciplined evidence review.*

---

## 2. Abstract

Most computational models of brain reward circuits represent only neurons, but neurons depend on glial partners: astrocytes clear the excitatory signal glutamate, and microglia modulate the immune environment. NeuroAdapt models a small reward circuit with all three cell types as twelve coupled differential equations, and asks whether altered neuron–glia communication changes how the circuit recovers from repeated stimulation. The model is deterministic, with normalized variables and simulation-hour time. Its verified findings are mathematical: the equations have two stable no-input states (bistability), and several parameters are confounded or only jointly identifiable. Reviewing 68 disorder-parameter combinations, none had evidence strong enough to justify a disorder-specific value, so four disorder-inspired profiles stay identical to the baseline. The contribution is a transparent, reproducible tool plus an honest evidence-and-identifiability review.

---

## 3. Research question

**Does altered communication between neurons and their support cells (astrocytes and microglia) change how well a small reward circuit recovers from repeated stimulation — does it return to rest, or stay stuck?**

This is a question about the behavior of the model's equations, not a clinical question about patients.

---

## 4. Background

Neurons are the brain's signaling cells, but they do not work alone:
- **Astrocytes** are support cells that clear **glutamate**, the main excitatory neurotransmitter, so it does not build up.
- **Microglia** are the brain's immune cells; they sense their environment and can shift into a reactive, inflammatory state and then resolve.

Many brain conditions are thought to involve this **neuron–glia teamwork**, not neurons alone. Most reward-circuit models leave glia out, so they cannot ask how that teamwork affects the circuit. A model that includes all three cell types can.

*(This section states general, textbook motivation from the literature, not results of this project.)*

---

## 5. Research objective

**Build an integrated, fully inspectable model of this three-cell reward circuit, then determine honestly whether current experimental evidence supports disorder-specific parameter values.**

If stated as a hypothesis, it is a **model-behavior** hypothesis: slowing astrocytic glutamate clearance will, past a threshold, push the model from recovery into a persistent high-stress state. This is a prediction about the equations, not about real brains.

---

## 6. Methods

- **Twelve coupled differential equations** solved deterministically over time.
- **Normalized variables** (each resting level defined as 1) and **simulation-hour time**, because the absolute physical scales are not fixed by measurement.
- **Five saved, timestamped experiments**: a Reference baseline plus four disorder-inspired profiles (bipolar disorder, major depression, schizophrenia, ADHD).
- **A documented evidence registry** recording the literature behind each mechanism's *form* and the verification status of each source.
- **Parameter identifiability and sensitivity analysis** to find which parameters can and cannot be separated.
- **911 automated tests** of the engine's mathematical invariants.

Every parameter value is an **exploratory placeholder** giving a self-consistent baseline — **not fitted to data**. There is no mapping from model time to real time.

---

## 7. Model architecture

The twelve state variables (names used in the code):
- **D** — dopamine input; **W1**, **W2** — synaptic strength of the D1 and D2 neuron pathways.
- **G** — ambient glutamate (a single lumped pool); **Ca** — astrocytic calcium.
- **Nu** — nucleotides; **Ad** — adenosine; **Mr** — a scalar microglial reactivity index; **Cy** — a lumped cytokine index.
- **U** — astrocytic clearing capacity; **S** — accumulated stress; **R** — repair reserve.

Key couplings: astrocytes clear glutamate with a saturating (Michaelis–Menten) uptake term; microglia ramp up and resolve; dopamine gates D1/D2 plasticity. **Astrocytic calcium is observational** — the coupling (rho_A) that would let it feed back is off in the frozen configuration, so calcium is shown but changes no outcome.

*(A boxes-and-arrows schematic drawn from the equation structure; the lumped pools stand in for far more complex cell biology.)*

---

## 8. Experimental design

- Each of the five profiles runs as an **independent, saved experiment** under the same generic stimulation protocol (no drug, no dose).
- Results are compared side by side on **eight panels** plus a numeric table.
- The **Explore page** allows a single-parameter "what-if": a hypothetical altered condition is overlaid on the Reference. These Explore changes are deliberately **un-named** and kept separate from the named disorder profiles.
- A **Custom Brain** workflow lets a user build and save a labeled exploratory configuration starting from the Reference.
- Storage is write-once and checksum-verified, so a saved result cannot silently change.

---

## 9. Results

**Verified findings only.**

1. **The five-profile comparison is identical by design.** Running all five profiles produces eight overlay panels on which every curve coincides. This is intentional: an evidence review of **68 disorder-parameter combinations** (four disorders × seventeen adjustable parameters) found **none** with evidence strong enough to justify a disorder-specific value (0 reached the top two evidence classes; the single functional striatal glutamate-uptake study in schizophrenia reported no change). Rather than invent differences, the profiles were kept equal to the Reference. **Identical curves mean "no defensible numbers yet," not "these disorders are biologically the same."**

2. **The model has two stable no-input states (bistability).** After stimulation, a trajectory either recovers or settles into a persistent high-stress state. This was verified as a genuine property of the equations (a true no-input equilibrium with residual on the order of 1e-15; the recovery/persistent boundary barely moves across multiple solvers and tolerances). It is **mathematical bistability, not experimentally demonstrated biological bistability.**

3. **Key parameters are confounded or only jointly identifiable.** The two glutamate parameters, **V_G** (maximal clearance rate) and **K_G** (half-saturation level), sit near a sharp recovery/persistent boundary and cannot be separated from current data: the resting level cannot constrain them, and a single clearance curve fixes only a combination of the two. Uptake depends on the product **V_G × U**, confounding V_G with the capacity state. Two D2-plasticity parameters enter only as a product, making them structurally inseparable.

*(Figures: the eight-panel five-condition comparison from the app; the Explore-page overlay of a hypothetical lowered-V_G condition against the grey-dashed Reference. All figures are the app's own output; axes are normalized multiples of resting level and time is simulation hours.)*

---

## 10. Scientific interpretation

- **What the model can show:** how this circuit, under these equations, responds to repeated stimulation; where it has tipping points; and which parameters are influential or confounded.
- **What the model cannot show:** real-brain behavior, physical concentrations, real time, diagnoses, or disorder-specific biology — because the numbers are exploratory and uncalibrated.
- The identical five-profile comparison is the **honest baseline**: the moment a defensible disorder value exists, it will appear as a departure from this baseline, recorded with its evidence.

**No biological or clinical conclusion follows from these results.** Persistent states and bistability are mathematical, not clinical or experimentally biological.

---

## 11. Limitations

- **Not validated; exploratory parameters** — a transparent hypothesis generator, not a predictor.
- **No defensible disorder-specific values** — the four disorder profiles are identical to the Reference.
- **Normalized variables and uncalibrated timescale** — no concentrations, no model-time-to-real-time mapping.
- **Lumped, phenomenological biology** — one glutamate pool, one calcium variable, one microglial index, one cytokine index, population-level neurons.
- **Identifiability limits** — V_G/K_G jointly identifiable and confounded with U; two D2 parameters inseparable; calcium observational (rho_A off).
- **No diagnosis, prediction, drug, or dose.** The Reference is a baseline, not a healthy brain.
- Published glutamate kinetics are on the transporter/synaptic-cleft scale and timescale, a different quantity from the model's ambient pool, so they cannot calibrate V_G/K_G.

---

## 12. Future research

1. **Pin the glutamate scale (highest value):** a striatal, astrocyte-specific glutamate-uptake curve across several concentrations spanning the saturation knee, in absolute units, with the resting ambient glutamate measured in the same tissue at rest.
2. **Decide a model-time-to-real-time mapping**, which unblocks every rate parameter's physical meaning.
3. **Separate V_G from U** with an independent uptake-capacity measurement.
4. **Obtain functional (not expression) disorder-specific striatal measurements** to turn a direction into a defensible magnitude.
5. Later: add noise; justify and measure the calcium coupling; attempt one calibrated, falsifiable prediction.

A mismatch in the calibrated uptake test would (correctly) falsify that mechanism's implementation.

---

## 13. References

The literature supports the *functional forms* of the mechanisms and frames the evidence review; it does **not** calibrate any parameter value. Each source's verification status is recorded honestly in the research record (verified DOI/abstract vs recalled-unverified).

- Arriza et al. 1994 — cloned glutamate-transporter (EAAT) kinetics; transporter affinity, not the model's ambient half-saturation.
- Thomas et al. 2009 — striatal glutamate clearance (applied-bolus, seconds timescale).
- Dvorzhak et al. 2019 — perisynaptic glutamate decay, wild-type vs Huntington (synaptic-cleft, milliseconds).
- Schlag et al. 1998; Petr et al. 2015 — astrocytic uptake regulation and cell-type split (fold/relative only).
- Choudary et al. 2005; Enache et al. 2019; O'Donovan et al. 2024 — disorder proxies (expression/level, or a null functional result).
- Gurney 2015; Shen et al. 2008 — support for the three-factor dopamine-gated plasticity *form*.
- Flanagan et al. 2018; Vaughan et al. 2018 — related computational models with structures incompatible for direct value transfer.

*(Full source details and per-entry verification status live in the research folders; a citation here supports a mechanism's form or the evidence review, never a calibrated parameter value.)*

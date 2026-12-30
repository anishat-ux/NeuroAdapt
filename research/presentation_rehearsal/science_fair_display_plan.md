# Science fair display plan

A poster and table layout for NeuroAdapt. For each section: what to put on it, a useful visual, text to emphasize, and the qualification that must appear so nothing implies validated biology. Screenshot and graph recommendations point only to outputs the running app actually produces; no graph values are invented and no screenshots are fabricated.

Honesty rules carried through every section: the Reference is a mathematical baseline, not a normal brain; the four disorder-inspired profiles are hypothetical and currently identical to the Reference; "persistent" is a mathematical state, not a symptom; variables are normalized (resting = 1), not concentrations; time is simulation hours, not real time; bistability is a verified model property, not an experimentally demonstrated biological fact; the 911 tests validate the software, not the biology.

---

## Recommended poster layout

A standard tri-fold or single large board, read left column -> center -> right column.

```
+----------------------------------------------------------------------+
|                     TITLE + one-line framing                         |
+------------------+------------------------+------------------------- +
| Abstract         | Model architecture     | Results                  |
| Research question| (schematic + module    | (8-panel comparison       |
| Background       |  list)                 |  screenshot)             |
| Hypothesis/      | Methods                | Scientific interpretation|
|   objective      |                        | Limitations              |
|                  |                        | Future directions / refs |
+------------------+------------------------+------------------------- +
```

Keep the left column conceptual, the center methodological, the right column results-and-honesty. A judge should be able to reach the "why the graphs are identical" explanation within one reading path.

---

## Section-by-section plan

### 1. Title
- **Content:** "NeuroAdapt: an exploratory neuron-astrocyte-microglia model of a reward circuit, and an honest test of what its parameters can support." A one-line subtitle naming it an interactive mathematical model / teaching tool.
- **Visual:** project name, your name, small schematic icon of three cell types.
- **Emphasize:** "exploratory model."
- **Must appear:** the word "exploratory" or "model" in the title itself, so the framing is set before anything else is read.

### 2. Abstract
- **Content:** three to four sentences: what the model is (12-variable ODE circuit with neurons, astrocytes, microglia), the question (does neuron-glia communication change recovery from repeated input), what was done (built the model; reviewed evidence for disorder-specific parameters; ran identifiability analysis), and the main result (no evidence justified disorder-specific values, so profiles stay identical to the Reference; the contribution is the transparent tool plus the honest evidence/identifiability review).
- **Visual:** none; keep it short.
- **Emphasize:** "no defensible disorder-specific values yet."
- **Must appear:** that the main result is a negative/identifiability result, not a biological finding.

### 3. Research question
- **Content:** "Does altered communication between neurons and their support cells (astrocytes, microglia) change how well a reward circuit recovers from repeated stimulation?"
- **Visual:** a simple recover-vs-stuck sketch (two trajectory shapes).
- **Emphasize:** "recover vs stay stuck."
- **Must appear:** that this is a question about model dynamics, not a clinical question.

### 4. Background
- **Content:** neurons don't act alone; astrocytes clear glutamate, microglia sense trouble and can become reactive. Most reward-circuit models omit glia. Define astrocyte, microglia, glutamate in one line each.
- **Visual:** a labeled cartoon of a synapse with an astrocyte clearing glutamate and a microglial cell nearby (conceptual, hand-drawn or clip-style; not model output).
- **Emphasize:** the three cell types and their one-line roles.
- **Must appear:** nothing here should be attributed to the model's own results; it is motivation from the literature. Keep biological statements general and uncontroversial.

### 5. Hypothesis / objective
- **Content:** objective form is safer than a predictive hypothesis: "Build an integrated, inspectable model of this three-cell circuit, then determine honestly whether current experimental evidence supports disorder-specific parameter values." If a hypothesis is required by the fair, phrase it as a model-behavior hypothesis ("slowing glutamate clearance will, past a threshold, push the model from recovery to a persistent high-stress state") and label it a model prediction, not a biological one.
- **Visual:** none.
- **Emphasize:** "determine honestly whether evidence supports disorder-specific values."
- **Must appear:** any hypothesis is about model behavior, not about real brains or patients.

### 6. Methods
- **Content:** 12 coupled differential equations; deterministic solver; normalized variables (resting = 1) and simulation-hour time; five saved, timestamped experiment records (Reference + four disorder-inspired); a documented evidence registry; identifiability/sensitivity analysis; 911 automated tests. State plainly that parameter values are exploratory placeholders, not measurements.
- **Visual:** a small flow diagram: Build equations -> Set exploratory defaults -> Review evidence per parameter per disorder -> Run & save experiments -> Compare -> Report what is and isn't supported.
- **Emphasize:** "exploratory placeholders, not fitted to data" and "identical inputs reviewed against evidence."
- **Must appear:** that no parameter was calibrated to measurements and no model-time-to-real-time mapping exists.

### 7. Model architecture
- **Content:** list the 12 variables in plain terms (dopamine input; D1 and D2 neuron populations; astrocyte glutamate and calcium; microglial nucleotides, adenosine, reactivity, cytokines; synaptic strength; accumulated stress; repair reserve). Note which couplings are active and that astrocyte calcium is observational (its downstream coupling is off in the frozen configuration).
- **Visual:** a boxes-and-arrows wiring diagram of the 12 variables (schematic you draw from the equation structure, not a screenshot). Mark the calcium readout as observational.
- **Emphasize:** three cell types in one circuit; calcium is a readout, not a driver.
- **Must appear:** that the diagram is the model's structure, and that one abstraction (single lumped glutamate pool, scalar microglial reactivity index) stands in for far more complex biology.

### 8. Results
- **Content:** (a) the five-profile comparison with all curves identical, and the on-screen note that identical output is expected and does not show biological equivalence; (b) the verified bistability / tipping point from the Explore page; (c) headline identifiability facts (e.g. coupled glutamate parameters, the single functional schizophrenia uptake study showing no change, 68 disorder-parameter cells with no defensible value).
- **Visual (recommended screenshots, all real app output):**
  - The **8-panel five-condition comparison** from Saved Experiments after "Run all five" (panels: dopamine; D1; D2; synaptic W1/W2; astrocyte calcium and glutamate; microglia and cytokines; stress and reserve; recovery). This is the central image: identical overlays are the point.
  - The **Explore-page overlay** of a hypothetical altered condition (one step lower glutamate clearance, V_G) against the grey-dashed Reference, showing glutamate rising and, near the boundary, a flip to persistent.
  - Optionally the **metric comparison table** beneath the panels, to show the numbers match.
- **Emphasize:** "identical on purpose"; "tipping point is a verified property of the equations."
- **Must appear:** axes are normalized multiples of resting level, not concentrations; time is simulation hours; the Explore change is an un-named hypothetical, not a disorder; capture screenshots from your own run rather than redrawing or inventing curve values.

### 9. Scientific interpretation
- **Content:** what the results mean and don't. The model shows how this circuit responds to repeated stimulation and where it has tipping points; the evidence review shows current data can't justify disorder-specific numbers; the identical comparison is the honest baseline any future evidence-based change would depart from.
- **Visual:** a two-column "can show / cannot show" box (can: model dynamics, tipping points, which parameters are influential or confounded; cannot: real-brain behavior, concentrations, real time, diagnoses, disorder-specific biology).
- **Emphasize:** "a transparent tool plus an honest evidence review is the contribution."
- **Must appear:** explicitly that no biological or clinical conclusion follows, and that persistent states and bistability are mathematical, not clinical or experimentally biological.

### 10. Limitations
- **Content:** uncalibrated (exploratory values); not validated against biological data; normalized variables and simulation time (no physical scale or real-time mapping); severe lumping (one glutamate pool, scalar microglial index); deterministic (no noise); calcium coupling off; makes no diagnosis or prediction; the glutamate-uptake literature is on a different compartment/timescale than the model variable, so published Km/Vmax can't pin the parameters.
- **Visual:** a plain bulleted list; do not soften it with graphics.
- **Emphasize:** "not validated; no biological prediction."
- **Must appear:** this section in full and prominent, not minimized; it is central to the project's honesty.

### 11. Future directions
- **Content:** the single highest-value next step is a striatal, astrocyte-specific glutamate-uptake curve across several concentrations plus the resting glutamate level, with a model-time mapping, so the two coupled glutamate parameters can be put on a real scale and disorder directions tested quantitatively. Then: add noise; revisit calcium coupling; attempt one calibrated, falsifiable prediction.
- **Visual:** none, or a one-line roadmap arrow.
- **Emphasize:** "measure glutamate uptake first - it's the most influential and most nearly measurable mechanism."
- **Must appear:** that these are proposed future work, not done, and that a mismatch in the calibrated uptake test would (correctly) falsify that mechanism's implementation.

### 12. References
- **Content:** the literature behind the functional forms and the evidence registry, with each entry's verification status honestly represented (verified DOI/abstract vs recalled). Do not present the registry as evidence that any parameter is calibrated.
- **Visual:** none.
- **Emphasize:** nothing; keep it factual.
- **Must appear:** citations support the *forms and the review*, not the *parameter values*; a citation never means a parameter is calibrated. Do not list any source as verified beyond the level actually checked.

---

## Visual and screenshot checklist (all from the real app)
- [ ] 8-panel five-condition comparison (Saved Experiments, after Run all five) - identical overlays.
- [ ] Explore overlay: hypothetical altered V_G vs grey-dashed Reference.
- [ ] (optional) metric comparison table.
- [ ] Schematics you draw: synapse/glia cartoon (background); 12-variable wiring diagram (architecture); methods flow; can/cannot box.
- [ ] Every screenshot taken from your own run at presentation settings; no redrawn or invented curve values.

## Caption rules (apply to every figure)
- Name the axes as normalized (resting = 1) and time as simulation hours.
- State whether the figure is model output or a conceptual schematic.
- For the comparison: "identical curves are expected - inputs are identical because no disorder-specific value is yet defensible."
- For the Explore overlay: "hypothetical, un-named single-parameter change vs Reference; not a disorder; uncalibrated model behavior."

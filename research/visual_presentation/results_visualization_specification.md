# Results visualization specification

The most useful existing simulation graphs for the poster, in priority order. Every graph listed is produced by the running application or reproducible from saved experiments; none invents values or fabricates results. For each: what it displays, axis meanings, what the judge should notice, the supported conclusion, and the conclusion NOT supported.

Verified this stage: the five-profile comparison renders **8 panels** (`comparison.PANELS`): dopamine (D); D1-type activity (N1); D2-type activity (N2); synaptic strengths (W1, W2); astrocytic calcium and glutamate (Ca, G); microglial reactivity and cytokines (Mr, Cy); accumulated stress and repair reserve (S, R); recovery trajectories (G, S, U, W1, W2, Mr, Cy). All axes are normalized (resting = 1); time is simulation hours.

---

## Priority 1 — Five-profile comparison (FIG R1) — centerpiece

- **Source:** Saved Experiments & Comparison page, after "Run all five primary profiles (A-secondary)" → "Compare all five experiments." The 8-panel overlay plus the metric table.
- **Displays:** the time course of each of the 8 panels for all five profiles overlaid, with a numeric comparison table beneath.
- **Axes:** x = simulation time (model hours, not real time); y = normalized value (multiples of each variable's resting level = 1, not concentrations).
- **Judge should notice:** every profile's curve lies exactly on top of the others in all panels, and the table's numbers match.
- **Conclusion supported:** identical inputs produce identical, reproducible outputs; the five-experiment workflow runs and saves five independent records; this is the honest baseline.
- **Conclusion NOT supported:** that the four disorders are biologically equivalent; that any plotted value is a physical concentration or real duration; any biological or clinical claim.
- **Caption:** "Five profiles overlaid on 8 panels; curves coincide because inputs are identical (no disorder-specific value is yet defensible) — not because the disorders are equivalent. Axes normalized (resting = 1); time in simulation hours."

## Priority 2 — Reference vs hypothetical Explore alteration (FIG R2)

- **Source:** Explore the Model page, "Hypothetical altered condition," V_G (astrocyte glutamate clearance) lowered one step, Run simulation; the altered curve overlays the grey-dashed Reference.
- **Displays:** glutamate (G) and related variables for an un-named hypothetical alteration vs the Reference.
- **Axes:** x = simulation hours; y = normalized value (resting = 1).
- **Judge should notice:** lowering clearance raises glutamate, and near a sharp boundary the circuit can flip from recovering to a persistent high-stress state.
- **Conclusion supported:** a single-mechanism change alters the model's behavior reproducibly; the model is a working what-if tool with a tipping point.
- **Conclusion NOT supported:** that this is a disorder, a drug effect, or a real biological effect; it is an uncalibrated, un-named model behavior.
- **Caption:** "Hypothetical, un-named single-parameter change (lower V_G) vs the Reference (grey dashed). Not a disorder; uncalibrated model behavior. Axes normalized; time in simulation hours."

## Priority 3 — Recovery vs persistent mathematical behavior (FIG R3)

- **Source:** the recovery panel from R1/R2, or two Explore runs that settle to the two different stable states (one recovered, one persistent), reproduced from saved experiments.
- **Displays:** trajectories that return to the low-stress rest vs trajectories that settle on the high-stress state.
- **Axes:** x = simulation hours; y = normalized value (resting = 1).
- **Judge should notice:** the system has two distinct stable end-states; which one is reached depends on the parameters/protocol.
- **Conclusion supported:** the equations exhibit two stable no-input states (bistability), verified as a genuine property of the equations (true no-input equilibrium; boundary stable across solvers/tolerances).
- **Conclusion NOT supported:** that a "persistent" state is a symptom, a disease, or an experimentally demonstrated biological state; it is mathematical bistability only.
- **Caption:** "Two stable mathematical end-states: 'recovered' and 'persistent.' A verified property of the equations — not a clinical or experimentally biological outcome."

## Priority 4 — Parameter-sensitivity behavior near the V_G/K_G boundary (FIG R4, optional)

- **Source:** reproducible from Explore runs that step V_G/K_G across the recovery/persistent boundary, or an existing sensitivity figure in the research record. Use only if the exact curve values come from real runs.
- **Displays:** how the outcome (recovered vs persistent) and glutamate level change as V_G (or K_G) is stepped near the boundary.
- **Axes:** x = parameter value (normalized/arbitrary model units) or simulation hours for each run; y = normalized value or outcome state.
- **Judge should notice:** a small change in the glutamate parameters near the boundary flips the outcome; and the two glutamate parameters cannot be separated from a single curve.
- **Conclusion supported:** V_G and K_G are influential and sit near a sharp boundary; they are only jointly identifiable and V_G is confounded with the capacity U (product V_G × U).
- **Conclusion NOT supported:** that sensitivity equals biological importance or calibration; a strongly influential parameter is not therefore biologically set.
- **Caption:** "Model sensitivity near the V_G/K_G boundary. Influential ≠ calibrated; these parameters are only jointly identifiable. Model units; not physical values."

---

## General rules for all result figures

- Use only figures generated from your own runs or reproduced from saved experiments; never redraw or invent curve values.
- Keep axis labels explicit: "normalized value (resting = 1)" and "simulation time (model hours)."
- If a legend is needed where curves overlap, prefer a single note ("all five overlap exactly") over five colored entries (see the five-profile and consistency specs).
- Every figure card carries both the supported and the not-supported conclusion, or at minimum the not-supported qualification.
- Export screenshots/figures at high resolution (see the screenshot guide); do not upscale low-resolution captures.

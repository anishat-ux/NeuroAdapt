# Model architecture diagram specification

A specification for the poster's wiring diagram (FIG A1). Every node and arrow below is taken from the engine's implemented interaction set (`app.core.architecture.component_links()`, verified this stage) and the parameter registry. The diagram must draw only interactions the model actually implements, and must mark which are active in the frozen configuration. No biological pathway that the model does not implement may be drawn.

---

## 1. Purpose and honest framing

The diagram shows the **model's computational structure**, not a biological circuit map. A caption must state: "Boxes are the model's normalized state variables; arrows are implemented couplings in the equations. This is the model's structure, not a biological pathway diagram. Lumped pools (one glutamate variable, one microglial reactivity index, one cytokine index) stand in for far more complex biology."

## 2. Nodes — the twelve state variables, grouped by component

Engine names (`STATE_NAMES`): `D, G, Ca, Nu, Ad, Mr, Cy, U, W1, W2, S, R`. Group them into five labeled regions:

| Region (label on diagram) | Variables | Plain-language node labels |
|---|---|---|
| **Neurons / reward** | D, W1, W2 | Dopamine input (D); D1-pathway synaptic strength (W1); D2-pathway synaptic strength (W2) |
| **Astrocyte** | G, Ca, U | Ambient glutamate (G); astrocytic calcium (Ca) — observational; glutamate-clearing capacity (U) |
| **Microglia / immune** | Nu, Ad, Mr, Cy | Nucleotides (Nu); adenosine (Ad); microglial reactivity (Mr); cytokines (Cy) |
| **Circuit state** | S, R | Accumulated stress (S); repair reserve (R) |

Show each node as a labeled box carrying both the plain label and the engine symbol. Color each region with one hue from the palette (teal family for astrocyte, slate for microglia, neutral for neurons/circuit) — but do not rely on color alone (also label each region).

## 3. Edges — implemented couplings (authoritative list)

Draw an arrow source → destination for each implemented coupling below. **27 are active** in the frozen configuration; **3 are implemented in the structure but switched off** at the Reference and must be drawn differently (dashed + "off" tag), not omitted and not drawn as active.

### Active couplings (solid arrows)
- Adenosine → glutamate (Ad→G)
- Astrocyte capacity → glutamate uptake (U→G)
- Dopamine → astrocyte (D→Ca, D→U)
- Glutamate → astrocyte (G→Ca, G→U)
- Dopamine → nucleotides (D→Nu)
- Glutamate → nucleotides (G→Nu)
- Microglia → purinergic (Mr→Nu, Mr→Ad)
- D1 → nucleotides (W1→Nu)
- D2 → nucleotides (W2→Nu)
- Stress → nucleotides (S→Nu)
- Purinergic → microglia (Nu→Mr, Ad→Mr)
- Cytokine → microglia (Cy→Mr)
- Stress → microglia (S→Mr)
- Microglia → cytokine (Mr→Cy)
- Cytokine → astrocyte capacity (Cy→U)
- Dopamine → D1 (D→W1); Glutamate → D1 (G→W1); Adenosine → D1 (Ad→W1)
- Dopamine → D2 (D→W2); Glutamate → D2 (G→W2); Adenosine → D2 (Ad→W2)
- Dopamine → stress (D→S); Glutamate → stress (G→S); Adenosine → stress (Ad→S)
- Cytokine → stress (Cy→S)
- D1 → stress (W1→S); D2 → stress (W2→S)

### Implemented but OFF in the frozen configuration (dashed arrows, tagged "off at Reference")
- Astrocyte calcium → nucleotides (Ca→Nu) — the contested calcium-to-purinergic coupling; off because **rho_A = 0**. This is why calcium is observational.
- Cytokine → D1 (Cy→W1) — off at Reference.
- Cytokine → D2 (Cy→W2) — off at Reference.

Do **not** draw any arrow not in this list. In particular, do not draw calcium feeding anything while rho_A = 0 except as the single dashed "off" Ca→Nu edge.

## 4. Repair reserve (R)

R participates in the stress/recovery dynamics (it repairs accumulated stress S). Draw the S↔R relationship as the model implements it (stress accumulation vs repair), labeled "recovery dynamics." Keep it schematic; do not invent additional R couplings beyond stress repair.

## 5. Mandatory legend distinguishing four categories

A boxed legend with four clearly different line/box styles:

1. **Implemented & active** — solid arrow. "Coupling present and active in the frozen model."
2. **Implemented but off** — dashed arrow + "off" tag. "In the equations but switched off at the Reference (e.g. rho_A = 0 → calcium is observational)."
3. **Simplified / lumped representation** — a box with a double border or a small "lumped" tag on G, Mr, Cy, Ca. "One variable stands for many cells/molecules; not a one-to-one biological entity."
4. **Hypothetical / uncalibrated interpretation** — a dotted annotation. "Any biological reading of a node or arrow is uncalibrated and exploratory; arrows are mathematical couplings, not measured biological fluxes."

## 6. The glutamate-uptake mechanism callout

Add a small inset on the astrocyte region showing the implemented uptake form in words, not as a new equation: "Astrocytes clear glutamate with a saturating (Michaelis–Menten) term governed by V_G (max rate), K_G (half-saturation), and U (capacity). V_G and K_G are exploratory and only jointly identifiable; uptake depends on the product V_G × U." Mark this inset as "simplified representation of an ambient pool, not synaptic-cleft dynamics."

## 7. What the diagram must NOT imply

- No arrow implies a measured biological flux or a calibrated rate.
- No synaptic-cleft or transporter-cycle detail (the model has one lumped ambient glutamate pool).
- Calcium must never appear to drive the circuit while rho_A = 0.
- No disorder-specific structure: the architecture is identical for all five profiles.
- No directional claim ("increases/decreases a symptom"); arrows are couplings in the equations only.

## 8. Rendering notes

- Draw in a vector tool (e.g. draw.io, Inkscape, or PowerPoint vector shapes) and export at ≥ 300 dpi for the print size (~13 in wide).
- Keep node labels ≥ 24 pt at final print size.
- Minimize crossing arrows; route around regions; use orthogonal connectors.
- Keep the five region labels and the four-category legend visible without zooming.

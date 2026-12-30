# Simulation capabilities and limitations

Research/documentation only. What the current equations can and cannot genuinely demonstrate.

## What the model calculates directly

- The deterministic time course of 12 coupled state variables under a chosen stimulation protocol and parameter configuration.
- Whether, after repeated stimulation, the circuit returns to its resting state (recovered) or settles on a different stable equilibrium (persistent), and how long recovery takes.
- How each outcome depends on the parameters (sensitivity, class boundaries, parameter interactions) - these are exact mathematical properties of the equations.
- Reproducible trajectories (fixed hashes), so experiments are comparable and auditable.

## What it approximates (phenomenological, lumped)

- **Neural activity (N1, N2):** quasi-steady firing fractions of D1- and D2-type populations, not spiking neurons.
- **Dopamine input (D):** a generic first-order-filtered pulse train (amplitude, duration, interval, count). No drug, dose, substance, or reward-prediction-error.
- **Glutamate clearance (G, V_G, K_G):** a single lumped ambient extrasynaptic pool with one Michaelis-Menten uptake term, on an hours timescale. Not synaptic-cleft dynamics.
- **Astrocytic calcium (Ca):** one lumped calcium variable; observational at the frozen default (no downstream effect).
- **Adenosine and nucleotides (Ad, Nu):** lumped extracellular pools (ATP/ADP pooled), first-order formation and clearance.
- **Microglial reactivity (Mr):** one abstract reactivity index in [0,1], not a cell count, phenotype fraction, or marker.
- **Cytokines (Cy):** one lumped pro-inflammatory cytokine index.
- **Synaptic plasticity (W1, W2):** phenomenological three-factor (activity x dopamine gate x gain) strength dynamics; eta2 and lambda2 enter only as a product.
- **Stress and recovery (S, R):** latent indices, not measured physiological quantities.

## What it cannot currently represent

- Spatial structure, individual synapses, spiking, or cell-level heterogeneity.
- Absolute physical concentrations or a physical timescale (the model is normalized; G0 = 1 is defined, not measured; the hour unit has no fixed physical mapping).
- Any specific drug, substance, or dose.
- Diagnosed patients, diagnoses, or individual outcomes.
- Complement/synapse elimination, astrocytic metabolic support, and other mechanisms with no state in the model.
- Disorder-specific biology (no defensible disorder parameter value exists).

## Conclusions that CAN be drawn from simulated results

- How a given mechanism, *as represented in these equations*, changes the modeled outcome (recovery vs persistence, timing, which variables move).
- Where the model has qualitative transitions and which parameters are influential or confounded - useful for reasoning about what measurements would matter.
- A transparent, reproducible demonstration that a neuron-glia circuit with these couplings *can* show a lasting shift after repeated input - an emergent property of the chosen equations and exploratory parameters.

## Conclusions that CANNOT be drawn

- That a real brain (healthy or disordered) behaves this way.
- That a parameter's strong effect on the graph means its biological value is known (sensitivity is not evidence).
- That a "persistent" end state is a disease, damage, or a clinical outcome.
- That the four disorder configurations differ biologically (they are currently identical and uncalibrated).
- Any quantitative, substance-specific, or individual prediction.

## Per-variable one-liners for talks

- Activity: modeled firing fractions, not spikes.
- Dopamine: an abstract elevation input, not a drug.
- Glutamate: a normalized ambient pool, not cleft or concentration.
- Calcium: observational at the default.
- Adenosine/nucleotides: lumped extracellular pools.
- Microglial reactivity: an abstract index, not cells or markers.
- Cytokines: a lumped index, not a measured level.
- Plasticity: phenomenological strengths; D2 rate and gain are inseparable.
- Stress/recovery: latent indices; "persistent" is a math equilibrium, not pathology.

# Judge-facing explanation

Research/documentation only. Accessible but accurate. No clinical validation is claimed.

## What NeuroAdapt is

NeuroAdapt is an interactive mathematical model of a small brain circuit in which neurons talk to two kinds of support cells, astrocytes and microglia. You deliver a repeated, generic dopamine-elevating stimulation and watch how the circuit responds and whether it settles back to rest afterward. It is a teaching and exploration tool built on a fixed set of 12 differential equations - not a model of any real person and not a diagnostic tool.

## The research question

Does altered communication between neurons and their glial support cells change how vulnerable a reward-related circuit is to repeated stimulation, compared with a typical circuit? NeuroAdapt lets you explore this question *within the model*: it shows whether, and under what settings, the simulated circuit recovers or gets stuck in a lasting high-stress state.

## Why astrocytes and microglia are included

Most brain models track only neurons. Astrocytes clear glutamate and shape signaling; microglia sense the environment and can become reactive. Including them lets the model ask whether glial support, not just neurons, affects how a circuit copes with repeated input. That neuron-glia coupling is the scientific point of interest.

## Why a reward-related circuit

The circuit is based on the striatum/nucleus accumbens with D1- and D2-type neurons, a region central to reward and motivation. It is a well-studied circuit where neuron-glia interactions and repeated stimulation are biologically relevant, which makes it a natural setting for the question.

## What the Reference configuration represents

The Reference is the model's fixed mathematical baseline - a self-consistent starting point with no altered settings. It is **not** a clinically verified healthy human brain; it is a reference condition against which changes are compared.

## Why the disorder profiles are currently not numerically different

We built four disorder-inspired configurations (bipolar, depression, schizophrenia, ADHD) as named slots. Then we did the honest work: across a careful review, we checked every model parameter against the actual experimental literature for each disorder. For 68 disorder-parameter combinations, **none** had evidence strong enough to justify a specific number - the best findings give only a direction (e.g. possibly reduced glutamate clearance in depression), and several directly contradict each other. Rather than invent numbers to make the graphs look different, we kept all four configurations equal to the Reference. **Identical graphs here mean "we have not found defensible numbers yet", not "these disorders are biologically the same".**

## What the sliders let researchers investigate

The sliders change one model parameter at a time - for example, how fast astrocytes clear glutamate. They let you explore how the modeled outcome *would* change if a mechanism changed, and they reveal sharp transitions and interactions in the model. They are exploration controls. Most are not calibrated to real biological values, and moving one is not a realistic clinical intervention.

## What the simulation demonstrates

- A transparent, reproducible neuron-glia circuit whose behavior you can probe.
- That such a circuit, with these couplings, *can* show a lasting shift after repeated input - an emergent property of the equations.
- Exactly which mechanisms the model is most sensitive to, and which are confounded - a map of what measurements would matter most.

## Its limitations

- Not validated; every value is an exploratory placeholder.
- No diagnosis, no individual prediction, no specific drug or dose.
- Variables are normalized (baseline = 1), not measured concentrations; the time unit is not mapped to real time.
- A "persistent" state is a mathematical equilibrium, not a disease.
- No defensible disorder-specific parameter values exist yet, so the four disorder profiles are currently identical to the baseline.

## What additional evidence would improve it

The single most valuable measurement would be a striatal, astrocyte-specific glutamate-uptake curve across several concentrations, together with a measured resting glutamate level - that would let us put the glutamate parameters on a real scale. Beyond that: functional (not expression) disorder-specific measurements, and cytokine/microglial *rates* rather than *levels*. Until then, the scientifically honest result is a well-characterized "not yet", with a clear map of what each parameter would need.

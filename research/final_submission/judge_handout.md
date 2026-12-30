# Judge handout

A short document to read after the presentation. It explains the project, not how to reproduce the whole research report.

---

## What NeuroAdapt is

An interactive mathematical model of a small reward-related brain circuit that includes three cell types — neurons, astrocytes, and microglia — as twelve coupled differential equations. It is an exploration and teaching tool, not a diagnostic or validated model.

## What problem it investigates

Most models of reward circuits track only neurons. But astrocytes clear the main excitatory signal (glutamate) and microglia modulate the immune environment, and many brain conditions are thought to involve this neuron–glia teamwork. The project asks: **does altered neuron–glia communication change how well the circuit recovers from repeated stimulation?**

## How the model works

- Twelve quantities change over time: dopamine input, two neuron pathways (D1/D2 synaptic strength), astrocytic glutamate and calcium, microglial signals (nucleotides, adenosine, a reactivity index, cytokines), astrocytic clearing capacity, accumulated stress, and a repair reserve.
- The equations are solved deterministically. All variables are **normalized** (resting level = 1) and time is in **simulation hours**, because the real physical scales are not fixed by measurement.
- A generic stimulation is applied (no drug, no dose), and the circuit either recovers or settles into a persistent high-stress state.

## What the five profiles represent

A **Reference** mathematical baseline plus four **disorder-inspired** configurations (bipolar disorder, major depression, schizophrenia, ADHD). The four names were the project's chosen scope, not a ranking. **All five are currently identical** — the disorder names mark where future evidence would go, not disorders the model reproduces.

## Three strongest defensible findings

1. **A documented negative/identifiability result.** Across 68 disorder-parameter combinations, none had evidence strong enough to justify a disorder-specific value, so none was invented.
2. **A verified model property: bistability.** The equations have two stable no-input states; a trajectory can recover or stay persistent. This was confirmed as a property of the equations, robust across solvers — a mathematical fact, not biology.
3. **A transparent, reproducible tool.** Deterministic engine, write-once checksum-verified saved experiments, and 911 passing automated tests (software validation, not biological validation).

## What the project contributes

A transparent, inspectable neuron–astrocyte–microglia reward-circuit model **and** a disciplined, reproducible evidence-and-identifiability review that concluded current evidence cannot justify disorder-specific values — and refused to fabricate them. The honesty method is the core contribution. (Scoped as project-level distinctiveness; no field-priority search was done.)

## Important limitations

- Not validated; parameter values are exploratory placeholders, not measurements.
- Normalized variables and uncalibrated timescale — no concentrations, no real-time mapping.
- Lumped biology (single glutamate pool, scalar microglial index); several parameters confounded or inseparable; astrocytic calcium is observational.
- No diagnosis, prediction, or disorder reproduction; the Reference is a baseline, not a healthy brain.

## What additional biological evidence is needed

The single highest-value dataset: a **striatal, astrocyte-specific glutamate-uptake curve across several concentrations**, in absolute units, with the resting ambient glutamate measured in the same tissue — plus a decision on how model time maps to real time. That would let the glutamate parameters (V_G, K_G) be placed on a real scale and disorder directions be tested quantitatively.

## How the application demonstrates reproducibility

- The engine is **deterministic**: identical inputs give identical, hash-verifiable outputs.
- Saved experiments are **written once, never overwritten**, and verified by checksum on load, so a stored result cannot silently drift.
- **911 automated tests** check the model's mathematical invariants.
- Running all five profiles saves five independent, timestamped records and shows them side by side — the identical result is itself a reproducibility check of the workflow.

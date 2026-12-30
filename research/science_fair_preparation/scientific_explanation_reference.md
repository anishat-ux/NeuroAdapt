# Scientific explanation reference

Judge-facing, accurate but accessible. Drawn from the model's own equations and the verified parameter guide; no new science. Nothing in the engine, parameters, or UI was changed to produce this document.

## The cells and signals the model represents

**Astrocytes.** Support cells that, among other jobs, mop up the neurotransmitter glutamate from the space around synapses so it does not build up. In NeuroAdapt, astrocytes clear glutamate (parameters V_G, K_G) and have a calcium signal that responds to dopamine and glutamate (phi_Ca, tau_Ca).

**Microglia.** The brain's resident immune cells. They sense signals in their environment and can shift toward a reactive, inflammatory state and then resolve back. In the model, microglial "reactivity" is a single abstract index (Mr) driven up by purinergic and cytokine signals (k_X7, k_Cy) and decaying back toward rest (k_off).

**Glutamate uptake.** Glutamate is the main excitatory signal. If it is not cleared, it accumulates. The model clears ambient glutamate with a saturating ("Michaelis-Menten") term: uptake = V_G x U x G/(K_G + G), where G is the glutamate level, U is the astrocytes' clearing capacity, V_G is the maximal clearance rate, and K_G is the level at which clearance runs at half speed. This is a lumped, phenomenological description of an ambient extracellular pool, not synaptic-cleft dynamics.

**Calcium signaling.** Astrocytes use internal calcium changes as a signal. In the model this is one lumped calcium variable (Ca) that follows a dopamine/glutamate drive. In the frozen configuration this calcium is observational: a switch (rho_A) that would let it feed back is off, so it is shown but does not change the outcome. We are honest that it is currently a readout, not a driver.

**Nucleotides and adenosine.** Cells release ATP-like nucleotides; enzymes convert them to adenosine, which is then cleared. The model tracks a lumped nucleotide pool (Nu) and adenosine (Ad), with conversion (k_E) and clearance (k_Ad).

**Cytokine signaling.** Cytokines are immune messengers. The model uses one lumped pro-inflammatory cytokine index (Cy) produced by reactive microglia and feeding back onto reactivity (k_Cy). It represents the *presence and feedback* of inflammatory signaling, not a measured concentration.

## How recovery or a persistent state arises

The circuit receives a repeated, generic dopamine-elevating stimulation. Stress (S) accumulates when glutamate, activity, or cytokines run high, and a reserve (R) repairs it. The system of equations has two stable resting states. After stimulation, the trajectory settles into one of them: it either returns to the low-stress rest ("recovered") or settles on the other stable state ("persistent" high stress). Which one depends on the parameters and the protocol. A persistent state is a mathematical property of the equations - a second stable equilibrium - not a prediction that a person's symptoms persist.

## What each adjustable parameter represents

(From the application's verified parameter guide; each is a lumped, uncalibrated model quantity.)
- V_G: maximal astrocytic glutamate clearance rate. K_G: glutamate level for half-maximal clearance (normalized, not a concentration).
- phi_Ca: strength of the astrocytic calcium response. tau_Ca: how quickly calcium follows its drive. (Both observational at the default.)
- a_N: activity-driven nucleotide release. k_E: nucleotide-to-adenosine conversion rate. k_Ad: adenosine clearance rate. r7: how much higher the inflammatory P2X7 threshold is than the P2Y12 sensing threshold (a normalized ratio).
- s_M: microglial nucleotide-sensing capacity. k_X7: P2X7-type drive to reactivity. k_Cy: cytokine feedback to reactivity. k_off: how fast reactivity returns to rest.
- eta1/kappa1: rate and gain of D1-pathway synaptic plasticity. eta2/lambda2: rate and gain of D2-pathway plasticity (these two act only through their product in the current configuration).
- M_bias: an abstract circuit-bias knob (0 at Reference), not a biological measurement.

## Why normalized variables

Every state is expressed relative to its own resting level (baseline = 1), because the absolute physical scales (how many micromolar a "1" is) are not pinned down by measurement. Normalization lets the model describe relative changes and dynamics honestly without claiming physical concentrations it cannot justify. A judge should read the graphs as "multiples of baseline", not as micromolar.

## Why model time is not automatically biological time

The equations run in "model hours", but there is no established mapping from one model hour to a real physiological interval. Measured processes (glutamate clearance in milliseconds-seconds, microglial resolution over days) span very different timescales, and the model lumps them into one effective timescale. So the time axis is simulation time, useful for comparing runs, not a calibrated biological clock.

## One honest summary line

NeuroAdapt is a transparent set of equations that lets you see how a neuron-astrocyte-microglia circuit *could* respond to repeated stimulation, in relative (normalized) terms, with every parameter clearly labeled as an exploratory, uncalibrated modeling choice.

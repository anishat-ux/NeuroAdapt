# Minimum additional measurements

Research only. The exact measurements that would make calibration of each parameter possible, derived from the compatibility and estimability results. No files outside this folder were touched.

## For glutamate (V_G, K_G) - the priority

To place and separate V_G and K_G you need all three of:
1. **Gref** - the physical resting ambient glutamate that the model fixes to G0 = 1. Candidate values exist (25 nM sensor; 1.5-4 microM microdialysis) but differ ~60-160x; one defensible striatal value is needed.
2. **A model-time-to-physical-time mapping** - to convert a per-second rate into V_G (per model-hour).
3. **An uptake/clearance curve at two or more glutamate concentrations** in striatal astrocytes, on the ambient (not cleft) compartment and the model timescale. One concentration (what Dvorzhak and Thomas provide) fixes only the combination `m = V_G*K_G/(K_G+1)^2 + k_G`, not V_G and K_G separately.

With (1)+(2)+(3): V_G and K_G could be estimated jointly (not independently; the V_G-K_G collinearity remains). With only a relative dataset (Schlag fold, Petr fraction, Dvorzhak ratio): a directional target for a joint move, no absolute values.

## Per parameter (what is still missing)

| Parameter | Minimum measurement to enable calibration |
|---|---|
| V_G | striatal astrocytic uptake curve (>=2 [Glu]) + Gref + time map |
| K_G | an ambient-scale half-saturation (not the transporter Km) from the same curve |
| k_Ad | a fitted first-order extracellular adenosine clearance constant, formation and diffusion separated, in striatum |
| k_E | ectonucleotidase conversion separable from the Nu loss k_T (two-condition design) |
| a_N | an isolated activity-to-nucleotide-release rate |
| r7, k_X7 | separate calibration of K_12 and K_7 (r7 is their ratio); a measurement away from the near-silent Reference |
| s_M | a functional microglial sensing capacity (not a transcript or affinity) |
| k_Cy | a cytokine-feedback gain distinct from a cytokine level (needs q_M, k_C unfrozen) |
| k_off | a single-index reactivity resolution curve with the drive known independently |
| phi_Ca | the rho_A coupling turned on, then a disorder/region Ca2+ amplitude |
| tau_Ca | a fitted single-exponential Ca2+ decay for the lumped process in the relevant region |
| eta1, kappa1 | LTP magnitude/rate in mapped model W units (needs the W scale anchored) |
| eta2, lambda2 | an experiment that breaks the eta2*lambda2 product (e.g. psi2 != 0) - otherwise unidentifiable in principle |
| M_bias | none exists; abstract device |

## Cross-cutting

- The **time mapping** and **Gref** are prerequisites shared by most parameters; fixing them is the single highest-leverage step and is a modeling decision, not a wet experiment.
- For disorder-specific V_G: a **functional, striatal** uptake measurement in the disorder (not expression), plus subgroup/state resolution.

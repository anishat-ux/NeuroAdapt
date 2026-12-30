# Limitations and future research

Consolidated from prior stages; no new science. For disclosure to judges and for planning.

## Limitations to disclose (in order of importance)

1. **Not validated; exploratory parameters.** Every default is a placeholder giving a self-consistent baseline, not a measured value. The model is a transparent hypothesis generator, not a validated predictor.
2. **No defensible disorder-specific values.** Across 68 disorder-parameter combinations, none reached quantitative support, so the four disorder profiles are identical to the Reference. Identical outputs do not mean biological equivalence.
3. **Normalized variables and uncalibrated timescale.** States are multiples of baseline (not concentrations); model time is simulation hours (not mapped to real time).
4. **Lumped, phenomenological biology.** One ambient glutamate pool, one calcium variable, one microglial reactivity index, one cytokine index, population-level neurons - not cells, synapses, or spatial structure.
5. **Identifiability limits.** V_G/K_G are jointly (not independently) identifiable and confounded with U; eta2/lambda2 are structurally inseparable; r7/k_X7 are near-degenerate near the Reference; cytokine *levels* cannot fix the feedback *gain*.
6. **Observational calcium.** Astrocytic calcium has no downstream effect at the frozen default (rho_A off).
7. **No diagnosis, prediction, drug, or dose.** Generic stimulation only; a persistent state is a mathematical equilibrium, not a symptom prediction.
8. **Reference is a baseline, not a healthy brain.** And its outcome depends on the protocol (it can be recovered or persistent under different protocols).

## Future research (highest leverage first)

1. **Pin the glutamate scale.** Acquire a striatal, astrocyte-specific glutamate-uptake curve across several concentrations (spanning the saturation knee), in absolute units, with the resting ambient glutamate measured in the same tissue, at rest. This is the single most valuable next dataset; it would let V_G and K_G be placed on a real scale (jointly) with the confounds controlled.
2. **Decide the model-time mapping.** A documented mapping from model hours to a physiological interval; this unblocks every rate parameter's physical meaning.
3. **Separate V_G from U.** An independent uptake-capacity measurement during the assay.
4. **Functional disorder measurements.** Disorder-specific *functional* (not expression) striatal data, subgroup/state-resolved, to turn any direction into a defensible magnitude - starting with the MDD glutamate-uptake direction, treating the schizophrenia contradiction honestly.
5. **CNS inflammatory rates.** Cytokine-feedback and reactivity-decay *rates* (not levels), to inform k_Cy/k_off.
6. **Consider coupling calcium.** If astrocytic calcium is to matter, the rho_A pathway would need justification and a decay measurement for tau_Ca.

## What is NOT a planned step
- Inventing disorder-specific multipliers to make graphs differ. The project's position is to keep the profiles identical until evidence supports a change, and to record any future change with its evidence basis.

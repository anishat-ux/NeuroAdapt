# Equation-to-experiment mapping

Research only. No engine/Reference/profile/slider/UI/experiment file changed. Equations read from `src/neuroadapt_model/equations.py`, `algebra.py`, `baseline.py`, `state.py`. Datasets reused from `../experimental_dataset_acquisition/experimental_measurements.csv`. Per-dataset compatibility is in `experimental_compatibility_matrix.csv`.

## State-by-state documentation (compartment and timescale are the deciding factors)

| State | Equation | Definition in code | Baseline | Physical interpretation | Compartment | Timescale | Directly affected by |
|---|---|---|---|---|---|---|---|
| D | E1 | `(1 + A*eps - D)/tau_D` | 1 | effective dopamine elevation (input filter) | abstract input | hours (tau_D=0.1 h) | tau_D, A |
| G | E2 | `s_G*r - V_G*U*G/(K_G+G) - k_G*G` | 1 | **ambient extrasynaptic** glutamate | extracellular, extrasynaptic | hours | V_G, K_G, k_G, U (via E8), release r |
| Ca | E3 | `(-Ca + phi_Ca*drive)/tau_Ca` | 0 | lumped astrocytic calcium | intracellular astrocyte (lumped) | tau_Ca | phi_Ca, tau_Ca, w_D |
| Nu | E4 | release - k_T*Nu - J_ect | 1 | pooled ATP/ADP nucleotides | extracellular | hours | a_N, k_E, k_T, a_S |
| Ad | E5 | `a_Ad0 + xi*J_ect - k_Ad*Ad` | 1 | extracellular adenosine | extracellular | hours | k_Ad (clearance), k_E (formation) |
| Mr | E6 | `(1-Mr)*drive*Gamma - k_off*Mr` | low | lumped inflammatory reactivity index | population microglia (abstract) | hours | k_X7, k_Cy, k_off, s_M |
| Cy | E7 | `q_M*Mr - k_C*Cy` | low | lumped pro-inflammatory cytokine | extracellular (CNS) | hours | q_M, k_C (both frozen) |
| U | E8 | recovery + adaptive_up - suppression | 1 | astrocytic uptake capacity | astrocyte | hours (tau_U=36 h) | tau_U, k_UG, k_UC, k_UD |
| W1 | E9 | `eta1*g_C*(P1*(..)-Q1*(..)) - (W1-1)/tau_W1` | 1 | D1-type synaptic strength | synaptic (population) | hours | eta1, kappa1, lambda1 |
| W2 | E10 | `eta2*g_C*(P2*(..)-Q2*(..)) - (W2-1)/tau_W2` | 1 | D2-type synaptic strength | synaptic (population) | hours | eta2, lambda2, psi2(off) |
| S | E11 | stress sources - repair | 0 | accumulated stress index | latent | hours | sigma_*, thresholds |
| R | E12 | refill - use | 1 | repair reserve index | latent | hours | k_Rg, k_Ru |

**The recurring mismatch.** Every model state evolves on **hours**. The glutamate, adenosine and calcium measurements are **milliseconds to seconds**, and most are **synaptic-cleft or single-cell**, whereas the model's G, Ad, Nu are **ambient/extracellular population** pools and Ca is **lumped**. Compartment and timescale, not variable names, decide compatibility, and they disqualify direct transfer in nearly every case.

## Mapping the extracted datasets to equations (summary; full matrix in the CSV)

- **Glutamate (E2).** Dvorzhak 2019 (striatal perisynaptic TauD, ms), Thomas 2009 (striatal applied-bolus clearance, s), Petr 2015 (uptake fractions), Schlag 1998 (Vmax/Km fold, culture), Arriza 1994 (transporter Km), Herman 2007 (ambient level = Gref candidate). Right mechanism and (for Dvorzhak/Thomas) right region, but wrong compartment/timescale or wrong scale. Best use: relative-change targets; Herman anchors Gref.
- **Adenosine/nucleotides (E4, E5).** Cechova/Nguyen (transient durations, not decay), Dunwiddie (formation, not clearance), Diez (diffusion-confounded decay), Donnelly-Roberts/Gachet (receptor affinities, direction only). None matches the model's first-order clearance in the right compartment.
- **Calcium (E3).** Corkrum (right region/drive, no fitted tau), Shigetomi (microdomains), Paukert (different drive/region). None matches the lumped relaxation, and Ca is uncoupled (rho_A=0).
- **Microglia/cytokines (E6, E7).** Davalos (motility), Pan (transcriptome resolution), Febbraio (peripheral IL-6). None matches a scalar reactivity decay or a CNS cytokine rate.
- **Plasticity (E9, E10).** Shen/Pawlak/Yagishita give direction and timing, supporting the rule's form, not a rate; eta2/lambda2 remain degenerate.

## Conclusion

Only the glutamate equation has datasets in both the right mechanism and (partly) the right region, so the quantitative compatibility work focuses there (`glutamate_calibration_derivation.md`). For every other mechanism the available measurements fail the compartment/process/timescale test and can serve only as qualitative or relative-direction context.

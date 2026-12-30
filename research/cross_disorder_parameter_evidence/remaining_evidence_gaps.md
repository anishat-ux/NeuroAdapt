# Remaining evidence gaps

Research only. The measurements that would move the strongest cells toward class A/B, in priority order.

## The gaps that block the most cells

1. **A model-time-to-physiology mapping and a glutamate reference concentration Gref.** These two block every rate parameter's absolute value and all of V_G/K_G. Both are modeling decisions informed by measurement, not experiments in themselves. Highest leverage.
2. **Functional, striatal, astrocyte-specific glutamate uptake in a disorder (not expression).** Would move MDD V_G and schizophrenia V_G from C/D toward B. The current functional measurement (O'Donovan 2024) is null and in DLPFC; expression studies are cortical and conflict in direction.
3. **A cytokine-feedback or reactivity-decay RATE in CNS (not a level).** Would address k_Cy and k_off. All current data are levels (CSF cytokines, TSPO PET), and q_M, k_C are frozen so a level cannot identify the gain.
4. **Subgroup- and state-resolved measurements** (inflammation status, mood state, medication). The s_M subgroup finding and the schizophrenia TSPO medication confound both show that diagnosis averages mislead.

## Per disorder

- **MDD:** functional striatal uptake; a validated expression-to-capacity bridge; resolution of the V_G sign conflict with MRS (different compartments).
- **Schizophrenia:** larger functional uptake studies in more regions; medication-free microglial measurements; reconciliation of the contradictory astrocyte directions.
- **BD:** diagnosis-level (not subgroup) microglial/astrocytic data; a sensing-capacity measurement rather than transcripts; plasticity rates rather than qualitative impairment.
- **ADHD:** any human quantitative striatal glial measurement; the field currently offers none.

## Per parameter (what would make it calibratable at all)

| Parameter | Missing measurement |
|---|---|
| V_G, K_G | striatal astrocytic uptake curve spanning the saturation knee + Gref + time map + known U |
| k_Ad | a fitted extracellular adenosine clearance constant (not a transient duration) |
| tau_Ca | a fitted lumped astrocyte Ca2+ decay in the relevant region (and rho_A coupled) |
| k_Cy, k_off | a CNS cytokine or reactivity RATE with the drive known; q_M, k_C unfrozen |
| s_M | a functional microglial sensing capacity (not a transcript) |
| eta1, kappa1 | LTP magnitude/rate in mapped model W units |
| eta2, lambda2 | an experiment breaking the eta2*lambda2 product (psi2 != 0) - otherwise unidentifiable in principle |
| r7, k_X7, a_N, k_E, phi_Ca, M_bias | see earlier stages; mostly structural or no-counterpart |

## Essential vs helpful

- **Essential** to any disorder calibration: process-matched functional measurements (not expression/levels/markers), plus the Gref and time-mapping decisions.
- **Helpful:** regional match (striatum), subgroup resolution, and an independent estimate of U (to separate it from V_G).

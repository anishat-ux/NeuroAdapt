# Schizophrenia: quantitative evidence and parameter mapping

Research only. Sources verified this stage (see `source_verification_log.md`). **No schizophrenia parameter reaches class A or B. No schizophrenia parameter carries a defensible number.** Two cells are contradictory (D): V_G and s_M; one is medication-dependent/heterogeneous (D): k_Cy. The rest are E.

## Verified sources

| Source | DOI | Verification | Key content |
|---|---|---|---|
| O'Donovan 2025, Schizophr Bull (online 2024) | 10.1093/schbul/sbae092 | verified_abstract+Crossref abstract | DLPFC synaptosomes, SCZ vs matched controls, n=10/group: **no significant change in EAAT2 protein or glutamate uptake**; transcripts altered in enriched astrocytes/pyramidal neurons; changes **not** associated with antipsychotics |
| Katsel 2011, Neuropsychopharmacology | 10.1038/npp.2010.252 | verified_abstract | Laser-capture ACC (18 SCZ/21 ctrl): EAAT2, glutaminase, AQP4, S100β down in deep layers; no change superficial/white matter; GFAP/ALDH1L1/vimentin unchanged; no fold numbers in abstract |
| Toker 2018, Biol Psychiatry | 10.1016/j.biopsych.2018.07.010 | verified_abstract | Re-analysis of 15 datasets (341 SCZ): cortical astrocyte-marker profiles increased; attributed to relative cell abundance |
| Snijders 2021, Glia | 10.1002/glia.23962 | verified_abstract | Microglial density unchanged (ES 0.144, p=0.25); mature homeostatic markers decreased; "loss of mature markers without immune activation" |
| Nussbaumer 2026, Mol Psychiatry (review) | 10.1038/s41380-026-03614-3 | verified_abstract | SCZ TSPO-PET heterogeneous (small decreases or no change); postmortem mixed; most consistent signal is kynurenine-pathway shift |
| Goldsmith 2016, Mol Psychiatry | 10.1038/mp.2016.3 | verified_abstract | Blood: acute SCZ IL-6/TNF-α/sIL-2R/IL-1RA up; IL-6 falls after treatment; chronic IL-6/IL-1β/sIL-2R up |
| Howes 2012, Arch Gen Psychiatry | 10.1001/archgenpsychiatry.2012.169 | verified_abstract | 44 studies; "highly significant elevation" in presynaptic dopamine (d≈0.79 recalled_unverified — numbers stripped from abstract) |
| Brugger 2020, Biol Psychiatry | 10.1016/j.biopsych.2019.07.008 | verified_abstract | Dopamine synthesis/release capacity "possibly core"; D2/3R (g=0.17, p=.14) and DAT (g=−0.20, p=.28) means unchanged; high heterogeneity |
| Sahay 2024, Cells | 10.3390/cells13191657 | verified_abstract | ACC pyramidal neurons (20 SCZ/20 ctrl): ADK/ENT1/ENT2/ENTPD1/ENTPD3/NT5E mRNA no difference (p>0.05) |
| Plavén-Sigray 2021, Biol Psychiatry | 10.1016/j.biopsych.2020.05.028 | verified_metadata (abstract empty) | TSPO reconciliation meta-analysis; effect sizes not readable |
| Holmes 2016 (TSPO +88% medicated) | — | recalled_unverified | Not retrieved; not used for numbers |

## Per-mechanism findings

- **Glutamate (V_G):** the one *functional* measurement (O'Donovan, DLPFC synaptosome uptake) is **null**, n=10/group (underpowered — does not prove equivalence). Expression data conflict: EAAT2 mRNA down in deep ACC layers (Katsel) vs cortical astrocyte profile up (Toker, attributed to cell abundance). Direction genuinely contradictory; V_G confounded with U; no Vmax/Km. **V_G = D; K_G = E.**
- **Astrocyte/calcium:** no SCZ calcium-dynamics data; observational. **E.**
- **Adenosine/purinergic:** Sahay null neuronal mRNA (not clearance kinetics); no P2X7/P2Y12 ratio data. **a_N, k_E, k_Ad, r7 = E.**
- **Microglia (s_M, k_X7):** Snijders — density unchanged, homeostatic markers *down* without activation; Nussbaumer — TSPO heterogeneous. Phenotype shift, not a sensing capacity; disputed direction. **s_M = D; k_X7 = E.**
- **Cytokines (k_Cy):** blood IL-6/TNF/IL-1β up but treatment/state-dependent (Goldsmith); TSPO syntheses disagree on sign. Level ≠ gain; q_M/k_C frozen; k_Cy/k_off confounded. **k_Cy = D; k_off = E.**
- **Dopamine:** the most robust SCZ finding — presynaptic dopamine elevated (Howes), synthesis/release capacity up (Brugger) — but the dopamine coupling is frozen, so it maps to **no adjustable parameter**. **M_bias = E.**
- **Plasticity:** nothing quantitative relevant; eta2/lambda2 degenerate. **eta1, kappa1, eta2, lambda2 = E.**

## Schizophrenia classification (all 17 parameters)

| Parameter | Class | Reason |
|---|---|---|
| V_G | D | null functional uptake vs mRNA-down vs astrocyte-profile-up; contradictory; V_G·U confound |
| K_G | E | no affinity data; Km wrong scale |
| phi_Ca, tau_Ca | E | no calcium data; observational |
| a_N, k_E, k_Ad | E | null/absent kinetics (Sahay mRNA ≠ clearance) |
| r7 | E | uncalibrated; no P2X7/P2Y12 data |
| s_M | D | **(was C)** homeostatic-marker loss without activation vs heterogeneous TSPO; disputed |
| k_X7 | E | no P2X7-drive data |
| k_Cy | D | blood levels treatment/state-dependent; TSPO sign disputed; level ≠ gain |
| k_off | E | confounded with k_Cy; no decay rate |
| eta1, kappa1, eta2, lambda2 | E | no plasticity rate/gain; eta2/lambda2 degenerate |
| M_bias | E | robust dopamine elevation maps to no adjustable parameter; abstract knob |

## Correction to the prior matrix

The prior matrix rated SCZ s_M = C (subgroup activation transcripts). The verified postmortem meta-analysis (Snijders 2021) shows microglial density unchanged and homeostatic markers *decreased without activation*, and TSPO is heterogeneous (Nussbaumer); the direction is disputed, so s_M is downgraded C→D.

## Bottom line

No defensible numerical change for schizophrenia on any parameter. The glutamate-uptake direction is contradictory (null function, down mRNA, up profile); microglia show marker loss without activation; the robust dopamine elevation has no adjustable target. **Keep schizophrenia identical to the Reference on all 17 parameters.**

Limits: abstract-level only (no full texts); O'Donovan's exact F/P, Howes d, and Holmes/Plavén-Sigray TSPO numbers remain unverified; cohort medication status unverified for Katsel/Toker/O'Donovan.

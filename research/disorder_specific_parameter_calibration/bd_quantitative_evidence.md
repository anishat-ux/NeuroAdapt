# Bipolar disorder (BD): quantitative evidence and parameter mapping

Research only. Sources verified this stage via Europe PMC and Crossref (see `source_verification_log.md`). **No BD parameter reaches class A or B. No BD parameter carries a defensible number.** After re-reading the primary source, three cells the prior matrix rated C (s_M, eta1, kappa1) are downgraded to E.

## Verified sources

| Source | DOI | Verification | Key content |
|---|---|---|---|
| Haarman 2014, Brain Behav Immun | 10.1016/j.bbi.2014.03.016 | verified_abstract (PMID 24703991) | [11C]-(R)-PK11195 PET, 14 BD-I vs 11 controls; right-hippocampus BP 1.66 (CI 1.45–1.91) vs 1.33 (1.16–1.53), p=0.033; left n.s. |
| Sneeboer 2019, Transl Psychiatry | 10.1038/s41398-019-0490-x | verified_abstract+fulltext (PMC6534632) | Postmortem BD microglia (MFG/STG/thalamus): no difference in density or marker mRNA; no exaggerated LPS response |
| Goldsmith 2016, Mol Psychiatry | 10.1038/mp.2016.3 | verified_abstract (PMID 26903267) | Blood cytokines: IL-6/TNF-α/sIL-2R/IL-1RA up in acute mania; IL-6 up in euthymia but not depression — mood-state dependent |
| Zhu 2022, Brain Behav Immun | 10.1016/j.bbi.2022.06.012 | verified_abstract (PMID 35764269) | SMRI midbrain: high-inflammation subgroup = 29% of BD; IL1B/IL6/TNF/SERPINA3 mRNA up in that subgroup |
| Méndez-Victoriano 2026, Biol Psychiatry GOS | 10.1016/j.bpsgos.2025.100650 | verified_abstract+partial fulltext (PMC12818133) | Midbrain high-inflammation group: TNF-superfamily receptor mRNA up; ~30% of BD. **No BD microglial-transcript decrease found.** |
| Nussbaumer 2026, Mol Psychiatry (review) | 10.1038/s41380-026-03614-3 | verified_abstract (PMC13442045) | BD TSPO-PET = single study (Haarman); postmortem microglia mostly unchanged at diagnosis level; subgroup-driven |
| Zhang 2026, Asian J Psychiatry (MRS) | 10.1016/j.ajp.2026.105238 | verified_abstract (PMID 43166067) | 61 studies: Glx/Gln elevated (ACC Glx SMD 0.30, OCC Glx 0.75), Glu and GABA unchanged |
| Cavaleri 2026, Eur Psychiatry | 10.1192/j.eurpsy.2026.10174 | verified_abstract | Blood NLR/MLR/PLR higher in BD; authors call them non-specific group-level correlates |
| Machado-Vieira 2013 (plasticity) | — | recalled_unverified | Not retrievable this stage; "impaired plasticity" qualitative only — NOT used as support |

## Per-mechanism findings

- **Glutamate (V_G, K_G):** no BD transporter-kinetics measurement found. MRS shows elevated Glx/Gln in some regions (Zhang 2026) — a metabolite pool size, not a clearance rate, and uninformative given G0≡1 and the V_G·U confound. **E.**
- **Astrocyte/calcium (phi_Ca, tau_Ca):** no verified BD calcium-dynamics data. BD lithium/calcium literature exists but was not retrieved; calcium is observational (rho_A=0) regardless. **E.**
- **Adenosine/purinergic (a_N, k_E, k_Ad, r7):** search returned only reviews; nothing quantitative verified. **E.**
- **Microglia/inflammation (s_M, k_X7, k_Cy, k_off):** one small PET study shows focal hippocampal binding up (Haarman); postmortem shows no diagnosis-level activation (Sneeboer); a ~30% high-inflammation midbrain subgroup shows cytokine-transcript up (Zhu, Méndez-Victoriano). Blood cytokines are mood-state dependent (Goldsmith). All are levels/binding/transcripts, none a rate or gain. **s_M = E** (the prior "transcript down" claim was not in the paper); **k_Cy = D** (focal PET up vs postmortem no-activation); **k_X7, k_off = E.**
- **Dopamine/reward:** nothing verified; maps to no adjustable parameter regardless. 
- **Plasticity (eta1, kappa1, eta2, lambda2):** only unverifiable qualitative "impaired plasticity"; no rate/gain in model units; eta2/lambda2 exactly degenerate. **E.**

## Correction to the prior matrix

The prior matrix cited Méndez-Victoriano 2026 for a BD microglial transcript **decrease** (P2RY12/CX3CR1 down) and rated BD s_M = C. On re-reading the abstract and partial full text, **no BD-specific microglial-transcript decrease is present**; the verified direction in the high-inflammation subgroup is cytokine/TNF-receptor transcripts *up*. The prior claim appears to be a misattribution (a "reduced microglia" result in that paper's reference list concerns a schizophrenia subgroup, North 2021). BD s_M is therefore downgraded C→E. BD eta1/kappa1 rested on the unverifiable Machado-Vieira 2013 and are downgraded C→E.

## BD classification (all 17 parameters)

| Parameter | Class | Reason |
|---|---|---|
| V_G, K_G | E | no transporter kinetics; MRS pool ≠ rate; V_G·U confound; resting level uninformative |
| phi_Ca, tau_Ca | E | no calcium-dynamics data; observational |
| a_N, k_E, k_Ad | E | no purinergic kinetics |
| r7 | E | uncalibrated; no P2X7/P2Y12 data |
| s_M | E | **(was C)** prior "transcript down" not found; subgroup transcript ≠ sensing capacity |
| k_X7 | E | no P2X7-drive data |
| k_Cy | D | focal PET up vs postmortem no-activation; level/binding ≠ gain; mood-state dependent |
| k_off | E | confounded with k_Cy; no decay rate |
| eta1, kappa1 | E | **(were C)** qualitative, unverifiable; no rate/gain |
| eta2, lambda2 | E | degenerate; no data |
| M_bias | E | abstract; nothing maps |

## Bottom line

No defensible numerical change can be assigned to BD on any parameter. The only verified signal is that a minority (~29–30%) of BD cases show a high-inflammation midbrain phenotype and that blood cytokine levels track mood state — neither is a model rate or gain. **Keep BD identical to the Reference on all 17 parameters.**

Limits: primary BD studies on glutamate transporters, astrocyte calcium, purinergic signaling, and dopamine kinetics were not retrieved; absence from these searches is not proof of absence.

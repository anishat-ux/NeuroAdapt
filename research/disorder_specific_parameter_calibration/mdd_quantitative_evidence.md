# Major depressive disorder (MDD): quantitative evidence and parameter mapping

Research only. Sources verified this stage (see `source_verification_log.md`). **No MDD parameter reaches class A or B. No MDD parameter carries a defensible number.** One cell is directional (C): V_G. Two are contradictory (D): s_M, k_X7. The rest are E.

*(Updated after the independent audit: MDD s_M reclassified C→D and MDD kappa1 reclassified C→E for internal consistency — see `../disorder_specific_parameter_calibration_audit/correction_recommendations.md`, items C-1 and C-2.)*

## Verified sources

| Source | DOI | Verification | Key content |
|---|---|---|---|
| Choudary 2005, PNAS | 10.1073/pnas.0507901102 | verified_abstract+Crossref; **folds NOT verified** | Cortical SLC1A2/SLC1A3 down-regulated, GLUL decreased (direction; abstract gives no numbers; full text unretrievable) |
| Blacker 2020, Neuropsychobiology | 10.1159/000501885 | verified_abstract | 40-study review: human EAAT2 expression "usually decreased," regional variation; no pooled effect |
| Arnone 2015, Eur Neuropsychopharmacol | 10.1016/j.euroneuro.2015.04.016 | verified_abstract | MRS meta-analysis: prefrontal Glx reduced; glutamate alone unchanged |
| Enache 2019, Brain Behav Immun | 10.1016/j.bbi.2019.06.015 | verified_abstract | TSPO PET up (ACC SMD 0.78, CI 0.41–1.16; temporal 0.52); CSF IL-6 SMD 0.37, TNF 0.58; astrocyte markers mixed (13 down / 2 up / 11 no diff) |
| Schubert 2021, Biol Psychiatry CNNI | 10.1016/j.bpsc.2020.12.017 | verified_abstract | TSPO PET, 51 MDD vs 25 controls; ACC d=0.49, p=0.01 |
| Snijders 2021, Mol Psychiatry | 10.1038/s41380-020-00896-z | verified_abstract | Postmortem microglia homeostatic; activation markers (HLA-DRA, IL6, IL1β) unchanged |
| Böttcher 2020, Transl Psychiatry | 10.1038/s41398-020-00992-2 | verified_abstract | MDD microglia: P2Y12 protein up, HLA-DR/CD68 down, non-inflammatory phenotype (medicated cohort) |
| Osimo 2020, Brain Behav Immun | 10.1016/j.bbi.2020.02.010 | verified_fulltext+Crossref | Blood (5,166 vs 5,083): IL-6 g=0.61, TNF g=0.54, CRP g=0.71; variability unchanged (whole-distribution shift) |
| Dowlati 2010, Biol Psychiatry | 10.1016/j.biopsych.2009.09.033 | verified_abstract+Crossref | TNF-α and IL-6 higher in MDD (effect sizes stripped from abstract) |
| Keren 2018, Am J Psychiatry | 10.1176/appi.ajp.2018.17101124 | verified_abstract | Reduced striatal reward-feedback activation; blunted feedback-related negativity |
| Huys 2013, Biol Mood Anxiety Disord | 10.1186/2045-5380-3-12 | verified_abstract+fulltext | RL model: MDD/anhedonia reduce reward sensitivity more than learning rate |
| Setiawan 2015/2018; Nettis 2021 (TSPO) | — | recalled_unverified | Not retrieved; not used |

Note: the prior stage mislabeled **Sneeboer 2019 as MDD** — it is a bipolar study. MDD postmortem microglia here rest on Snijders 2021 and Böttcher 2020.

## Per-mechanism findings

- **Glutamate (V_G):** cortical mRNA down (Choudary, direction only — folds unverified), review-level EAAT2 decrease (Blacker). But expression ≠ functional uptake, cortex ≠ striatum, V_G confounded with U, and MRS Glx is *lower* (Arnone) whereas a V_G reduction would *raise* extracellular glutamate — an opposite sign. Directional at best, sign not clean. **V_G = C; K_G = E.**
- **Astrocyte/calcium:** no MDD calcium kinetics; observational. **E.**
- **Adenosine/purinergic:** no nucleotide/ectonucleotidase/clearance-rate data. P2Y12 protein up (Böttcher) is a receptor level, not the r7 threshold ratio. **a_N, k_E, k_Ad, r7 = E.**
- **Microglia/inflammation:** TSPO PET replicated up (Enache SMD 0.5–0.8; Schubert d=0.49) — but TSPO is not microglia-specific, does not map to the sensing-capacity parameter s_M, and is contradicted by the postmortem homeostatic phenotype (Snijders, Böttcher). **s_M = D** (in-vivo elevation vs postmortem non-activation is contradictory, not directional — matching SCZ s_M = D); **k_X7 = D** (PET up vs postmortem no-activation); **k_Cy, k_off = E** (levels can't identify a gain; q_M/k_C frozen; k_Cy/k_off practically confounded).
- **Cytokines:** robustly elevated peripherally and in CSF (Osimo, Enache, Dowlati) — recorded as directional inflammation *context*, but a level cannot set k_Cy. **k_Cy = E.**
- **Dopamine/reward/plasticity:** reduced striatal reward response (Keren) and reduced reward sensitivity (Huys) are an imaging contrast and a behavioral RL parameter — not a D1/D2 plasticity rate or gain in model hours. The same evidence rates eta1 = E, so kappa1 is E for consistency. **kappa1 = E; eta1, eta2, lambda2 = E.**

## MDD classification (all 17 parameters)

| Parameter | Class | Reason |
|---|---|---|
| V_G | C | expression-decrease direction; not uptake; cortex not striatum; sign conflicts with MRS Glx; no magnitude |
| K_G | E | unidentifiable from resting level; Km wrong scale |
| phi_Ca, tau_Ca | E | no calcium data; observational |
| a_N, k_E, k_Ad | E | no purinergic kinetics |
| r7 | E | P2Y12 level ≠ threshold ratio; uncalibrated |
| s_M | D | TSPO ≠ sensing capacity; in-vivo TSPO up vs postmortem homeostatic is contradictory, not directional |
| k_X7 | D | PET activation vs postmortem non-activation; neither measures P2X7 drive |
| k_Cy | E | cytokine levels can't identify the gain; frozen q_M/k_C; practically confounded with k_off |
| k_off | E | no decay rate; practically confounded with k_Cy |
| eta1 | E | reward imaging/behavior ≠ plasticity rate |
| kappa1 | E | reward imaging/behavior ≠ a D1 gain; same evidence rates eta1 = E, so kappa1 = E for consistency |
| eta2, lambda2 | E | degenerate; no data |
| M_bias | E | abstract; nothing maps |

Note on s_M and kappa1 (audit correction): an earlier version of this file rated both C. The independent audit found this inconsistent with the package's own mapping rule and with how the same evidence types were treated elsewhere (SCZ s_M = D; MDD eta1 = E). TSPO binding does not map to the sensing-capacity parameter s_M and conflicts with postmortem data (→ D), and reward imaging/behavior does not map to the D1 gain kappa1 (→ E, matching eta1). Both are now classified accordingly; neither was ever a numeric candidate.

## Bottom line

No defensible numerical change for MDD on any parameter. The strongest signals — reduced glutamate-transporter expression and elevated inflammation markers — are directional, process-mismatched, and partly contradictory (PET vs postmortem; MRS sign conflict). **Keep MDD identical to the Reference on all 17 parameters.**

Limits: Choudary's folds, Setiawan/Nettis TSPO, and dedicated MDD adenosine/calcium/plasticity-rate data were not verified or not found.

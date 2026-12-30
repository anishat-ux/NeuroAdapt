# Disorder-specific quantitative evidence

Research only. Numbers are those reported by the sources (row ids refer to `experimental_measurements.csv`); I did not re-derive effect sizes. Most are abstract-level; full-text reads are marked in `source_verification.csv`. A measured *level* (glutamate, cytokine) is a state value, not a parameter value, and does not give a parameter a number.

Cross-cutting limits: every finding is from cortex, thalamus, CSF, midbrain or whole-brain PET, not the nucleus accumbens/striatum the model represents; diagnoses are heterogeneous; and the model's parameters are normalized and hours-scale, so even a good number does not convert (see the main report, section 1).

## A. Bipolar disorder (BD)

Quantitative findings:
- **Microglia not activated** (D-BD2, Sneeboer 2019): no difference in microglial density or marker mRNA across MFG, STG and thalamus; no LPS hyper-response. Direction: no change.
- **Focal TSPO increase** (D-BD3, Haarman 2014): raised [11C]-(R)-PK11195 binding in the right hippocampus, 14 BD-I vs 11 controls. A PET *level*, small and focal.
- **Subgroup transcript decrease** (D-BD1, Mendez-Victoriano 2026): midbrain P2RY12 and CX3CR1 transcripts lower in a *high-inflammation* BD subgroup. A transcript, subgroup-defined, not a sensing capacity.
- **Cortical astrocyte profile increased** (D-SCZ4, Toker 2018, BD arm): pooled transcriptome, 129 BD subjects; opposite direction to reduced-transporter claims.
- **Dopamine state-dependent** (D-BD4, Ashok 2017): mania D2/3 up, depression DAT up. No adjustable counterpart.

Consistency: contradictory and state-dependent. Supports neither a direction nor a magnitude at diagnosis level. The only directional hint is the subgroup s_M decrease, which is weak and not diagnosis-wide.
Keep at Reference: all parameters. Explore later (labelled, not primary): s_M (subgroup hypothesis) with k_E as one combined effect; eta1/kappa1 for the qualitative plasticity-impairment literature, reported only on W1 and recovery time.
Research needed: subgroup- and state-resolved striatal glial measurements; a functional sensing-capacity assay; plasticity rates.

## B. Major depressive disorder (MDD)

Quantitative findings:
- **Transporter mRNA down** (D-MDD1, Choudary 2005, full text): SLC1A2 fold 0.80 (AnCg) / 0.71 (DLPFC); SLC1A3 0.85 / 0.65; glutamine synthetase 0.73 / 0.78; cohort 7 control, 9 MDD, 6 BPD. Caveat printed by the authors: the rma output is compressed (max fold ~2.0), so these fold values understate the true change and are not absolute.
- **EAAT2 expression usually decreased** (D-MDD2, Blacker 2019): 40-study review, direction only.
- **Central inflammation up** (D-MDD3, Enache 2019): CSF IL-6 SMD 0.37 (95% CI 0.17-0.57), TNF-alpha SMD 0.58 (0.26-0.90); TSPO-PET ACC SMD 0.78, temporal 0.52; 69 studies. Levels, not rates.
- **Microglia homeostatic, not activated** (D-MDD4, Snijders 2020): CX3CR1, TMEM119 up; CD163 mRNA and CD14 protein down; activation markers unchanged; 13-19 MDD vs 12-25 controls.
- **Bulk Glx lower on MRS** (D-MDD5, Arnone 2015): reduced prefrontal Glx; 17 reports. Opposite sign to the model.
- **Glial density/size reduced** (D-MDD6, Rajkowska 1999): PFC. No model parameter for glial density.

What this supports: a **direction** for V_G (reduced astrocytic uptake capacity), weak and expression-level, with three problems - the measurements are mRNA/protein not function; they are cortical not striatal; and in the model a lower V_G *raises* resting extracellular glutamate, while MRS shows *lower* bulk Glx, so MRS cannot be used to support a V_G reduction (different compartments). The cytokine findings are levels that cannot identify k_Cy versus the frozen q_M, k_C.
Numerical value: none. Keep MDD at Reference. Explore later (labelled): V_G reduction jointly with K_G, boundary side reported.
Research needed: a functional striatal uptake measurement in MDD; an expression-to-capacity bridge; separation of medication status.

## C. Schizophrenia

Quantitative findings (the clearest conflict in the dataset):
- **EAAT2 mRNA reduced, deep ACC layers** (D-SCZ1, Katsel 2011): reduced in layers IV-VI, unchanged in I-III and white matter; 18 SCZ vs 21 controls.
- **Thalamic EAAT1/2 protein reduced** (D-SCZ2, McCullumsmith 2015): astroglial transporter protein down, with a compensatory neuronal increase. Thalamus, not striatum.
- **Functional uptake unchanged** (D-SCZ3, O'Donovan 2024, full text): no difference in [3H]-glutamate uptake in DLPFC synaptosomes (ANCOVA F(1,16) = 0.014, P = 0.907) and no change in EAAT2 protein; n = 10/group. The authors note that longer post-mortem intervals themselves lower uptake (to ~65% at 15-28 h). This is the only functional measurement and it is null.
- **Cortical astrocyte profile increased** (D-SCZ4, Toker 2018): pooled transcriptome, 341 SCZ subjects; opposite direction.
- **C4A and synapse elimination** (D-SCZ5, Sekar 2016, full text): C4A expressed 2-3x C4B; schizophrenia risk scales with C4A expression; C4 mediates synapse elimination in mice. The model has no complement term and no synapse-count parameter.
- **Presynaptic dopamine elevated** (D-SCZ6, Howes 2012): Cohen d = 0.79 presynaptic; no DAT change. No adjustable counterpart.
- **TSPO contested** (D-SCZ7/D-PSY1): no increase in antipsychotic-free patients (+4%, P = 0.981, n = 8) but +88% in medicated (P = 0.032, n = 8) (Holmes 2016); a Bayesian meta-analysis finds TSPO *lower* in psychosis (standardized VT -0.48/-0.47/-0.63) (Plaven-Sigray 2018).

Consistency: contradictory. Expression down in some regions/layers, function unchanged where measured, cell-profile up in pooled data. The transporter sources also partly cite each other (noted in the earlier evidence audit), so they are not independent confirmations.
What this supports: a **contested** direction for V_G, not a magnitude. Keep schizophrenia at Reference.
Research needed: more functional uptake studies, larger n, striatal tissue, medication separation.

## D. ADHD

Quantitative findings:
- **Striatal DAT, medication-dependent** (D-ADHD1, Fusar-Poli 2012): +14% on average, higher in medicated and lower in drug-naive patients, large heterogeneity; 169 ADHD vs 173 controls.
- **Lower DAT and D2/D3 in the reward pathway** (D-ADHD2, Volkow 2009): lower specific binding in accumbens/midbrain; 53 ADHD vs 44 controls.
- **Astrocyte involvement proposed** (D-ADHD3, Dury 2025): from in-vitro and genetic data; no human quantitative glial measurement.

What this supports: nothing for an adjustable parameter. The dopamine findings map to no adjustable input (amplitude held fixed, dopamine coupling frozen); the glial claims have no number.
Keep ADHD at Reference. Research needed: any human striatal astrocytic or microglial measurement in ADHD; an ADHD-specific search (the existing reviews do not provide one).

## E. Can the four profiles differ, quantitatively?

No. The quantitative evidence is proxies (expression fold changes, SMDs, PET levels, effect sizes) that bear on levels or expression, not on the model's rate/capacity parameters, and the most-supported direction (reduce V_G in MDD) is both contested elsewhere and blocked by the normalized units and the class boundary. It is scientifically acceptable - and here correct - for BD, MDD, schizophrenia and ADHD to keep the Reference values until a functional, striatal, disorder-specific measurement and a unit/timescale bridge exist. Any earlier difference would be an exploratory assumption, and must be labelled as one, in a separate set rather than in the primary profiles.

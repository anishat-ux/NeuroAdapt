# Disorder-inspired profile assessment

Scope: what the existing research documents support for each of the four disorder-inspired profiles. Nothing here sets or proposes a parameter value or multiplier. Evidence ids (G, C, P, M, D) refer to `research/evidence_audit/evidence_table.csv`; E ids refer to `evidence/registry.csv`.

**Reading limits that apply to every section.** The evidence base is two Consensus-generated reviews. Of their 65 DOIs, 64 resolve to the paper printed (one, Zhao 2017, could not be verified). Abstracts were read for 57; no paper was read in full. A resolved DOI shows the citation exists, not that the review described the paper correctly. Effect sizes quoted below were taken from abstracts and review text by the earlier audit.

**Evidence-type key:** HP = human postmortem; HI = human in vivo (MRS, PET, CSF, imaging); An = animal; Cell = cell culture or patient-derived cells; Rev = review without new data; Comp = computational.

**Common to all four profiles.**
- Every finding is from frontolimbic cortex, thalamus, CSF, midbrain or whole-brain PET. None is from the nucleus accumbens or striatum, which is the node the model represents.
- No source gives a model-ready value. No source measures `K_G`, `a_N`, `k_E`, `k_Ad`, `r7`, `k_X7`, `k_off`, `eta1`, `eta2`, `kappa1`, `lambda2`, `phi_Ca` or `tau_Ca` in any of the four disorders (G12, C07, P04, M10, D04).
- Dopamine findings (D02, D03) do not map to an adjustable parameter. The stimulation amplitude is held identical across the primary comparison, and the dopamine coupling constants are frozen.
- The model's only direct dopamine-related adjustable input besides the protocol is `M_bias`, an abstract device that is kept at 0 in all primary profiles.
- Diagnostic groups are heterogeneous. A diagnosis-averaged value would not describe any subgroup.

---

## 1. BD-inspired

| Question | Assessment |
|---|---|
| Parameters with supporting evidence | None at diagnosis level. One very weak candidate: `s_M` decrease in a high-inflammation subgroup (M06). |
| Evidence types | HP mRNA (M06, midbrain, one study); HP microglia (M04: Sneeboer 2019, Harrison 2018); HI PET (M05, one small study, 14 vs 11); HP transcriptome re-analysis (G09, Toker 2018); HI MRS (G05); HP glutamine-synthetase astrocytes (G03); Rev on plasticity (D01); Rev and HI on dopamine (D03); Cell, iPSC astrocytes (D06); astrocytic EAAT2 in bipolar noted as "few data" (G02). |
| Consistent or contradictory | Contradictory and state-dependent. Microglia are mostly not activated postmortem (M04: 8 of 15 marker studies show no effect) while one PET study shows a right-hippocampal increase (M05). Cortical astrocyte expression profile is increased in pooled transcriptomes (G09) while GS-positive astrocyte density is unchanged (G03). MRS Glx is higher in one meta-analysis and mixed in a later one (G05). Dopamine findings differ between mania and bipolar depression (D03). |
| Supports a direction, a number, or neither | **Neither** at diagnosis level. A direction exists only for a subgroup (`s_M` lower, M06; very weak, a transcript not a capacity). No number. |
| Parameters that should stay at Reference | All 16, and `M_bias` = 0. |
| Parameters that might be explored later (exploratory ablation only) | `s_M` together with `k_E` (they cannot be separated, cosine 0.99997); `eta1`/`kappa1` (qualitative plasticity impairment, D01) with any change reported only for W1 deviation and recovery time. |
| Additional research needed | Subgroup-resolved (inflammation, mood state) human microglial and astrocytic data in striatum; a functional measure of microglial nucleotide sensing; plasticity measurements that can be turned into a rate and gain; a justified role for `M_bias` (registry E22 is rated "challenged"). |
| Caution | The patient-derived astrocyte findings (reduced neuronal support, higher IL-6 after IL-1beta, D06) concern functions the model does not contain. |

## 2. MDD-inspired

| Question | Assessment |
|---|---|
| Parameters with supporting evidence | `V_G` (direction only, weak). `k_Cy` is related to a group-level cytokine finding but the mapping is indirect. |
| Evidence types | HP astrocyte markers, 26 studies (G01, Enache 2019); HP plus An, EAAT2 expression, 40 studies (G02, Blacker 2019); HP GS astrocytes (G03); HI MRS bulk glutamate and Glx in anterior cingulate (G04); HI CSF and TSPO-PET (M01, Enache 2019); HP microglia isolated from MDD brain (M02, Snijders 2020); Rev, subgroup inflammation (M03); An and HI rsfMRI, calcium-deficient mice (C05, weak to moderate); An, stress mechanism (G10); HI PET/SPECT dopamine (D02). |
| Consistent or contradictory | Mixed. Astrocyte markers: 13 decreased, 2 increased, 11 no difference (G01). EAAT2 expression "usually" decreased, with regional differences (G02). Bulk MRS glutamate and Glx are lower (G04), while in the model a lower `V_G` raises resting extracellular glutamate (1.12x at `V_G` = 56), so MRS cannot be used as support for a `V_G` reduction (different compartments, not a proven contradiction). CSF and PET indicate inflammation (M01) while postmortem microglia are homeostatic, not activated (M02). Neuroinflammation is confined to a subset (up to 27%, M03). Striatal D2/3 availability and synthesis capacity do not differ from controls (D02). |
| Supports a direction, a number, or neither | `V_G`: a weak **direction** (expression decrease, no functional data). **No number.** `k_Cy`: neither, because a cytokine level cannot identify which rate constant changed and the production and clearance constants are frozen. |
| Parameters that should stay at Reference | All, in the primary profile. |
| Parameters that might be explored later | `V_G` reduction, always jointly with `K_G` and with the run's side of the boundary reported. `k_Cy` with `k_off` as one combined effect. Both as exploratory sets only. |
| Additional research needed | Human functional glutamate-uptake kinetics; striatal data; a justified conversion from transporter expression to uptake capacity (three assumptions listed in the audit, section 9.2); subgroup-resolved inflammation data. |
| Caution | The model's response to `V_G` is a threshold at −7.9%. A literature-sized change would cross it, so the assigned magnitude, not the biology, would decide the outcome. |

## 3. Schizophrenia-inspired

| Question | Assessment |
|---|---|
| Parameters with supporting evidence | `V_G` (contested). Microglial parameters (heterogeneous). |
| Evidence types | HP transcript, deep anterior cingulate layers, n=18 vs 21 (G06, Katsel 2011); HP protein and transcript, thalamic nuclei, with neuronal increase (G07, McCullumsmith 2015); **HP functional uptake assay, DLPFC, n=10 per group: no change** (G08, O'Donovan 2024); HP transcriptome, cortical astrocyte profile increased (G09, Toker 2018, 341 patients); HI PET, TSPO (M07: +4% in antipsychotic-free, n=8; +88% in medicated, n=8); HP subgroup transcripts (M06); Rev dopamine (D03); An purinergic (P02). |
| Consistent or contradictory | Contradictory. Transporter evidence differs by region, layer and measure (lower transcripts or protein in some regions; unchanged function in DLPFC; higher astrocyte profile in pooled data). The sources are not independent: several reviews cite each other (the audit records Hu 2014 citing Katsel 2011 and Document 1's reviews citing McCullumsmith 2015 and O'Donovan 2017). The single functional assay is null and was not cited in the first review. PET findings depend on medication status. |
| Supports a direction, a number, or neither | **Neither.** The stored candidate "reduce `V_G`, moderate" is better described as contested. |
| Parameters that should stay at Reference | All. |
| Parameters that might be explored later | `V_G` and `K_G` jointly (exploratory only). Microglial parameters not supported at diagnosis level. |
| Additional research needed | More functional uptake studies in more regions and with larger samples; separation of medication effects; subgroup-resolved microglial data; striatal data. |
| Caution | The sign of any `V_G` change is itself unresolved here (decrease in some regions, no change in function, higher astrocyte profile in pooled data). |

## 4. ADHD-inspired

| Question | Assessment |
|---|---|
| Parameters with supporting evidence | None. |
| Evidence types | Rev, in vitro and genetic data on astrocyte involvement (D05, Dury 2025); An purinergic review, P2X7 and A2A in ADHD models (P02, Illes 2023; Krügel 2015); no human microglial measurement (M09). |
| Consistent or contradictory | Not evaluable. There is no primary human glial dataset in either review, and the second review did not produce an ADHD section. |
| Supports a direction, a number, or neither | **Neither.** |
| Parameters that should stay at Reference | All. |
| Parameters that might be explored later | None justified by the current evidence. Purinergic parameters (`k_Ad`, `a_N`) are the nearest biological fit through animal work, but the evidence does not bear on their values. |
| Additional research needed | Any human astrocytic or microglial measurement in ADHD, ideally striatal; a purinergic quantity that can be mapped (adenosine clearance); a systematic search aimed at ADHD specifically, since the existing reviews were not. |

---

## 5. Can the four profiles differ?

- With the current evidence, **no parameter justifies a difference between profiles.** Equal profiles are scientifically acceptable and are the honest state.
- Parameters in two profiles might share a direction (`V_G` lower in MDD and, contested, in schizophrenia). A shared direction does not mean a shared value. Inventing different magnitudes to separate their graphs would be unsupported.
- The model gives these profiles little room to differ for evidence reasons alone: the affected parameters are coupled (`V_G`/`K_G`, `k_E`/`s_M`, `k_Cy`/`k_off`) or exactly degenerate (`eta2`/`lambda2`).
- If you later want differences, the path in the evidence audit (section 12.2) is to define them as interval-valued exploratory assumptions in a separate ablation set, with a stated value basis (`exploratory_assumption`), which the profile code already supports.
- Profiles do not inherit different protocols. Dopamine or stimulation differences between disorders would have to be expressed through the shared protocol or `M_bias`, both held identical or at zero in the primary comparison.

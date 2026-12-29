# NeuroAdapt research-to-model evidence audit

**Status: research only, for your review. Nothing in the simulation, the equations, the parameter values, the five primary profiles or the user interface was changed.** Prepared 2026-12-28. All files for this audit are in `research/evidence_audit/` (listed in Appendix B). Every proposal in this report is a recommendation for you to accept or reject; no value is applied anywhere.

**How to read the numbers.** Every number in the evidence tables is a *measured biological value reported by a source* (effect sizes, sample sizes, p-values). No dimensionless simulation value is proposed in this report. The only simulation numbers are in section 5, where I ran the frozen engine read-only to see *which parameters can affect the outcomes at all*; those probe values are not candidate parameter values.

---

## 1. Executive summary

1. **Neither document supports assigning a numerical value to any NeuroAdapt parameter, and neither claims to.** Using your four classes, **no parameter reaches class 1 (potentially parameterizable)**. Two reach class 2 (direction only), both weakly: `V_G` for MDD (reduced transporter *expression*, no functional human data) and `s_M` for a high-inflammation bipolar *subgroup* (one midbrain mRNA study). Every other adjustable parameter is class 3 (insufficient evidence; leave at Reference). Dopamine-related findings are class 4 (no adjustable parameter corresponds). **All four disorder-inspired profiles should remain at Reference values.**
2. **The two documents are not equal in kind.** Document 1 (12 pages) is a broad, disorder-by-disorder review with no quantitative data, no purinergic evidence, and an *empty* consensus meter (Figure 1: "Requires at least 5 papers that directly answer your question"). Document 2 (11 pages) is mostly its own **instruction prompt** (pages 1–4: model description, equations, six tasks) followed by a short report (pages 4–9). It did not produce the per-disorder sections, the cross-disorder table or an ADHD section that its prompt requested. Its report contains the only astrocyte-calcium, purinergic and functional glutamate-uptake evidence in the pair.
3. **The two reviews share one cited paper (Enache 2019), but their sources cite each other.** Document 1's schizophrenia-glutamate reviews (Mei 2018, Notter 2021, Zhang 2021) cite Document 2's McCullumsmith 2015, Hu 2014 and O'Donovan 2017; Hu 2014 cites Katsel 2011. The schizophrenia transporter evidence is therefore **one connected cluster, not two independent confirmations**. The MDD inflammation evidence likewise traces to Enache 2019 (cited by Nussbaumer 2026, Poletti 2024 and Snijders 2020).
4. **Independent source verification.** 65 distinct DOIs across the two bibliographies: 64 resolve in Crossref to the paper the review printed (titles fully match); **1 cannot be verified** (Zhao 2017, Chinese Journal of Psychiatry). Two key calcium sources are **preprints**; two cited papers carry a published **addendum/correction**. I read 57 abstracts; **I did not read any paper in full** (one preprint's full text was searched for specific claims).
5. **The only functional glutamate-uptake measurement in either document is null in schizophrenia.** O'Donovan 2024 (n=10 per group, dorsolateral prefrontal cortex) found no change in EAAT2 protein or in glutamate uptake. This conflicts with the reduced-expression findings (Katsel 2011, McCullumsmith 2015) and with the "reduce V_G" candidate direction currently recorded for the schizophrenia-inspired profile. Document 1 does not cite it.
6. **There is no uniform astrocytic or microglial signature per diagnosis.** Within MDD, 13 of 26 postmortem astrocyte-marker studies found decreases, 2 increases, 11 no difference. MDD microglia are *homeostatic, not activated* postmortem (Snijders 2020) even though TSPO-PET is elevated in vivo (Enache 2019). Bipolar microglia are mostly unchanged. Schizophrenia PET shows no increase in antipsychotic-free patients (+4%, n=8) but +88% in medicated patients (n=8). A 2026 synthesis concludes that microglial changes are "better explained by biological subgroups and symptom dimensions than by categorical diagnoses". Neuroinflammation affects up to 27% of MDD patients.
7. **Model leverage matters as much as evidence.** On the locked primary protocol, `phi_Ca`, `tau_Ca`, `r7`, `k_X7`, `eta2` and `lambda2` have essentially **no effect on stress, glutamate or recovery** (changes below 0.1%), so no evidence about them could change a result. In contrast `V_G` has a **threshold**: lowering it by just **7.9%** (60 → 55.25) flips the run from "recovered" to a persistent high-stress state (`K_G` flips at +48% to +50%). The one parameter with a direction-level evidence base is therefore the parameter whose qualitative outcome would be decided by an arbitrary choice of magnitude, not by the biology.
8. **A sign question is unresolved for `V_G` in MDD.** In the model, *lowering* `V_G` *raises* resting extracellular glutamate (1.12× Reference at `V_G` = 56). MRS meta-analyses report *lower* bulk Glx in the MDD anterior cingulate (SMD −1.15). They measure different compartments, so this is not a proven contradiction, but MRS cannot be used to support a `V_G` reduction.
9. **ADHD has no primary human glial evidence in either document.** Support is one review (in vitro and genetic data) and animal purinergic work.
10. **Proposed, not applied:** lower two candidate-direction ratings in the profile metadata (MDD and schizophrenia `V_G`), optionally record one very weak bipolar-subgroup candidate (section 11), and, as the next step, run a documented threshold-and-identifiability analysis before any literature search is used to set a value (section 12).

---

## 2. What was read

### 2.1 The two documents

| | Document 1 | Document 2 |
|---|---|---|
| File | `_NeuroAdapt_Scientific_Literature_Review_and_Evi.pdf` | `Conduct_a_rigorous_comprehensive_literature_revie.pdf` |
| Pages / references | 12 pages; 48 references listed | 11 pages; 18 references listed |
| Produced by | Consensus (AI search tool), PDF created 2026-12-28 07:14 UTC | Consensus, PDF created 2026-12-28 19:30 UTC |
| Content | Introduction, methods, key papers, cross-disorder comparison table, condition-specific findings (MDD, BD, schizophrenia, ADHD), claim/strength table, conclusion, gaps, references | **Pages 1–4 are the instruction prompt** (model description, parameter inventory, equations, six tasks). Pages 4–9: short report on astrocytic calcium, microglial purinergic sensing, disorder evidence, a six-row parameter mapping, reference configuration, experimental design. Pages 10–11: references |
| Knowledge of the code | States it had none ("No exact parameter-by-parameter code mapping was attempted") | Given the parameter inventory and equations; **I checked its quoted equations E2–E12 and values (`r7`=300, `k_Cy`=0.02, `f_conv`=0.7) against the repository: they match** |
| Per-disorder sections | Yes | **No** (the requested BD/MDD/schizophrenia/ADHD sections and comparison table are absent) |
| Quantitative data in the text | None | A few (a figure legend's statistics; a 120 s refractory period; n per group) |
| Parameter mapping | None, by design | Six rows, all ending "no defensible numerical value" |
| Figures | Fig. 1 consensus meter (empty); Fig. 2 search flow (32.5M retrieved, 6.6K eligible, 100 included); Fig. 3 key papers; Fig. 4 and 6 schematics; Fig. 7 timeline; Fig. 8 authors and journals; Fig. 9 claim table. **No Figure 5 appears in the document.** | Fig. 1 rat behavioural-economics bar charts; Fig. 2 microglial purinergic-receptor schematic |

### 2.2 Reading coverage and what could not be read

- **Text:** all 12 pages of Document 1 and all 11 pages of Document 2 were extracted and read in full, including tables, captions and reference lists.
- **Figures viewed as images:** Document 1 Figure 1; Document 2 Figures 1 and 2.
- **Figures not individually inspected:** Document 1 Figures 4 (astrocyte glutamate-cycle schematic) and 6 (microglial marker specificity). Their captions were read; neither bears on a parameter. Figures 7 and 8 contain only bibliometric information.
- **Not accessible at all:** Document 1 says 100 papers were included in its analysis but lists only **48** references, so claims resting on the other ~52 papers cannot be traced. Document 1's Figure 5 does not exist in the file.
- **Document 2's coverage table (page 8)** extracts in a garbled layout; I used its row/column counts only to confirm the stated gap (no human postmortem or in vivo papers for astrocytic calcium).

---

## 3. Independent source verification

I did not rely on either review's description of its sources. For every DOI printed in either bibliography I queried **Crossref** (does it exist, and is it the paper named?) and **Europe PMC** (abstract, PMID, open-access status, and the paper's own reference list). Verification levels used: *abstract read*, *bibliographic record only*, *unverified*, plus one case of *full text searched for specific claims*.

| Check | Result |
|---|---|
| Reference entries printed | 66 (Document 1: 48; Document 2: 18) |
| Distinct DOIs | **65** (one paper, Enache 2019, is in both) |
| DOI resolves in Crossref | **64 of 65**; every resolved title is fully contained in the review's printed entry |
| Europe PMC record with abstract | 63 of 65; open-access full text for 43 |
| Abstracts read by me for this audit | **57** |
| Bibliographic record only (abstract not reviewed or not retrievable) | 7 |
| Unverified | 1 |
| Papers read in full | **0** (one preprint's full text was searched for specific passages) |
| Citation links among the 65 papers (from each paper's own reference list, Europe PMC) | 109 in total; **17 run between papers listed in only one review each** (for example Document 1's Mei, Notter and Zhang cite Document 2's McCullumsmith and Hu), plus 6 involving Enache 2019, which is in both |

### 3.1 Source-level flags

| Flag | Source(s) | Consequence |
|---|---|---|
| DOI not found in Crossref or Europe PMC | Zhao 2017, Chin J Psychiatry (`10.3760/cma.j.issn.1006-7884.2017.02.007`) | Cited by Document 1 for a bipolar glutamate meta-analysis. **Unverified.** |
| Preprints (not peer-reviewed) | Lazaridis 2024 (bioRxiv); VanRyzin 2025 (bioRxiv) | These carry the astrocyte-calcium evidence in Document 2. |
| Published addendum or correction | De Oliveira Figueiredo 2022 (Glia; "Addendum to…", `10.1002/glia.24275`); Petrasch-Parwez 2020 (Eur Arch Psychiatry Clin Neurosci; "Correction to…", `10.1007/s00406-021-01339-8`) | I have not read the notices; they should be checked before these papers are relied on. |
| Abstract not retrievable | Naffaa 2025 (Exploration of Neuroscience; Crossref record only) | Document 2's A2A claim cannot be checked. |
| Internal inconsistency in a source abstract | Giridharan 2019 | The abstract says 17 astrocyte-marker studies but reports 9 + 8 + 2 = 19. |
| Cosmetic mismatches | Lu 2024→2025, Luykx 2011→2012, Thootkur 2020→2022, Whitton 2014→2015, Krügel 2015→2016 (online vs issue year); "Victoriano" is "Mendez-Victoriano" in Crossref | None affects content. |
| Retractions | none flagged by Crossref | — |

### 3.2 Claim checks: what the reviews say versus what their sources show

| # | Document | Review's statement | What the source shows | Verdict |
|---|---|---|---|---|
| 1 | D2 | Striatal astrocyte calcium shows accommodation with a refractory period "up to 120 s" and incomplete recovery after a 2-min gap (Lazaridis 2024); "directly relevant to NeuroAdapt's repeated-pulse protocol" | Preprint v1 full text confirms: paired optogenetic pulses at 3.75–120 s, response diminished, "full recovery was not achieved even after a 2-min gap"; paired-pulse data from 6 mice. | Fact verified (v1, preprint). **"Directly relevant" is overstated:** the effect lasts minutes; NeuroAdapt pulses are 15 min long and 24 h apart. The cited v2 (Oct 2026) was not read. |
| 2 | D2 | Reducing NAc astrocyte calcium increased reward valuation, with test statistics (VanRyzin 2025) | Abstract confirms direction (male rats, preprint). The statistics come from the review's figure legend; not checked in the full text. | Partly verified |
| 3 | D2 | Dopamine drives NAc astrocyte calcium and ATP/adenosine release (Corkrum 2020); in prefrontal cortex it acts via α1-adrenergic receptors (Pittolo 2022) | Both abstracts confirm. Together they show the mechanism is region-dependent. | Verified |
| 4 | D2 | Evidence strength for `tau_Ca`/`phi_Ca` is "Moderate" | Rests on mouse studies and a preprint; the document's own coverage table lists no human evidence. | **Overstated; I rate it weak** |
| 5 | D2 | P2X7 involved across MDD, BD, schizophrenia, autism (Tang 2022); BD and ADHD "largely through review-level synthesis and animal models" | Tang's abstract lists these disorders (not ADHD); ADHD comes from Illés 2023 (animal work). | Verified; the caution is correct |
| 6 | D2 | Schizophrenia: transporter loss in thalamus; no change in DLPFC (McCullumsmith 2015; O'Donovan 2024) | Both abstracts confirm; O'Donovan has n=10 per group and a functional uptake assay. | Verified |
| 7 | D2 | Cytokines elevated "correlating with symptom severity" (Hassamal 2023) | The abstract states plasma cytokines are higher and that neuroinflammation affects up to 27% of MDD patients; the severity correlation was not confirmed from the abstract. | Not verified |
| 8 | D2 | A2A "counterbalances ATP-induced microglial activation" (Naffaa 2025) | Abstract not retrievable. The document's own Figure 2 lists A2A as modulating activation *and* increasing glutamate release. | Unverifiable; sign unresolved |
| 9 | D1 | MDD has "strong" evidence for reduced astrocyte glutamate-cycle markers | Enache 2019: of 26 studies, 13 decreased, 2 increased, 11 found no difference. Blacker 2019: human EAAT2 expression "usually" decreased, regionally variable. No functional human measurement. | **Supported as "more often reduced"; "strong" is overstated** |
| 10 | D1 | Bipolar Glx "often elevated" (Gigante 2012) | The 2012 meta-analysis (searches to 2010) supports it. A later meta-analysis (Chabert 2022, 33 studies) reports glutamine higher only in the ACC of remitted patients plus NAA changes, with no overall Glx rise in its abstract. | Mixed |
| 11 | D1 | The field "repeatedly warns against treating diagnoses as unitary biological profiles" (Nussbaumer 2026; Thootkur 2020; Brisch 2021) | Strongly supported by Nussbaumer 2026 ("subgroups and symptom dimensions" rather than categories) and Mondelli 2017 (no association with diagnostic categories). Thootkur's abstract concerns heterogeneity of MRS-cognition studies, not unitary profiles. | Supported, mainly by Nussbaumer and Mondelli |
| 12 | D1 | Harrison 2018 is a "foundational" synthesis of human central inflammation and astrocyte dysfunction | Harrison reports that no neuropathological finding in BD is established beyond reasonable doubt, that "gliosis is not a feature of BD", and that there is no neuropathological evidence for an inflammatory process; samples averaged 12 cases. | Selective characterisation |
| 13 | D1 | MDD: TSPO-PET elevated, postmortem mixed (Enache 2019) | Confirmed with effect sizes (section 6, M01). Snijders 2020 adds that postmortem microglia are homeostatic, not activated. | Verified |
| 14 | D1 | "100 papers included" | 48 references listed. | Not traceable for ~52 papers |
| 15 | D1 | Figure 1, "overall evidence consensus for directional parameter changes" | The panel is empty and states that fewer than 5 papers directly answer the question. | The tool itself found no direct answer |

---

## 4. Evidence classes used in the tables

- **Strength of the finding:** *Strong* = pooled or replicated human data with a consistent direction; *Moderate* = a meta-analysis or several human studies with meaningful heterogeneity; *Weak* = a single human study, small n, a preprint, animal-only data or a review-level assertion; *Insufficient* = nothing measured, or conflicting such that no direction can be stated.
- **Strength of the mapping to a model parameter** (shown separately, because a strong biological finding can still map poorly): *direct* = measures the quantity the parameter represents (same compartment, region and kind of measure); *indirect* = measures a correlate (expression, a PET ligand, a bulk metabolite); *none* = no adjustable parameter represents it.
- **Source labels:** D1 = Document 1; D2 = Document 2. "Verification" for each source is in Appendix A.

---

## 5. How much does each parameter matter? (read-only model probe)

Before asking whether evidence can justify a value, I asked whether a change could matter. I ran the frozen engine (through the app's bridge, on in-memory copies; nothing saved or changed) on the **primary protocol (A-secondary)**, moving each adjustable parameter alone to ×0.7 and ×1.5 of its Reference value, clipped to its allowed range. **These are probes, not proposed values.** Script and raw results: `leverage_probe.py`, `model_leverage_probe.csv`, `model_threshold_scan.csv`. The Reference run: stress peak 0.108 (dimensionless), glutamate peak 2.06, overall recovery 217.7 h, end state "recovered".

| Parameter | Probe ×0.7 | Probe ×1.5 |
|---|---|---|
| `V_G` | persistent; S_peak +49,957%; G_peak +55.2%; recovery censored | recovered; S_peak -100.0%; G_peak -67.1%; recovery 139 h |
| `K_G` | recovered; S_peak -69.7%; G_peak -19.2%; recovery 157 h | persistent; S_peak +38,450%; G_peak +16.6%; recovery censored |
| `phi_Ca` | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h |
| `tau_Ca` | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h |
| `a_N` | recovered; S_peak +2.9%; G_peak +1.1%; recovery 220 h | recovered; S_peak -4.5%; G_peak -1.7%; recovery 214 h |
| `k_E` | recovered; S_peak +15.0%; G_peak +4.5%; recovery 229 h | recovered; S_peak -12.8%; G_peak -4.1%; recovery 206 h |
| `k_Ad` | recovered; S_peak -49.8%; G_peak -17.0%; recovery 159 h | recovered; S_peak +76.7%; G_peak +20.4%; recovery 233 h |
| `r7` | recovered; S_peak +0.06%; G_peak <0.05%; recovery 218 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h |
| `s_M` | recovered; S_peak +5.8%; G_peak +1.8%; recovery 222 h | recovered; S_peak -6.6%; G_peak -2.1%; recovery 212 h |
| `k_X7` | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h |
| `k_Cy` | recovered; S_peak -7.8%; G_peak -3.0%; recovery 204 h | recovered; S_peak +15.6%; G_peak +5.6%; recovery 242 h |
| `k_off` | recovered; S_peak +35.8%; G_peak +12.4%; recovery 253 h | recovered; S_peak -30.4%; G_peak -12.1%; recovery 152 h |
| `eta1` | recovered; S_peak <0.05%; G_peak <0.05%; recovery 222 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 212 h |
| `eta2` | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h |
| `kappa1` | recovered; S_peak -0.05%; G_peak <0.05%; recovery 235 h | recovered; S_peak +0.08%; G_peak <0.05%; recovery 192 h |
| `lambda2` | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h | recovered; S_peak <0.05%; G_peak <0.05%; recovery 218 h |

**Findings**

- **Inert on the primary outcomes** (changes below 0.1% in stress and glutamate peaks and in recovery): `phi_Ca`, `tau_Ca` (astrocytic calcium is observational while `rho_A` = 0; the app documents this), `r7`, `k_X7` (the P2X7 pathway is almost silent under the Reference), `eta2`, `lambda2`. No literature on these could change a result under the current configuration.
- **Recovery-time only:** `eta1`, `kappa1` change recovery time through `W1` (the limiting variable) but barely change stress.
- **High leverage:** `V_G`, `K_G`, `k_Ad`, `k_off`; moderate: `k_E`, `k_Cy`, `s_M`; low: `a_N`.
- **`V_G` and `K_G` have threshold behaviour** (`model_threshold_scan.csv`). The run is "recovered" down to `V_G` = 55.3 and "persistent" from 55.2 downward (Reference 60; **a 7.9% reduction**); at about 36 and below no stable resting baseline exists and the run is invalid. `K_G` flips between 0.74 and 0.75 (Reference 0.5; +48% to +50%). Peak stress jumps from about 0.2 to about 42, a factor of ~200, across that boundary. The location of the boundary depends on the protocol (on the file-default protocol, "Experiment B", the Reference itself is already persistent), and I measured only A-secondary.
- **Resting glutamate shifts with `V_G`:** baseline G is 1.12× Reference at `V_G` = 56, 1.19× at 54, 1.35× at 50.

**Consequence for parameterization.** A sensible literature-derived change for `V_G` would be tens of percent, which is far beyond the 7.9% that separates "recovers" from "persistent high stress". Whichever side a profile lands on would be decided by the bridge assumption between expression and uptake, not by the biology, and a "persistent" outcome for an MDD- or schizophrenia-inspired profile would be a model artefact that could easily be mistaken for a finding. This is the main reason the report recommends against applying any `V_G` value now.

---

## 6. Combined evidence table

One row per relevant finding. *Measured values* are biological values reported by the source. The same rows, with identical content, are in `evidence_table.csv`.

### Astrocytic glutamate (V_G, K_G)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| G01 | MDD | Astrocyte-specific markers in postmortem brain: more studies report decreased than increased expression, but about as many report no difference. | 26 studies of astrocyte markers: 13 decreased, 2 increased, 11 no difference (postmortem; not pooled by meta-analysis). | V_G → Mixed, leaning decrease | Human postmortem. Systematic review; marker, region and method differ between studies. | Finding: moderate. Mapping: indirect. | Supports at most a hypothesis of reduced astrocytic capacity; marker expression is not uptake. No magnitude. | Different markers (GFAP, EAATs, GS...), regions and cohorts; no function measured; cortex/limbic, not striatum. | Enache 2019 (doi:10.1016/j.bbi.2019.06.015) [D1+D2] |
| G02 | MDD (BD: few data) | EAAT2 expression usually decreased in human depression with regional differences; chronic stress or steroids most often decrease EAAT2 (mostly rodent); EAAT2 inhibition worsened depressive-like behaviour in rodents. | 40 EAAT2 studies reviewed (1992-2018); no effect sizes in the abstract. | V_G → Decrease (expression) | Human postmortem plus rodent. Systematic review; mixed species. | Finding: moderate. Mapping: indirect. | Direction-level support that transporter expression falls in depression; no bridge from expression to V_G. | Expression, not function; species mixed; bipolar data sparse; abstract gives no numbers. | Blacker 2019 (doi:10.1159/000501885) [D1] |
| G03 | MDD vs BD | Density of glutamine-synthetase-immunoreactive astrocytes reduced in some cortical areas in MDD, not in subcortical areas; no change in BD. | Cases: mood-disorder (MDD) N=14, BD N=15, controls N=16; ten brain regions counted. | None (glutamine synthetase and the glutamate-glutamine cycle are not NeuroAdapt variables) → Decrease (MDD); unchanged (BD) | Human postmortem. Cell counting by immunohistochemistry. | Finding: weak. Mapping: none. | No adjustable parameter represents glutamine cycling; cannot inform V_G or K_G. | Small samples; counts of cells, not function; cortex. | Bernstein 2015 (doi:10.3389/fncel.2015.00273) [D1] |
| G04 | MDD | Bulk glutamate and Glx (glutamate+glutamine) lower in anterior cingulate cortex; prefrontal Glx lower while glutamate alone is unchanged. | ACC glutamate SMD -0.86 (95% CI -1.55 to -0.17); ACC Glx SMD -1.15 (-1.86 to -0.44); Glx in all regions during a current episode SMD -0.62 (-1.17 to -0.07); prefrontal Glx reduction in 17 reports (Arnone), glutamate alone not different. | None directly (V_G acts on extracellular glutamate; MRS measures total tissue pools) → Decrease (bulk Glx) | Human in vivo MRS. Two meta-analyses (Luykx; Arnone). | Finding: moderate. Mapping: none. | Cannot support a V_G change. In the model, LOWER V_G RAISES resting extracellular glutamate (baseline G 1.12x Reference at V_G=56), the opposite sign to the bulk decrease, although the two quantities differ. | Region- and state-specific; bulk tissue not extracellular; medication; cannot separate uptake from release or metabolism. | Luykx 2011 (doi:10.1016/j.neubiorev.2011.05.014); Arnone 2015 (doi:10.1016/j.euroneuro.2015.04.016) [D1] |
| G05 | BD | Glx higher across regions combined in an earlier meta-analysis; a later meta-analysis restricted to PFC, ACC and hippocampus found glutamine higher in the ACC of remitted patients and NAA changes, with no overall Glx rise reported in its abstract. | Gigante: Glx elevated in all regions combined; whole-brain Glu trend p=0.09; Glu/Cr n.s. Chabert: 33 studies; Gln higher in ACC (remitted BD). | None directly → Mixed, state-dependent | Human in vivo MRS. Two meta-analyses (searches to 2010 and to about 2021). | Finding: weak to moderate. Mapping: none. | Illness-state dependent; no support for a single BD glutamate-clearance direction. | Mood-state, medication and region heterogeneity; bulk metabolite. | Gigante 2012 (doi:10.1111/j.1399-5618.2012.01033.x); Chabert 2022 (doi:10.3390/ijms23168974) [D1] |
| G06 | Schizophrenia | mRNA for EAAT2, aquaporin-4, S100B, glutaminase, thrombospondin and type-II deiodinase reduced in the deep layers of the anterior cingulate; ALDH1L1, GFAP and vimentin not changed; superficial layers and white matter unchanged. | 18 schizophrenia cases vs 21 controls; laser-capture microdissection with qPCR of nine astrocyte markers. | V_G → Decrease (transcript, deep ACC only) | Human postmortem. Single cohort, layer-specific. | Finding: weak. Mapping: indirect. | Transcript change in one layer of one region; no uptake measurement. | mRNA not protein or function; cingulate not striatum; one cohort; antipsychotic exposure. | Katsel 2011 (doi:10.1038/npp.2010.252) [D1 (cited by Hu 2014 in D2)] |
| G07 | Schizophrenia | EAAT1 and EAAT2 protein decreased in mediodorsal and ventral-tier thalamic nuclei; transcripts lower in astrocyte-enriched cell populations and higher in relay-neuron-enriched populations (interpreted as compensation); chronic antipsychotic exposure in rodents did not reproduce the pattern. | Protein and cell-level mRNA differences reported; sample sizes not in the abstract; 9-month antipsychotic treatment in rodents. | V_G → Decrease in astrocytes, increase in neurons (net unclear) | Human postmortem plus rodent. Region-level protein and cell-level (laser-capture) expression in an elderly cohort. | Finding: weak to moderate. Mapping: indirect. | Net transporter capacity cannot be read from this pattern because neurons compensate. | Thalamus; elderly cohort; expression not function. | McCullumsmith 2015 (doi:10.1038/mp.2015.148) [D2 (cited by D1's Mei, Notter and Zhang reviews)] |
| G08 | Schizophrenia | No significant change in EAAT2 protein or in glutamate uptake in dorsolateral prefrontal cortex; transcript changes in enriched astrocyte and pyramidal-neuron populations. | n=10 per group; synaptosome glutamate-uptake assay and EAAT2 protein; no significant differences. | V_G → Unchanged (function) | Human postmortem, functional assay. Synaptosome uptake assay; enriched cell populations; transcriptomic pathway analysis. | Finding: weak (small n). Mapping: closest to direct in either document. | The only functional uptake measurement in either document is null. It conflicts with G06 and G07 and with any proposal to reduce V_G for schizophrenia. | n=10; synaptosomes include neuronal uptake; DLPFC not striatum; antipsychotic exposure. | O’Donovan 2024 (doi:10.1093/schbul/sbae092) [D2 (not cited by any D1 source)] |
| G09 | Schizophrenia and BD | Re-analysis of public expression data: cortical astrocyte expression profiles INCREASED in both disorders, with no change in subcortical regions; fast-spiking parvalbumin-interneuron profiles decreased. | 15 datasets: 332 controls, 129 BD, 341 schizophrenia subjects. | None (cell-abundance proxy) → Increase (cortical astrocyte profile) | Human postmortem transcriptome. Cell-type marker deconvolution of bulk expression. | Finding: moderate. Mapping: none. | Opposite direction to the reduced-marker findings (G01, G06); shows that marker direction depends on method and region. | Relative abundance inferred, not measured; cortex only; medication. | Toker 2018 (doi:10.1016/j.biopsych.2018.07.010) [D1] |
| G10 | MDD-like (mouse) | Astrocytic O-GlcNAc transferase in medial prefrontal cortex bidirectionally regulates stress vulnerability and modulates glutamatergic transmission through O-GlcNAcylation of GLT-1; Ogt mRNA higher in depression patients. | Qualitative in the abstract; mouse chronic social-defeat model. | V_G (mechanism only) → Not applicable (mechanism) | Mouse in vivo; human mRNA. Cell-type-specific deletion and manipulation. | Finding: weak. Mapping: indirect. | Shows that astrocytic transporter function is regulated under stress; gives no magnitude. | Mouse; one pathway; human evidence is an mRNA level. | Fan 2023 (doi:10.1172/jci160016) [D1] |
| G11 | Cross-disorder reviews | EAAT-mediated clearance limits glutamate spillover and shapes plasticity; EAAT expression and localization are altered in several neuropsychiatric conditions; postmortem findings differ between regions and assays and need more direct protein studies. | No quantitative data in the abstracts. | V_G (mechanism only) → Mixed | Review articles. Narrative or systematic reviews (O'Donovan 2017; Parkin 2018; Hu 2014; Mei 2018; De Oliveira Figueiredo 2022; Rawani 2024; Zhang 2021; Notter 2021). | Mechanism: strong. Disorder-specific direction: weak. | Establishes that the mechanism exists and matters; does not supply a disorder-specific direction or value. | Largely overlap with each other (they cite the same primary studies); no new data. | O’Donovan 2017 (doi:10.1038/s41537-017-0037-1); Parkin 2018 (doi:10.5498/wjp.v8.i2.51); Hu 2014 (doi:10.1111/nyas.12547); Mei 2018 (doi:10.3389/fpsyt.2018.00544) [D1 and D2 (overlapping)] |
| G12 | All four | No study in either document measures a glutamate-transporter half-saturation (Km) or an equivalent kinetic constant in any disorder. | None. | K_G → Unknown | None. None. | Insufficient. | K_G has no disorder-related evidence. | Evidence gap. |  [Neither] |

### Astrocytic calcium (phi_Ca, tau_Ca)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| C01 | None (healthy mouse) | In the nucleus accumbens, dopamine raises astrocyte Ca2+, stimulates ATP/adenosine release and depresses excitatory transmission through presynaptic A1 receptors. | Qualitative in the abstract. | phi_Ca (dopamine to calcium); rho_A (frozen OFF) → Dopamine increases astrocytic calcium | Mouse in vivo and slice. Transgenic, optogenetic and pharmacogenetic experiments. | Mechanism: moderate. Disorder-specific: none. | The mechanism exists in striatal reward circuitry; says nothing about any diagnosis. | Healthy mice; no disorder comparison. | Corkrum 2020 (doi:10.1016/j.neuron.2019.12.026) [D2] |
| C02 | None (healthy mouse) | In prefrontal cortex, dopamine-evoked astrocyte calcium is mediated by alpha-1 adrenergic receptors, not by the Gs/Gi-cAMP dopamine-receptor pathway. | Qualitative. | phi_Ca, w_D (frozen) → Region-dependent mechanism | Mouse in vivo and ex vivo. Imaging with pharmacology. | Mechanism: moderate. Disorder-specific: none. | The assumption that dopamine drives astrocytic calcium is region-dependent. | Prefrontal, not striatal. | Pittolo 2022 (doi:10.1016/j.celrep.2022.111426) [D2] |
| C03 | None (healthy mouse) | Dorsal-striatal astrocyte calcium responses to dopamine-neuron stimulation are frequency-dependent and accommodate; a second pulse gives a reduced response (refractory period) that persists up to 120 s, with incomplete recovery after a 2-min gap. | Paired optogenetic pulses (5 ms) at intervals of 3.75 to 120 s; paired-pulse ratios from 6 mice; peak suppression at 7.5-15 s. Checked in the preprint v1 full text. | tau_Ca / phi_Ca (loosely) → Not applicable (healthy) | Mouse in vivo (preprint). Fibre photometry of calcium and dopamine in behaving mice. | Finding: weak (preprint). Mapping: indirect. | Time scale is seconds to minutes. NeuroAdapt pulses last 15 min and are 24 h apart, so the reported refractory period would not span the interval between model pulses. | Preprint, not peer-reviewed; v1 read, the cited v2 (October 2026) not read; n=6 mice. | Lazaridis 2024 (doi:10.1101/2024.12.01.626240) [D2] |
| C04 | None (rat, reward behaviour) | Reducing astrocyte calcium in the nucleus accumbens core (hPMCA) increased sucrose and cocaine self-administration and measures of motivation. | Sucrose: alpha t(16)=3.033, p=0.0079; Pmax U=17, p=0.04; essential value U=11.5, p=0.0082; Q0 unchanged. Male rats only. (Statistics from the figure legend in the review.) | phi_Ca → Decrease in calcium gives higher reward valuation (behavioural outcome) | Rat in vivo (preprint). Viral expression of a calcium pump with behavioural economics. | Finding: weak (preprint). Mapping: indirect. | Behavioural motivation is not a model outcome; direction opposes C05. | Preprint; male rats; behavioural readout only. | VanRyzin 2025 (doi:10.1101/2025.10.20.683571) [D2] |
| C05 | MDD | Mice lacking astrocytic IP3-type-2 receptors (calcium-deficient) show abnormal resting-state connectivity and depression-like behaviour; MDD patients show consistent connectivity decreases in prefrontal pathways. | Qualitative in the abstract (rsfMRI in mice and patients). | phi_Ca → Decrease in calcium gives depression-like phenotype (mouse) | Mouse genetic model plus human rsfMRI. Knockout mice, optogenetics, rsfMRI. | Finding: weak to moderate. Mapping: indirect. | Opposite behavioural sign to C04 for the same direction of calcium change; shows context dependence. | Global knockout; connectivity is not a model outcome. | Liu 2022 (doi:10.1126/sciadv.abo2098) [D1] |
| C06 | None (computational) | In multi-compartment astrocyte models, dopamine lowers the glutamatergic stimulation frequency needed to evoke calcium signals; propagation depends on morphology. | Model simulations, not measurements. | phi_Ca (loosely) → Not applicable | Computational. Conductance-based astrocyte models. | Insufficient (model-on-model). | Not evidence about any disorder. | No data. | Bezerra 2024 (doi:10.1371/journal.pcbi.1012688) [D2] |
| C07 | All four | No human postmortem or in vivo measurement of astrocytic calcium in BD, MDD, schizophrenia or ADHD appears in either document (the second document's own coverage table lists zero human papers). | None. | phi_Ca, tau_Ca → Unknown | None. None. | Insufficient. | No disorder-specific direction for either parameter. | Evidence gap. |  [Neither] |

### Purinergic signaling (a_N, k_E, k_Ad, r7)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| P01 | Cross-disorder (mostly animal) | P2X7 receptors act with TLR4 to generate IL-1beta, IL-6 and TNF-alpha and are implicated in depression, bipolar disorder, schizophrenia and autism; antagonists or gene deletion counteract these conditions in animals; P2X7 requires high ATP concentrations. | No effect sizes; a schematic figure states activation at high ATP (>100 micromolar). | k_X7, r7 (r7 is a normalized ratio, not a concentration) → Unknown (overactivity hypothesised) | Review; animal models. Narrative review titled 'A possible causal involvement'. | Finding: weak. Mapping: indirect. | The mechanism exists; no human tissue measurement and no way to convert a concentration into the model's normalized threshold ratio. | Review-level; causal wording not supported by human data. | Tang 2022 (doi:10.2174/1570159x20666220302152400) [D2] |
| P02 | MDD, schizophrenia, ADHD (animal) | Animal experiments suggest P2X7 and A2A receptor involvement in depression, OCD and ADHD; A2A receptors at neurons and astrocytes are the most promising purinergic target in depression and schizophrenia; P2X7 (depression) and P2Y1 (schizophrenia) are linked to disturbances. | None. | k_X7, r7; gamma_A2A and K_A2A are frozen → Unknown | Review; animal. Two narrative reviews. | Finding: weak. Mapping: indirect. | Purinergic involvement is plausible; ADHD is supported only through animal work. | No human tissue or imaging data cited in the abstracts. | Illes 2023 (doi:10.1016/j.nbd.2023.106229); Krügel 2015 (doi:10.1016/j.neuropharm.2015.10.032) [D2] |
| P03 | None (mechanism) | Adenosine acting through A2A counterbalances ATP-induced microglial activation (document 2 text); its own figure lists A2A as modulating microglial activation and also increasing glutamate release (excitotoxicity). | Not retrieved. | gamma_A2A (frozen at 0) → Sign unresolved | Review. Abstract not retrieved (journal not indexed in Europe PMC). | Insufficient to evaluate. | Sign and size uncalibrated; the parameter is frozen. | Bibliographic record only. | Naffaa 2025 (doi:10.37349/en.2025.100676) [D2] |
| P04 | All four | No study in either document measures activity-dependent nucleotide release, ectonucleotidase activity, adenosine clearance (transporters, adenosine kinase) or a P2X7/P2Y12 threshold in any disorder. | None. | a_N, k_E, k_Ad, r7 → Unknown | None. None. | Insufficient. | No evidence base for any purinergic parameter. | Evidence gap. |  [Neither] |

### Microglial signaling (s_M, k_X7, k_Cy, k_off)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| M01 | MDD | Cerebrospinal-fluid IL-6 and TNF-alpha higher; translocator-protein (TSPO) PET signal higher in anterior cingulate and temporal cortex; postmortem microglial markers mostly unchanged. | CSF IL-6 SMD 0.37 (95% CI 0.17-0.57); CSF TNF-alpha SMD 0.58 (0.26-0.90); TSPO PET ACC SMD 0.78 (0.41-1.16), temporal cortex SMD 0.52 (0.19-0.85); 69 studies; postmortem microglial markers: 2 increased, 4 no change. | Level of the cytokine state Cy; k_Cy, k_off, q_M, k_C cannot be separated → Increase (CSF, PET) | Human in vivo (CSF, PET) and postmortem. Systematic review with meta-analysis of CSF and PET. | Finding: strong for CSF/PET. Mapping: indirect. | Supports elevated inflammatory markers in a group of MDD patients; a higher cytokine LEVEL does not identify which rate constant changed. | CSF and TSPO are not microglia-specific; blood markers did not correlate; q_M and k_C are frozen in the app. | Enache 2019 (doi:10.1016/j.bbi.2019.06.015) [D1+D2] |
| M02 | MDD | Microglia isolated from postmortem MDD brain are not immune-activated: homeostatic markers up, activation markers unchanged, normal response to LPS and dexamethasone. | MDD n=13-19, controls n=12-25; four brain regions. CX3CR1 and TMEM119 mRNA up; CD163 mRNA and CD14 protein down; HLA-DRA, IL6, IL1B unchanged. | k_X7, k_Cy, k_off → Unchanged (activation); homeostatic shift | Human postmortem. Flow cytometry and qPCR of isolated microglia. | Finding: moderate. Mapping: indirect. | Argues against raising microglial reactivity parameters for an MDD-inspired profile; conflicts with a uniform PET-based 'more inflamed' reading. | Postmortem; cortex and thalamus; cause of death and medication. | Snijders 2020 (doi:10.1038/s41380-020-00896-z) [D1] |
| M03 | MDD (subset) | Neuroinflammation affects only a subset of MDD patients; chronic stress perturbs microglial function and synaptic plasticity. | Neuroinflammation in up to 27% of MDD patients (Hassamal). | k_Cy, k_off (generic) → Subgroup-specific increase | Review. Narrative reviews (Hassamal 2023; Wohleb 2016). | Finding: moderate. Mapping: none. | A diagnosis-level profile would misrepresent a subgroup finding. | Association not causation; review level. | Hassamal 2023 (doi:10.3389/fpsyt.2023.1130989); Wohleb 2016 (doi:10.1038/nrn.2016.69) [D2 (Hassamal); D1 (Wohleb)] |
| M04 | BD | Microglia in bipolar postmortem brain are not immune-activated; no gliosis or inflammatory neuropathology; about half of microglial-marker studies find no effect; density unchanged overall with lateralization and suicide-related subgroup effects. | Harrison: 81 eligible papers, averaging 12 BD cases and 15 controls. Giridharan: 8 of 15 microglia-marker studies found no effect. Petrasch-Parwez: 17 schizophrenia, 13 BD, 17 controls, density n.s. overall. | k_X7, k_Cy, k_off, s_M → Unchanged or mixed | Human postmortem. Systematic reviews and cohort studies (Sneeboer, Harrison, Giridharan, Petrasch-Parwez). | Finding: moderate for 'no consistent activation'. Mapping: indirect. | No support for increasing microglial reactivity in a BD-inspired profile. | Small samples, few brain collections, medication, suicide and psychosis subgroups. | Sneeboer 2019 (doi:10.1038/s41398-019-0490-x); Harrison 2018 (doi:10.1038/s41380-018-0213-3); Giridharan 2019 (doi:10.1038/s41380-019-0448-7); Petrasch-Parwez 2020 (doi:10.1007/s00406-020-01107-0) [D1] |
| M05 | BD | Increased TSPO PET binding in the right hippocampus of patients with bipolar I disorder. | Binding potential 1.66 (95% CI 1.45-1.91) vs 1.33 (1.16-1.53), p=0.033; 14 patients vs 11 controls; left hippocampus n.s. | k_Cy, k_off (generic) → Increase (focal) | Human in vivo PET. [11C]-(R)-PK11195 PET with compartment modelling. | Finding: weak. Mapping: indirect. | Single small study; TSPO is not specific to microglia. | n=25; one region; one side. | Haarman 2014 (doi:10.1016/j.bbi.2014.03.016) [D1] |
| M06 | BD and schizophrenia (high-inflammation subgroups) | In the midbrain, high-inflammation bipolar cases show decreased P2RY12 and CX3CR1 transcripts; high-inflammation schizophrenia shows increased microglial/macrophage activation transcripts. | 61 controls, 63 schizophrenia, 33 BD. BD high-inflammation: P2RY12 and CX3CR1 decreased (p<=0.01). Schizophrenia high-inflammation: IBA1 and CD11B increased (p<=0.001); CD68 reactive-like cell counts increased (p<=0.05). | s_M (P2Y12-type sensing capacity) → Decrease (BD subgroup); increase in activation markers (schizophrenia subgroup) | Human postmortem mRNA. RT-PCR of 11 markers with single-nucleus RNA-seq to assign cell types. | Finding: weak to moderate. Mapping: indirect. | The closest disorder-specific match to s_M, but it applies to a subgroup, to mRNA, in the midbrain, from one study. | Subgroup definition by inflammation score; mRNA not function; midbrain not striatum. | Mendez-Victoriano 2026 (doi:10.1016/j.bbi.2026.106276) [D1] |
| M07 | Schizophrenia | No increase in TSPO binding in antipsychotic-free patients; higher binding in medicated patients; later syntheses describe heterogeneous PET results. | Antipsychotic-free n=8 vs controls n=16: mean difference +4% (P=0.981); medicated n=8: +88% (P=0.032); TSPO correlates with negative symptoms (r 0.65-0.74). | k_Cy, k_off (generic) → Unchanged (unmedicated); increase (medicated) | Human in vivo PET. [11C]-(R)-PK11195 PET; later systematic review (Nussbaumer 2026). | Finding: weak. Mapping: indirect. | A medication confound is visible in the data; no uniform schizophrenia microglial signature. | Eight patients per group; TSPO non-specific. | Holmes 2016 (doi:10.1038/mp.2016.180); Nussbaumer 2026 (doi:10.1038/s41380-026-03614-3) [D1] |
| M08 | Transdiagnostic | Microglial activation appears in all kinds of psychiatric disorder but does not track diagnostic categories; changes are better explained by biological subgroups and symptom dimensions. | No effect sizes in the abstracts. | k_X7, k_Cy, k_off, s_M → Heterogeneous | Reviews. Mondelli 2017 review; Nussbaumer 2026 systematic review (limited cellular specificity of TSPO-PET, small samples). | Finding: moderate. Mapping: none. | Directly argues against giving each diagnosis a uniform microglial parameter set. | Review level. | Mondelli 2017 (doi:10.1016/s2215-0366(17)30101-3); Nussbaumer 2026 (doi:10.1038/s41380-026-03614-3) [D1] |
| M09 | ADHD | No human microglial measurement in either document; P2X7/A2A involvement is stated from animal experiments in a review. | None. | all microglial parameters → Unknown | Animal (review). None. | Insufficient. | No basis for an ADHD-specific microglial change. | Evidence gap. | Illes 2023 (doi:10.1016/j.nbd.2023.106229) [D2] |
| M10 | All four | No document measures microglial reactivity decay, P2X7-driven reactivity gain or cytokine feedback gain in humans. | None. | k_off, k_X7, k_Cy → Unknown | None. None. | Insufficient. | These rate constants have no empirical anchor. | Evidence gap. |  [Neither] |

### Synaptic plasticity (eta1, eta2, kappa1, lambda2)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| D01 | BD, schizophrenia, cross-disorder | Impaired plasticity and cellular resilience in BD at molecular and cellular levels; glutamate spillover and immune signalling alter plasticity; stress-primed microglia affect synaptic plasticity. | No quantitative data on learning or plasticity rates. | eta1, eta2, kappa1, lambda2 → Decrease (BD, qualitative); unknown otherwise | Reviews (mixed molecular, animal, human). Machado-Vieira 2013; Wohleb 2016; O'Donovan 2017; De Picker 2017. | Finding: weak. Mapping: none to indirect. | No rate evidence; the markers concern neurotrophic and mitochondrial resilience, not three-factor plasticity gains. | Review level; longitudinal data scarce. | Machado-Vieira 2013 (doi:10.3109/15622975.2013.830775); Wohleb 2016 (doi:10.1038/nrn.2016.69); O’Donovan 2017 (doi:10.1038/s41537-017-0037-1); De Picker 2017 (doi:10.3389/fpsyt.2017.00238) [D1 and D2] |
| D04 | All four | Direct human evidence for slower recovery or impaired repair after repeated reward stimulation is sparse; most evidence concerns baseline state, not recovery kinetics. | None. | Recovery outputs; inv_tau_W1/W2, kappa0, k_Rg, k_Ru (frozen) → Unknown | None. None. | Insufficient. | The model's central outcome (recovery) has no empirical anchor in either document. | Both documents state this gap. |  [D1 and D2 (as a stated gap)] |

### Dopamine and reward (outside the adjustable glial set)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| D02 | MDD | Striatal D2/3 receptor availability and dopamine synthesis capacity not different in MDD; dopamine transporter availability lower with selective tracers; dopamine release higher in a subgroup. | 43 studies, 662 patients vs 801 controls: D2/3 g=0.06 (p=0.620); synthesis plus release capacity g=0.19 (p=0.309); DAT g=-0.56 (p=0.006) with selective tracers and -0.21 (p=0.420) with mixed tracers; dopamine release g=0.49 (p=0.030); D1 lower in 2 studies. | None adjustable (tau_D, beta1, beta2 frozen; A held identical) → Mixed | Human in vivo PET/SPECT. Systematic review and meta-analysis. | Finding: moderate. Mapping: none. | Cannot be expressed through any adjustable parameter without changing the shared stimulation. | Heterogeneous tracers; medication. | Mizuno 2023 (doi:10.1177/02698811231200881) [D1] |
| D03 | BD; schizophrenia spectrum | Mania: increased striatal D2/3 availability and a hyperactive reward network; bipolar depression: increased DAT; striatal reward signalling blunted in MDD, elevated in mania, misallocated in psychosis; dopamine synthesis capacity differs by mood syndrome in first-episode psychosis. | Jauhar: 38 patients vs 38 controls; synthesis capacity lower in psychosis with a depressive episode than with mixed/mania (P=.02), limbic striatum Cohen d=1.57. | None adjustable → State-dependent | Human in vivo PET, fMRI, pharmacology (reviews and one PET study). Ashok 2017; Whitton 2014; Jauhar 2025. | Finding: moderate. Mapping: none. | State-dependent dopamine findings; the primary comparison holds stimulation identical and M_bias at 0 by design. | Mood-state and medication dependence; pharmacological inference. | Ashok 2017 (doi:10.1038/mp.2017.16); Whitton 2014 (doi:10.1097/yco.0000000000000122); Jauhar 2025 (doi:10.1001/jamapsychiatry.2025.1811) [D1] |

### ADHD (all parameters)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| D05 | ADHD | Astrocyte involvement proposed (oxidative stress, aberrant synapse formation, neuroinflammation, excitatory/inhibitory imbalance) from in vitro and genetic data; methylphenidate affects astrocytes; direct human evidence on EAAT, calcium or microglia is not given. | None in the abstract. | None identifiable → Unknown | Review; in vitro; genetic. Narrative update. | Insufficient. | No evidence on which an ADHD-specific parameter change could rest. | Evidence gap. | Dury 2025 (doi:10.1016/j.psychres.2025.116558) [D1] |

### Cell-culture evidence (outside the model's mechanisms)

| ID | Disorder | Biological finding | Measured values | Parameter → direction | Evidence type / design | Strength | Parameter implication | Limitations | Source |
|---|---|---|---|---|---|---|---|---|---|
| D06 | BD | Patient-derived (iPSC) astrocytes: altered transcriptome, reduced support of neuronal activity, higher IL-6 secretion after IL-1beta; impaired mitochondrial respiration, higher glycolysis and lipid-droplet accumulation, with lithium-response differences. | Qualitative in the abstracts; higher IL-6 also seen in blood of a separate cohort. | None (the model has no astrocytic cytokine production or metabolic support) → Not applicable | Cell culture (iPSC astrocytes). Vadodaria 2021; Baek 2025. | Finding: weak. Mapping: none. | Relevant biology, but no adjustable parameter represents it: in the model, cytokine arises only from microglial reactivity. | In vitro; lithium-responsive subgrouping; small donor numbers likely. | Vadodaria 2021 (doi:10.1016/j.stemcr.2021.02.004); Baek 2025 (doi:10.1038/s41380-025-03176-w) [D1] |


---

## 7. Disorder by disorder (no uniform signature is assumed)

### 7.1 Major depressive disorder
- **Best-supported signals:** CSF IL-6 (SMD 0.37) and TNF-α (SMD 0.58) higher; TSPO-PET higher in anterior cingulate (SMD 0.78) and temporal cortex (SMD 0.52) (Enache 2019; strong for the finding, indirect for any parameter). Bulk ACC glutamate and Glx lower on MRS (SMD −0.86 and −1.15). Human EAAT2 expression usually lower (Blacker 2019).
- **Against a uniform "inflamed, hypo-uptake" profile:** postmortem MDD microglia are homeostatic and not activated (Snijders 2020); astrocyte markers fall in only half the marker studies; neuroinflammation applies to a subset (up to 27%); striatal D2/3 receptors and dopamine synthesis capacity are not different from controls (g = 0.06 and 0.19), while DAT is lower with selective tracers (g = −0.56).
- **Region:** nearly all glial and MRS findings are frontolimbic cortex (cingulate, prefrontal), not striatum.
- **Model implication:** `V_G` direction only (weak). Microglial parameters: nothing supports raising them at diagnosis level.

### 7.2 Bipolar disorder
- **State-dependent:** mania is hyperdopaminergic (D2/3 up), bipolar depression shows higher DAT; Glx higher in an older meta-analysis but regionally and state-dependently mixed in a later one.
- **Glia:** postmortem microglia not immune-activated (Sneeboer 2019); no gliosis and no inflammatory neuropathology (Harrison 2018); 8 of 15 microglial-marker studies show no effect; one small PET study shows right-hippocampal increase (14 vs 11); in a high-inflammation subgroup, midbrain P2RY12 and CX3CR1 transcripts are *decreased* (Victoriano 2026). Cortical astrocyte expression profile *increased* in a pooled re-analysis (Toker 2018) while GS-positive astrocyte density is unchanged (Bernstein 2015).
- **Patient-derived astrocytes** (cell culture) show reduced neuronal support, higher IL-6 and metabolic changes, which the model has no parameter for.
- **Model implication:** no supported parameter change at diagnosis level. A very weak `s_M` decrease applies to a subgroup.

### 7.3 Schizophrenia
- **Glutamate transporters are contested:** deep-layer ACC transcripts reduced (n=18 vs 21); thalamic EAAT1/2 protein reduced with neuronal compensation; **DLPFC uptake and EAAT2 protein unchanged (n=10 per group)**; cortical astrocyte expression profile *increased* in a pooled re-analysis (341 patients).
- **Microglia:** TSPO-PET increase absent in antipsychotic-free patients (+4%, P=0.981, n=8), present in medicated (+88%, P=0.032, n=8); postmortem results either activation increases or loss of homeostatic signatures; a high-inflammation subtype shows increased activation transcripts.
- **Dopamine:** reward signalling "misallocated"; synthesis capacity differs by mood syndrome in first-episode psychosis.
- **Model implication:** the recorded candidate direction (reduce `V_G`, "moderate") should be treated as **contested**.

### 7.4 ADHD
- **No primary human data on astrocyte glutamate uptake, astrocyte calcium or microglia in either document.** Evidence is one review (oxidative stress, synapse formation, neuroinflammation, excitatory/inhibitory imbalance, from in vitro and genetic data) and animal purinergic work.
- **Model implication:** none.

---

## 8. Comparison of the two documents

### 8.1 Findings supported by both
- **MDD central inflammation** (Enache 2019): cited by both, but it is the same paper, and three of Document 1's later sources (Nussbaumer 2026, Poletti 2024, Snijders 2020) cite it, so this is one evidence stream.
- **Schizophrenia astrocytic-glutamate involvement:** Document 1 (Katsel, plus reviews) and Document 2 (McCullumsmith, O'Donovan, Hu). **Not independent:** Hu 2014 cites Katsel 2011, and Document 1's Mei, Notter and Zhang cite McCullumsmith, Hu and O'Donovan 2017. Blacker 2019 (D1) cites O'Donovan 2017 and Parkin 2018 (D2).
- **Bipolar and ADHD evidence is thin and indirect;** exact parameter mapping is not possible; direct human evidence on recovery after repeated stimulation is lacking.

### 8.2 Only in Document 1
MRS meta-analyses (Luykx, Arnone, Gigante, Chabert); dopamine imaging and reward (Mizuno, Ashok, Jauhar, Whitton); postmortem and PET microglia (Sneeboer, Snijders, Holmes, Haarman, Petrasch-Parwez, Victoriano); patient-derived astrocytes; mouse depression models (Liu, Fan); MDD astrocyte pathology (Rajkowska, Bernstein, Blacker); the pooled transcriptome (Toker); ADHD astrocytes (Dury).

### 8.3 Only in Document 2
Astrocyte-calcium and dopamine mechanism studies (Corkrum, Pittolo, Lazaridis, VanRyzin, Bezerra); all purinergic evidence (Tang, Krügel, Illés, Naffaa); the functional glutamate-uptake null (O'Donovan 2024); antidepressant effects on microglia (Mariani); Hassamal and Wang on MDD inflammation. **Document 1 contains no purinergic evidence, so `a_N`, `k_E`, `k_Ad`, `r7` and `k_X7` are addressed only by Document 2, and only at review level.**

### 8.4 Contradictions
| Topic | One side | Other side | Resolution possible? |
|---|---|---|---|
| Schizophrenia astrocytic glutamate uptake | Reduced transcript/protein (Katsel; McCullumsmith; D1 and D2) | No change in uptake or EAAT2 protein (O'Donovan 2024, D2); increased astrocyte profile (Toker, D1) | No: different regions, assays and levels (mRNA, protein, function) |
| Effect of *reduced* astrocyte calcium | Depression-like phenotype in mice (Liu 2022, D1) | Higher reward valuation in rats (VanRyzin 2025, D2, preprint) | No: different species, region, method |
| Does dopamine drive astrocyte calcium? | Yes, via dopamine signalling in nucleus accumbens (Corkrum) | Not via dopamine receptors in prefrontal cortex; α1-adrenergic (Pittolo) | Region-dependent |
| MDD microglia | TSPO-PET and CSF markers up (Enache) | Postmortem microglia homeostatic, not activated (Snijders) | Partly: TSPO is not microglia-specific |
| BD microglia | Right-hippocampal PET increase (Haarman; n=25) | No activation, no inflammatory neuropathology (Sneeboer; Harrison; Giridharan) | Unresolved |
| Sign of A2A in microglia | "Anti-inflammatory" (D2 text) | Also increases glutamate release (D2 Figure 2) | Unresolved |
| MDD glutamate and the model | Bulk Glx lower (MRS) | Model: lower `V_G` raises resting extracellular glutamate | Different quantities; MRS cannot support `V_G` change |
| Evidence ratings | D1 "strong" (MDD marker claim); D2 "moderate" (calcium) | Counts and coverage tables show weaker support | I downgrade both |

### 8.5 Findings too indirect to map to a model parameter
MRS Glx and NAA; TSPO-PET; EAAT/GS/glutaminase expression in isolation; astrocyte-abundance transcriptomics; kynurenine pathway; rsfMRI connectivity; behavioural demand curves; iPSC astrocyte metabolism and IL-6; lithium effects; antidepressant effects on microglia in vitro; purinergic receptor reviews.

### 8.6 Quantitative data present in one document and absent from the other
Document 1's text contains none; the numbers in section 6 come from abstracts I retrieved. Document 2 contributes: n=10 per group for the DLPFC uptake assay, the 120 s refractory period (6 mice), and behavioural-economics statistics (sucrose α t(16)=3.033, p=0.0079; Pmax U=17, p=0.04; essential value U=11.5, p=0.0082) plus a P2X7 activation level (>100 µM, in a schematic).

### 8.7 Claims needing independent verification
See section 10.

---

## 9. Parameter-by-parameter classification and recommendations

**Classes:** **1** potentially parameterizable (direct evidence for a direction *and* a defensible range); **2** direction only; **3** insufficient evidence (stay at Reference); **4** not applicable (no adjustable parameter corresponds). *Leverage* is from section 5.

| Parameter | Represents | Leverage (primary protocol) | MDD | BD | Schizophrenia | ADHD | Recommendation |
|---|---|---|---|---|---|---|---|
| `V_G` | Maximal astrocytic glutamate uptake | **Threshold at −7.9%** | **2** (weak) | 3 | 3 (**contested**) | 3 | No value. Do not parameterize before a threshold analysis. |
| `K_G` | Uptake half-saturation | Threshold at +48% to +50% | 3 | 3 | 3 | 3 | Reference. No kinetic data in either document. |
| `phi_Ca` | Astrocytic calcium gain | **Inert** | 3 | 3 | 3 | 3 | Reference; a change could not alter any outcome. |
| `tau_Ca` | Calcium time constant | **Inert** | 3 | 3 | 3 | 3 | Reference; same. |
| `a_N` | Activity-dependent nucleotide release | Low | 3 | 3 | 3 | 3 | Reference. |
| `k_E` | Ectonucleotidase conversion | Moderate | 3 | 3 | 3 | 3 | Reference. |
| `k_Ad` | Adenosine clearance | **High** | 3 | 3 | 3 | 3 | Reference. No data; any change would dominate outcomes. |
| `r7` | Normalized P2X7/P2Y12 threshold ratio | **Inert** | 3 | 3 | 3 | 3 | Reference. A normalized ratio, not a concentration; cannot be inferred from ATP or receptor data. |
| `s_M` | Microglial sensing capacity (P2Y12-type) | Moderate | 3 | **2** (very weak; high-inflammation *subgroup*, midbrain mRNA, one study) | 3 | 3 | Reference. A subgroup finding does not justify a diagnosis-level profile. |
| `k_X7` | P2X7-type drive to reactivity | **Inert** | 3 | 3 | 3 | 3 | Reference. |
| `k_Cy` | Cytokine feedback to reactivity | Moderate | 3 | 3 | 3 | 3 | Reference. MDD CSF/PET evidence concerns the cytokine *level*; it cannot identify which rate constant changed (`q_M` and `k_C` are frozen). |
| `k_off` | Reactivity decay | **High** | 3 | 3 | 3 | 3 | Reference. Nothing measures it. |
| `eta1`, `kappa1` | D1 plasticity rate and gain | Recovery time only | 3 | 3 | 3 | 3 | Reference. BD "impaired plasticity" is qualitative and molecular. |
| `eta2`, `lambda2` | D2 plasticity rate and depression gain | **Inert** | 3 | 3 | 3 | 3 | Reference. |
| `M_bias` | Abstract circuit bias | n/a | 4 | 4 | 4 | 4 | Stays 0 (existing evidence record: challenged). |
| Dopamine inputs (`A`, `tau_D`, `beta1`, `beta2`, `c_cue`, `mu_g`, `mu_c`) | Stimulation and dopamine coupling | n/a | 4 | 4 | 4 | 4 | Held identical by design or frozen; dopamine imaging (D02, D03) cannot enter the primary comparison. |
| `k_G` (frozen) | Diffusional glutamate loss | n/a | 4 | 4 | 4 | 4 | Frozen; no data. |

**Class 1: none.** **Class 2: `V_G` (MDD), `s_M` (BD subgroup).** **Class 3: all other adjustable parameters.** **Class 4: dopamine and stimulation inputs, `M_bias`, frozen parameters.**

### 9.1 Why `V_G` for MDD is only "direction only"
- **For:** human EAAT2 expression "usually" decreased in depression (40 studies, Blacker 2019); 13 of 26 postmortem astrocyte-marker studies decreased (Enache 2019); a mouse mechanism shows GLT-1 function is regulated under stress (Fan 2023).
- **Against:** no human functional uptake measurement in MDD; 11 of 26 marker studies found no difference; bulk MRS glutamate is *lower*, while the model's `V_G` reduction *raises* resting glutamate; all findings are frontolimbic cortex, not striatum; the model's response is a threshold at −7.9%.

### 9.2 The mathematical bridge that a numerical value would need
The uptake flux is `V_G · U · G / (K_G + G)`. A measured transporter fold-change *f* (disorder/control) would map to a model change only if (i) uptake capacity is proportional to functional transporter density in the compartment measured, so that `V_G(disorder) = f × V_G(Reference)`; (ii) the measured region and cell fraction represent the striatal astrocytes the model lumps together; (iii) the model's separate capacity state `U` does not already absorb a cytokine- or dopamine-related change. **None of (i)–(iii) is established by any source in either document**, and neither document reports an EAAT fold-change as a number. The only functional measurement (O'Donovan 2024) found no significant difference even where transcripts differed. Therefore no range can be derived, and I am not proposing one. A percentage change in expression must not be applied as the same percentage change in a parameter without establishing (i)–(iii).

### 9.3 Protocol caution from Document 2
Document 2 recommends glial-only and neuronal-only ablations. Its suggested neuronal-only ablation (`beta1`, `beta2`, `eta1`, `eta2`) cannot be run as written: `beta1` and `beta2` are frozen in the app, and `eta2` is inert on the primary outcomes, so the only adjustable neuronal-side parameters are the four plasticity parameters. Of its four suggested glial parameters (`V_G`, `tau_Ca`, `k_X7`, `k_Cy`), `tau_Ca` and `k_X7` are inert. A glial-only ablation of `V_G`, `K_G`, `k_Ad`, `k_off`, `k_E`, `k_Cy`, `s_M` would be informative; the others would show nothing. Document 2 also describes the Reference with the file-default protocol (n=5, 0.5 h pulses, 168 h recovery); the project's primary protocol is A-secondary (n=4, 0.25 h, 336 h), under which the Reference recovers.

---

## 10. Studies and claims to verify independently (priority order)

1. **Lazaridis 2024 (v2, October 2026)**: the cited version was not read; confirm the refractory-period result and sample size in the peer-reviewed or final version. *(Preprint.)*
2. **VanRyzin 2025**: confirm the behavioural-economics statistics in the full text and whether the study is later peer-reviewed. *(Preprint.)*
3. **O'Donovan 2024** (Schizophrenia Bulletin): read in full; it is the only functional uptake assay, and its power (n=10 per group), uptake method and region determine how much weight the null deserves.
4. **McCullumsmith 2015** and **Katsel 2011**: read in full for sample sizes, medication status and effect sizes (the abstracts give none for protein).
5. **Victoriano 2026**: the one source on P2RY12 (`s_M`); read in full, including subgroup definition and sample per subgroup.
6. **Enache 2019**: read the astrocyte-marker table (13/2/11 counts), regions and markers per study.
7. **Zhao 2017**: the DOI does not resolve; locate the paper or drop the claim.
8. **Naffaa 2025**: retrieve the abstract; Document 2's A2A statement rests on it.
9. **Hassamal 2023**: confirm "cytokines correlating with symptom severity" in the full text.
10. **De Oliveira Figueiredo 2022** and **Petrasch-Parwez 2020**: read the addendum and correction notices.
11. **Gigante 2012 vs Chabert 2022**: confirm in full whether the later BD meta-analysis reports a Glx result.
12. **Document 1's ~52 unlisted included papers**: ask for the full list or re-run the search with an exportable list.
13. **Thootkur 2020**: Document 1 cites it for the "unitary profile" caution; the abstract does not say this.

I have **not** independently verified any citation beyond bibliographic and abstract level. In particular, no sample size, effect size or p-value in section 6 has been checked against a full text, except the Lazaridis passages noted.

---

## 11. Proposed metadata revisions (not applied)

Per the standing rule that evidence statuses may only be lowered, I recommend these changes to the *candidate-direction* metadata of the primary profiles, for your approval. **None has been made.**

| Profile | Current record | Proposed |
|---|---|---|
| MDD-inspired, `V_G` reduce | "strong (review's rating)", human postmortem and MRS | **Lower to "direction only; weak–moderate at marker level, no functional human data"**; add limitations: sign conflict with MRS, frontolimbic not striatal, homeostatic (non-activated) postmortem microglia, subset (≤27%) neuroinflammation |
| Schizophrenia-inspired, `V_G` reduce | "moderate (review's rating)" | **Lower to "contested"**; add O'Donovan 2024 (no change in uptake or EAAT2 protein, n=10/group) and Toker 2018 (increased cortical astrocyte profile) as conflicting evidence |
| BD-inspired | none | Keep "no supported change". *Optional, your decision:* record a candidate `s_M` decrease for a high-inflammation subgroup (single midbrain mRNA study) as **very weak and not diagnosis-level**. Adding it is the only proposal here that adds rather than lowers, so I am leaving it for you to decide |
| ADHD-inspired | none | No change |

All four profiles keep exactly the Reference values.

---

## 12. Evidence gaps and the proposed next research step

### 12.1 Gaps (both documents agree on several)
1. Human **functional** glutamate-uptake kinetics (Vmax, Km) in any disorder and any region; only one null assay exists.
2. **Striatal** (ventral and dorsal) glial data: nearly everything is cingulate, prefrontal or thalamic.
3. Human astrocytic **calcium** measures in any disorder (none).
4. **Purinergic** quantities: nucleotide release, ectonucleotidase activity, adenosine clearance, P2X7/P2Y12 expression in any disorder (none).
5. **Recovery kinetics** after repeated reward stimulation: the model's central outcome has no empirical anchor.
6. **ADHD** primary human glial data (none).
7. **Subgroup and state** resolution: findings sharpen only after stratification by mood state, psychosis, suicide or inflammation.
8. A quantitative **bridge** between expression (protein, mRNA) and uptake or signalling rate in the same human tissue.

### 12.2 Proposed next step (for your approval)
1. **Threshold and identifiability analysis first, no new literature.** Using the project's existing sensitivity tooling, map the "recovered/persistent" boundary for `V_G`, `K_G`, `k_Ad` and `k_off` on A-secondary and the other documented protocols, and report how narrow an evidence interval would have to be to stay on one side. This turns "what precision of evidence is needed?" into a number *before* anyone picks a value. Output to a new folder; frozen files and profiles untouched.
2. **Targeted, verified literature searches** for the eight gaps above, using retrievable abstracts and full text, with the same verification levels used here.
3. **Decide the representation of any future value:** an interval-valued, clearly labelled exploratory assumption in a separate "ablation" set (as Document 2 recommends), not in the five primary profiles, until a direct measurement and a justified bridge exist.
4. **Independent verification of the section 10 list** before any of those studies is cited in a profile.

I recommend step 1. It needs no new claims about biology and would show whether parameterizing `V_G` can be done meaningfully at all.

---

## Appendix A. Source verification (all 65 distinct DOIs)

| Cite | DOI | In | Verification level | Flags |
|---|---|---|---|---|
| Arnone 2015 | 10.1016/j.euroneuro.2015.04.016 |  | abstract read (Europe PMC) |  |
| Ashok 2017 | 10.1038/mp.2017.16 |  | abstract read (Europe PMC) |  |
| Baek 2025 | 10.1038/s41380-025-03176-w |  | abstract read (Europe PMC) |  |
| Bansal 2024 | 10.3390/ijms25126357 |  | bibliographic record verified; abstract retrieved but not reviewed |  |
| Bernstein 2015 | 10.3389/fncel.2015.00273 |  | abstract read (Europe PMC) |  |
| Bezerra 2024 | 10.1371/journal.pcbi.1012688 |  | abstract read (Europe PMC) | Crossref lists a 'new version' notice (2024-12-30) |
| Blacker 2019 | 10.1159/000501885 |  | abstract read (Europe PMC) |  |
| Brisch 2021 | 10.1007/s00406-021-01334-z |  | abstract read (Europe PMC) |  |
| Chabert 2022 | 10.3390/ijms23168974 |  | abstract read (Europe PMC) |  |
| Corkrum 2020 | 10.1016/j.neuron.2019.12.026 |  | abstract read (Europe PMC) |  |
| Dai 2022 | 10.3390/brainsci12111513 |  | abstract read (Europe PMC) |  |
| de Oliveira Figueiredo 2022 | 10.1002/glia.24221 |  | abstract read (Europe PMC) | Addendum published (10.1002/glia.24275); not read |
| De Picker 2017 | 10.3389/fpsyt.2017.00238 |  | abstract read (Europe PMC) |  |
| Dury 2025 | 10.1016/j.psychres.2025.116558 |  | abstract read (Europe PMC) |  |
| Enache 2019 | 10.1016/j.bbi.2019.06.015 |  | abstract read (Europe PMC) |  |
| Fan 2023 | 10.1172/jci160016 |  | abstract read (Europe PMC) |  |
| Gigante 2012 | 10.1111/j.1399-5618.2012.01033.x |  | abstract read (Europe PMC) |  |
| Giridharan 2019 | 10.1038/s41380-019-0448-7 |  | abstract read (Europe PMC) | Abstract counts inconsistent (17 studies; 9+8+2=19) |
| González-Arias 2025 | 10.1007/s11064-025-04483-y |  | bibliographic record verified; abstract retrieved but not reviewed |  |
| Haarman 2014 | 10.1016/j.bbi.2014.03.016 |  | abstract read (Europe PMC) |  |
| Harrison 2018 | 10.1038/s41380-018-0213-3 |  | abstract read (Europe PMC) |  |
| Hassamal 2023 | 10.3389/fpsyt.2023.1130989 |  | abstract read (Europe PMC) |  |
| Holmes 2016 | 10.1038/mp.2016.180 |  | abstract read (Europe PMC) |  |
| Hu 2014 | 10.1111/nyas.12547 |  | abstract read (Europe PMC) |  |
| Illes 2023 | 10.1016/j.nbd.2023.106229 |  | abstract read (Europe PMC) |  |
| Jauhar 2025 | 10.1001/jamapsychiatry.2025.1811 |  | abstract read (Europe PMC) |  |
| Katsel 2011 | 10.1038/npp.2010.252 |  | abstract read (Europe PMC) |  |
| Krügel 2015 | 10.1016/j.neuropharm.2015.10.032 |  | abstract read (Europe PMC) | printed year differs from Crossref (2016) |
| Lazaridis 2024 | 10.1101/2024.12.01.626240 |  | abstract read (Europe PMC); full text searched for specific claims | Preprint (bioRxiv); v1 full text searched; cited v2 (Oct 2026) not read |
| Liu 2022 | 10.1126/sciadv.abo2098 |  | abstract read (Europe PMC) |  |
| Lu 2024 | 10.1016/j.biopsych.2024.07.017 |  | abstract read (Europe PMC) | printed year differs from Crossref (2025) |
| Luykx 2011 | 10.1016/j.neubiorev.2011.05.014 |  | abstract read (Europe PMC) | printed year differs from Crossref (2012) |
| Machado-Vieira 2013 | 10.3109/15622975.2013.830775 |  | abstract read (Europe PMC) |  |
| Mariani 2022 | 10.1177/02698811211069110 |  | abstract read (Europe PMC) |  |
| McCullumsmith 2015 | 10.1038/mp.2015.148 |  | abstract read (Europe PMC) |  |
| Mei 2018 | 10.3389/fpsyt.2018.00544 |  | abstract read (Europe PMC) |  |
| Mendez-Victoriano 2026 | 10.1016/j.bbi.2026.106276 |  | abstract read (Europe PMC) |  |
| Mizuno 2023 | 10.1177/02698811231200881 |  | abstract read (Europe PMC) |  |
| Mondelli 2017 | 10.1016/s2215-0366(17)30101-3 |  | abstract read (Europe PMC) |  |
| Naffaa 2025 | 10.37349/en.2025.100676 |  | bibliographic record verified (Crossref only); abstract not retrieved | Abstract not retrievable (not indexed in Europe PMC) |
| Notter 2021 | 10.1177/23982128211009148 |  | bibliographic record verified; abstract retrieved but not reviewed |  |
| Nussbaumer 2026 | 10.1038/s41380-026-03614-3 |  | abstract read (Europe PMC) |  |
| O’Donovan 2017 | 10.1038/s41537-017-0037-1 |  | abstract read (Europe PMC) |  |
| O’Donovan 2024 | 10.1093/schbul/sbae092 |  | abstract read (Europe PMC) |  |
| Parkin 2018 | 10.5498/wjp.v8.i2.51 |  | abstract read (Europe PMC) |  |
| Petrasch-Parwez 2020 | 10.1007/s00406-020-01107-0 |  | abstract read (Europe PMC) | Correction published (10.1007/s00406-021-01339-8); not read |
| Pittolo 2022 | 10.1016/j.celrep.2022.111426 |  | abstract read (Europe PMC) |  |
| Poletti 2024 | 10.1038/s41398-024-02921-z |  | abstract read (Europe PMC) |  |
| Rajkowska 2013 | 10.2174/13894501113149990156 |  | abstract read (Europe PMC) |  |
| Rawani 2024 | 10.3390/biom15010010 |  | abstract read (Europe PMC) |  |
| Reddy-Thootkur 2020 | 10.1016/j.schres.2020.02.001 |  | abstract read (Europe PMC) | printed year differs from Crossref (2022) |
| Rivera 2019 | 10.1038/s41398-019-0542-2 |  | abstract read (Europe PMC) |  |
| Sneeboer 2019 | 10.1038/s41398-019-0490-x |  | abstract read (Europe PMC) |  |
| Snijders 2020 | 10.1038/s41380-020-00896-z |  | abstract read (Europe PMC) |  |
| Snijders 2025 | 10.1016/b978-0-443-19102-2.00010-7 |  | bibliographic record verified; abstract retrieved but not reviewed |  |
| Tang 2022 | 10.2174/1570159x20666220302152400 |  | abstract read (Europe PMC) |  |
| Toker 2018 | 10.1016/j.biopsych.2018.07.010 |  | abstract read (Europe PMC) |  |
| Vadodaria 2021 | 10.1016/j.stemcr.2021.02.004 |  | abstract read (Europe PMC) |  |
| VanRyzin 2025 | 10.1101/2025.10.20.683571 |  | abstract read (Europe PMC) | Preprint (bioRxiv) |
| Wang 2025 | 10.1016/j.lfs.2025.123373 |  | bibliographic record verified; abstract retrieved but not reviewed |  |
| Whitton 2014 | 10.1097/yco.0000000000000122 |  | abstract read (Europe PMC) | printed year differs from Crossref (2015) |
| Wohleb 2016 | 10.1038/nrn.2016.69 |  | abstract read (Europe PMC) |  |
| Yüksel 2010 | 10.1016/j.biopsych.2010.06.016 |  | bibliographic record verified; abstract retrieved but not reviewed |  |
| Zhang 2021 | 10.1007/s11064-020-03212-x |  | abstract read (Europe PMC) |  |
| Zhao 2017 | 10.3760/cma.j.issn.1006-7884.2017.02.007 |  | unverified (no bibliographic record) | DOI not found in Crossref or Europe PMC |

## Appendix B. Files produced

| File | Contents |
|---|---|
| `evidence_audit_report.md` | This report |
| `evidence_table.csv` | The combined evidence table (all required fields, one row per finding) |
| `source_verification.csv` | Per-reference verification (Crossref, Europe PMC, level, flags) |
| `model_leverage_probe.csv` | Single-parameter probe results (section 5) |
| `model_threshold_scan.csv` | `V_G` and `K_G` threshold scans (section 5) |
| `leverage_probe.py` | The read-only script that produced the two CSV files above |

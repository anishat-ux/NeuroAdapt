# Sources and evidence gaps

## 1. Where every statement comes from

| Kind of statement | Source |
|---|---|
| What the code does (profiles, store, sliders, comparison) | The working tree read in this stage; the end-to-end run in `workflow_check.py` |
| What GitHub contains | The GitHub web page and API for `anishat-ux/NeuroAdapt` fetched in this stage (`main` = `5afae24`) |
| Biology (findings, effect sizes, evidence ratings) | `research/evidence_audit/evidence_table.csv` (39 rows), `evidence_audit_report.md`, `source_verification.csv`. I did not retrieve or read any paper myself in this stage |
| Model behavior (sensitivity, thresholds, interactions, identifiability) | `research/threshold_identifiability/` (CSVs, report, `final_validation_report.md`) |
| `M_bias` behavior | `mbias_scan.csv` (this folder), `experiments/mbias_magnitude_report.md`, `docs/decisions_log.md` |
| Slider positions per class | `slider_grid_classes.csv` (this folder) |
| Original registry statuses (E01–E27) | `evidence/registry.csv` (all `recalled_unverified`; literature assessments added later) |
| Review text and candidate directions | The two Consensus PDFs (local, git-ignored) as read by the audit, and `profiles/primary/*.json` |

No parameter value, range or multiplier in this folder comes from a source. Where numbers appear for model behavior they are probes of the slider range, not proposals.

## 2. What the underlying literature work was and was not

- **Two supplied documents.** Document 1 (`_NeuroAdapt_Scientific_Literature_Review_and_Evi.pdf`, 12 pages) is a disorder-by-disorder review with no quantitative data and an empty consensus meter. Document 2 (`Conduct_a_rigorous_comprehensive_literature_revie.pdf`, 11 pages) is mostly its own instruction prompt followed by a short report. Both are AI-generated syntheses.
- **Independent verification of sources (done in the evidence audit).** Of 65 distinct DOIs: 64 resolve in Crossref to a record whose title matches the review's entry; 1 could not be verified (Zhao 2017). Breakdown of the verification level reached:

| Level | Sources |
|---|---|
| Abstract read (Europe PMC) | 56 |
| Abstract read and full text searched for specific claims (one preprint, version 1 only) | 1 |
| Record verified; abstract retrieved but not reviewed | 6 |
| Record verified (Crossref only); abstract not retrievable | 1 (Naffaa 2025) |
| Unverified, no bibliographic record | 1 (Zhao 2017) |

- **What this does not show.** DOI resolution confirms that a citation exists and its title matches. It does not confirm that the review summarised the paper correctly, that the effect size quoted is right, or that the paper's methods support the review's use of it. **No paper was read in full.** Reading an abstract is a screen, not an appraisal of design, sample, confounds or statistics.
- **Preprints and corrections.** Lazaridis 2024 and VanRyzin 2025 are bioRxiv preprints (the cited Lazaridis version 2 was not read). Two cited papers carry a published addendum or correction.
- **Overlap and non-independence.** Several schizophrenia glutamate-transporter findings sit in one citation cluster, and several MDD inflammation statements trace to Enache 2019. Counting them as separate confirmations would overstate the evidence.
- **Years and dates.** Some printed years differ from Crossref (Krügel 2015/2016, Luykx 2011/2012, Whitton 2014/2015). Several 2025–2026 sources are cited; the audit verified their records and abstracts only.

## 3. Sources used in the matrix, with the verification level reached

All rows are from `source_verification.csv`. "Abstract read" means Europe PMC's abstract was read by the earlier audit.

| Source (as cited in the matrix) | DOI | Level |
|---|---|---|
| Enache 2019 | 10.1016/j.bbi.2019.06.015 | abstract read |
| Blacker 2019 | 10.1159/000501885 | abstract read |
| Bernstein 2015 | 10.3389/fncel.2015.00273 | abstract read |
| Luykx 2011; Arnone 2015 | 10.1016/j.neubiorev.2011.05.014; 10.1016/j.euroneuro.2015.04.016 | abstract read |
| Gigante 2012; Chabert 2022 | 10.1111/j.1399-5618.2012.01033.x; 10.3390/ijms23168974 | abstract read |
| Katsel 2011 | 10.1038/npp.2010.252 | abstract read |
| McCullumsmith 2015 | 10.1038/mp.2015.148 | abstract read |
| O'Donovan 2024 | 10.1093/schbul/sbae092 | abstract read |
| O'Donovan 2017; Parkin 2018; Hu 2014 | 10.1038/s41537-017-0037-1; 10.5498/wjp.v8.i2.51; 10.1111/nyas.12547 | abstract read |
| Toker 2018 | 10.1016/j.biopsych.2018.07.010 | abstract read |
| Fan 2023 | 10.1172/jci160016 | abstract read |
| Corkrum 2020; Pittolo 2022 | 10.1016/j.neuron.2019.12.026; 10.1016/j.celrep.2022.111426 | abstract read |
| Lazaridis 2024 (preprint) | 10.1101/2024.12.01.626240 | abstract read; v1 full text searched; cited v2 not read |
| VanRyzin 2025 (preprint) | 10.1101/2025.10.20.683571 | abstract read |
| Liu 2022 | 10.1126/sciadv.abo2098 | abstract read |
| Bezerra 2024 | 10.1371/journal.pcbi.1012688 | abstract read (Crossref lists a "new version" notice) |
| Tang 2022; Illes 2023; Krügel 2015 | 10.2174/1570159x20666220302152400; 10.1016/j.nbd.2023.106229; 10.1016/j.neuropharm.2015.10.032 | abstract read |
| Naffaa 2025 | 10.37349/en.2025.100676 | record verified only; abstract not retrievable |
| Snijders 2020; Sneeboer 2019; Harrison 2018 | 10.1038/s41380-020-00896-z; 10.1038/s41398-019-0490-x; 10.1038/s41380-018-0213-3 | abstract read |
| Mendez-Victoriano 2026 | 10.1016/j.bbi.2026.106276 | abstract read |
| Hassamal 2023; Wohleb 2016; Mondelli 2017 | 10.3389/fpsyt.2023.1130989; 10.1038/nrn.2016.69; 10.1016/s2215-0366(17)30101-3 | abstract read |
| Haarman 2014; Holmes 2016; Nussbaumer 2026 | 10.1016/j.bbi.2014.03.016; 10.1038/mp.2016.180; 10.1038/s41380-026-03614-3 | abstract read |
| Machado-Vieira 2013 | 10.3109/15622975.2013.830775 | abstract read |
| Mizuno 2023; Ashok 2017; Whitton 2014; Jauhar 2025 | 10.1177/02698811231200881; 10.1038/mp.2017.16; 10.1097/yco.0000000000000122; 10.1001/jamapsychiatry.2025.1811 | abstract read |
| Dury 2025 | 10.1016/j.psychres.2025.116558 | abstract read |
| Vadodaria 2021; Baek 2025 | 10.1016/j.stemcr.2021.02.004; 10.1038/s41380-025-03176-w | abstract read |

## 4. Evidence gaps that block parameterization

Ordered by how much each would change what can be done. Items 1–8 repeat the audit's gaps; 9–12 are added by the threshold, identifiability and slider work.

1. **Human functional glutamate-uptake kinetics** (capacity and half-saturation) in any of the four disorders, in any region. One functional assay exists and is null (O'Donovan 2024, n=10 per group).
2. **Striatal (ventral and dorsal) glial data.** Nearly all findings are from cingulate, prefrontal cortex, thalamus, CSF or midbrain.
3. **Human astrocytic calcium** measurements in any disorder: none.
4. **Purinergic quantities** (nucleotide release, ectonucleotidase activity, adenosine clearance, P2X7 and P2Y12 expression): none for any disorder.
5. **Recovery kinetics after repeated reward-circuit stimulation.** The model's central outcome has no empirical anchor.
6. **ADHD primary human glial data**: none.
7. **Subgroup and state resolution.** Findings sharpen only after stratifying by mood state, psychosis, medication, suicide or inflammation, and diagnosis-level averages mislead.
8. **A quantitative bridge from expression (protein or mRNA) to uptake or signalling rate** in the same tissue.
9. **A conversion from any real-world quantity into this model's normalized units.** `K_G` is normalized to baseline extracellular glutamate; `r7` is a normalized threshold ratio; `V_G` is a rate scale tied to the capacity state `U`. Without a calibrated mapping, no measured value can be entered.
10. **A justified decision about the Reference's status.** The Reference is a convention. The model has two stable no-input states and the Reference ends in different ones under different protocols. What "baseline" should mean for outcome comparison (which protocol, which class) is a project decision, not a literature finding.
11. **Identifiability beyond the Reference.** The identifiability results are local at the Reference, noise-free and for A-secondary. They say nothing about identifiability from data. A design question for any future experiment is which observable would separate `V_G` from `K_G`, `k_E` from `s_M`, and `k_Cy` from `k_off`.
12. **Evidence for `M_bias`.** It is a mathematical device with no measured counterpart (registry E22 rated "challenged").

## 5. Recommended next research steps (for your decision; none started)

1. Targeted, full-text search (with the same verification levels the audit used) for: human or animal **functional** astrocytic glutamate-uptake kinetics (Vmax and Km) in striatum; **adenosine clearance** kinetics (nucleoside transporter) in striatum; the **expression-to-uptake** relation in the same tissue; **subgroup-resolved** microglial markers. Start with the items that would address the parameters whose effect is strongest (`V_G`, `K_G`, `k_Ad`).
2. A direct ADHD-focused search, because the existing reviews do not provide one.
3. Read in full, not by abstract, the few papers that carry the most weight for a decision: Enache 2019, Blacker 2019, O'Donovan 2024, Katsel 2011, McCullumsmith 2015, Mendez-Victoriano 2026.
4. Decide how the model would convert a measured fold-change into a parameter change, and test that conversion in the model before any number is stored.
5. Decide whether disorder-inspired profiles should differ at all, or remain equal to the Reference and be used only as named slots for later evidence-based work.

# Source verification audit

Checks whether `source_verification_log.md` and the four disorder reports describe their sources at the right verification level, and whether reported quantitative values are actually present in the accessible material. Independent DOI resolutions were performed this stage via Crossref.

## Independent DOI resolutions (this stage)

| DOI | Resolves to | Matches citation? |
|---|---|---|
| 10.1073/pnas.0507901102 | Choudary et al. 2005, PNAS, "Altered cortical glutamatergic and GABAergic signal transmission with glial involvement in depression" | **Yes.** Abstract confirms "significant down-regulation of SLC1A2 and SLC1A3" and decreased GLUL, and explicitly states these "could elevate levels of extracellular glutamate." **No fold numbers in the abstract** — so the package's "folds NOT verified" is accurate. |
| 10.1016/j.bbi.2019.06.015 | Enache, Pariante, Mondelli 2019, "Markers of central inflammation in MDD: … CSF, PET and post-mortem brain tissue" | **Yes.** Confirms the CSF/PET/postmortem scope; specific SMDs (ACC TSPO 0.78) are not in the Crossref abstract snippet and rest on the EPMC abstract read (logged `verified_abstract`). |
| 10.1093/schbul/sbae092 | O'Donovan et al., Schizophr Bull, EAAT2 synaptosome study | **Yes.** Crossref abstract confirms "no significant changes in EAAT2 protein expression or glutamate uptake … (n = 10/group)" and "not associated with antipsychotic medications." Print 2025(3), online 2024 — package labels it "O'Donovan 2025 (online 2024)," which is accurate. |
| 10.1016/j.bbi.2020.02.010 | Osimo et al. 2020, "Inflammatory markers in depression … 5,166 patients and 5,083 controls" | **Yes.** Title confirms the N; package marks `verified_fulltext`. |
| 10.1371/journal.pcbi.1006040 | Flanagan et al. 2018 (astrocytic glutamate / post-synaptic excitability) | **Yes** (title/authors). |
| 10.1186/s12974-018-1384-1 | Vaughan et al. 2018 (neuroinflammation model, TBI) | **Yes** (title/authors). |

All DOIs checked resolve to exactly the cited works. No fabricated or misattributed DOI was found.

## Verification-level accuracy — specific items the task flagged

- **Choudary 2005 fold changes:** The log and MDD report state the direction is verified but **the 0.65–0.85 folds are NOT verified** (full text unretrievable; abstract has no numbers). Independently confirmed: the abstract carries no fold values. **Honest and correct** — a clear improvement over the prior stage, which presented "fold 0.65–0.85" as if sourced.
- **O'Donovan EAAT2 / year labeling:** correctly labeled "2025 (online 2024)"; the null-uptake finding and n=10/group are present in the abstract. The exact F/P (F(1,16)=0.014, P=0.907) is marked `recalled_unverified` — correct, as it is not in the abstract.
- **MDD TSPO PET vs postmortem:** Enache/Schubert (PET up) and Snijders/Böttcher (postmortem homeostatic) are all `verified_abstract`; the contradiction is represented accurately.
- **BD microglial misattribution:** The package **corrects** the prior stage's claim that Méndez-Victoriano 2026 showed a BD microglial-transcript *decrease*, finding no such BD decrease and flagging a likely misattribution of a schizophrenia result (North 2021). This is a genuine, well-documented correction and downgrades BD s_M C→E. **Strength.**
- **ADHD DAT heterogeneity:** Fusar-Poli 2012 (+14%, medication-moderated), Volkow 2009 (lower, non-medicated), Itagaki 2024 (lower, drug-naive) are represented as medication-heterogeneous and as mapping to **no adjustable parameter**. Accurate; abstracts only (Fusar-Poli paywalled, Volkow truncated) — correctly flagged.
- **Cytokine meta-analyses:** Osimo 2020 (`verified_fulltext`, effect sizes g=0.61/0.54/0.71 consistent with the title's cohort), Goldsmith 2016, Dowlati 2010 (effect sizes stripped from abstract, so qualitative only) — levels, correctly not mapped to k_Cy as a gain.

## Are any quantitative values presented beyond their verified level?

- No numeric value drives any A/B cell (there are none), so no magnitude is over-credited into a calibration.
- Effect sizes used to justify **C** cells: MDD V_G rests on a *direction* (Choudary/Blacker) that is genuinely in the abstract — no magnitude claimed. MDD s_M/kappa1 cite verified effect sizes (TSPO SMDs; reward findings) but, as the classification/translation audits show, those values are for quantities that do **not** map to the parameter — the problem there is the classification, not the verification (the numbers themselves are honestly sourced at abstract level).
- The log does not upgrade status on DOI resolution alone: items with only metadata (Plavén-Sigray 2021) are marked `verified_metadata`; abstract-only effect sizes (Dowlati, Fusar-Poli) are flagged as such; recalled items (Howes d, Holmes +88%, Machado-Vieira, Setiawan/Nettis) are `recalled_unverified` and not used for numbers.

## Verdict

Source verification is **accurate and conservative**. DOIs resolve correctly; verification levels match what is actually accessible; unverified magnitudes (Choudary folds, O'Donovan F/P, Howes d, Holmes TSPO) are explicitly flagged and not relied upon; and the BD misattribution correction is a real strength. No source is described as verified beyond the level actually accessed. The only caveat is upstream of verification: two C cells (MDD s_M, kappa1) attach honestly-sourced numbers to parameters those numbers do not map to — a classification defect, not a verification defect.

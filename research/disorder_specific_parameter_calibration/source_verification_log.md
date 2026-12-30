# Source verification log

What was actually accessed and verified this stage. Tools: Europe PMC helper (`research/cross_disorder_parameter_evidence/tools/epmc.py`) for abstracts/OA full text; Crossref (`api.crossref.org/works/DOI`) for DOI/title/year/abstract metadata. A source is "verified" only if accessed and read this stage.

Verification levels: `verified_fulltext` (OA full-text passages read); `verified_abstract` (abstract read via EPMC or Crossref); `verified_metadata` (DOI/title/year confirmed, abstract empty/unavailable); `recalled_unverified` (named but not retrievable this stage — numbers not trusted).

## Tool checks performed
- Crossref live check: resolved `10.1038/sj.mp.4001665` (connectivity test), `10.1093/schbul/sbae092` (O'Donovan — abstract confirms "no significant changes in EAAT2 protein expression or glutamate uptake... n=10/group" and "not associated with antipsychotic medications"), `10.1016/j.bbi.2020.02.010` (Osimo — title confirms "5,166 patients and 5,083 controls"), `10.1371/journal.pcbi.1006040` (Flanagan title), `10.1186/s12974-018-1384-1` (Vaughan title).
- Europe PMC live search confirmed working (returned current OA records with `oa:Y/N` flags).
- Identifiability tools re-run from source: `estimability_test.py` (s_G invariance residual 0–3.6e-15; slope-only observability) and `relaxation_check.py` (matched (V_G,K_G) RMS 3.0e-4 indistinguishable).

## BD sources
| Source | DOI | Level |
|---|---|---|
| Haarman 2014 | 10.1016/j.bbi.2014.03.016 | verified_abstract |
| Sneeboer 2019 | 10.1038/s41398-019-0490-x | verified_abstract+fulltext |
| Goldsmith 2016 | 10.1038/mp.2016.3 | verified_abstract |
| Zhu 2022 | 10.1016/j.bbi.2022.06.012 | verified_abstract |
| Méndez-Victoriano 2026 | 10.1016/j.bpsgos.2025.100650 | verified_abstract+partial fulltext |
| Nussbaumer 2026 | 10.1038/s41380-026-03614-3 | verified_abstract |
| Zhang 2026 | 10.1016/j.ajp.2026.105238 | verified_abstract |
| Cavaleri 2026 | 10.1192/j.eurpsy.2026.10174 | verified_abstract (some p-values garbled; not quoted) |
| Machado-Vieira 2013 | — | recalled_unverified |

## MDD sources
| Source | DOI | Level |
|---|---|---|
| Choudary 2005 | 10.1073/pnas.0507901102 | verified_abstract+Crossref; numeric folds NOT verified (full text unretrievable) |
| Blacker 2020 | 10.1159/000501885 | verified_abstract (year 2020, online 2019) |
| Arnone 2015 | 10.1016/j.euroneuro.2015.04.016 | verified_abstract |
| Enache 2019 | 10.1016/j.bbi.2019.06.015 | verified_abstract |
| Schubert 2021 | 10.1016/j.bpsc.2020.12.017 | verified_abstract |
| Snijders 2021 | 10.1038/s41380-020-00896-z | verified_abstract (year 2021, online 2020) |
| Böttcher 2020 | 10.1038/s41398-020-00992-2 | verified_abstract |
| Osimo 2020 | 10.1016/j.bbi.2020.02.010 | verified_fulltext+Crossref |
| Dowlati 2010 | 10.1016/j.biopsych.2009.09.033 | verified_abstract+Crossref (effect sizes stripped from abstract) |
| Keren 2018 | 10.1176/appi.ajp.2018.17101124 | verified_abstract |
| Huys 2013 | 10.1186/2045-5380-3-12 | verified_abstract+fulltext |
| Setiawan 2015/2018; Nettis 2021 | — | recalled_unverified |

## Schizophrenia sources
| Source | DOI | Level |
|---|---|---|
| O'Donovan 2025 (online 2024) | 10.1093/schbul/sbae092 | verified_abstract+Crossref abstract |
| Katsel 2011 | 10.1038/npp.2010.252 | verified_abstract |
| Toker 2018 | 10.1016/j.biopsych.2018.07.010 | verified_abstract |
| Snijders 2021 (Glia) | 10.1002/glia.23962 | verified_abstract |
| Nussbaumer 2026 | 10.1038/s41380-026-03614-3 | verified_abstract |
| Goldsmith 2016 | 10.1038/mp.2016.3 | verified_abstract |
| Howes 2012 | 10.1001/archgenpsychiatry.2012.169 | verified_abstract (d≈0.79 recalled_unverified) |
| Brugger 2020 | 10.1016/j.biopsych.2019.07.008 | verified_abstract |
| Sahay 2024 | 10.3390/cells13191657 | verified_abstract |
| Plavén-Sigray 2021 | 10.1016/j.biopsych.2020.05.028 | verified_metadata (abstract empty) |
| Holmes 2016 | — | recalled_unverified |

## ADHD sources
| Source | DOI | Level |
|---|---|---|
| Fusar-Poli 2012 | 10.1176/appi.ajp.2011.11060940 | verified_abstract (paywalled full text) |
| Volkow 2009 | 10.1001/jama.2009.1308 | verified_abstract (truncated before stats) |
| Itagaki 2024 | 10.1002/pcn5.177 | verified_abstract |
| MacDonald 2024 | 10.3389/fpsyt.2024.1492126 | verified_abstract |
| Bouyssi-Kobar 2026 | 10.1038/s41398-026-03898-7 | verified_fulltext_partial |
| Chen 2026 | 10.1007/s00787-026-03068-6 | verified_abstract (paywalled) |
| Cleary 2026 | 10.1159/dne/aclag006 | verified_abstract |
| Altunkılıç 2026 | 10.1007/s00431-026-07627-6 | verified_abstract |
| Jia 2025 | 10.1007/s11302-024-10059-2 | verified_abstract |

## Computational models
| Model | DOI | Level |
|---|---|---|
| Flanagan 2018 | 10.1371/journal.pcbi.1006040 | verified_metadata (title/authors) |
| Vaughan 2018 | 10.1186/s12974-018-1384-1 | verified_metadata (title/authors) |
| Gurney 2015 | 10.1371/journal.pbio.1002034 | prior inventory (not re-fetched) |
| Antal 2026 | 10.1007/s11064-026-04885-6 | prior inventory |
| Dvorzhak 2019 | 10.1523/jneurosci.2865-18.2019 | prior inventory (numeric anchors verified in earlier stage) |

## Sources that could not be fully verified
- Choudary 2005 numeric folds (0.65–0.85): direction confirmed, magnitudes unverified — full text not retrievable.
- Howes 2012 d≈0.79; Holmes 2016 TSPO +88%; O'Donovan F/P values: not readable from abstracts (recalled_unverified).
- Machado-Vieira 2013; Setiawan/Nettis TSPO: not retrievable this stage.
- Plavén-Sigray 2021: exists (metadata) but effect sizes unreadable.
- Cohort medication status for Katsel/Toker/O'Donovan: not verified.

## Important correction surfaced
The prior cross-disorder matrix attributed a **BD microglial-transcript decrease** to Méndez-Victoriano 2026 (basis for BD s_M = C). On re-reading, that paper's verified content shows cytokine/TNF-receptor transcripts *up* in a high-inflammation subgroup, with **no BD microglial-transcript decrease**; the "reduced microglia" result in its reference list concerns a *schizophrenia* subgroup (North 2021). BD s_M is downgraded C→E accordingly. This is recorded as a lowered (not raised) status, consistent with verification-first discipline.

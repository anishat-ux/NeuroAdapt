# Glutamate calibration dataset search report

**Status: research only.** No engine equation, Reference/calibration, profile, slider, UI or experiment file was changed. No parameter value was assigned. Nothing was committed or pushed. All files in `research/glutamate_calibration_dataset/`.

## Objective

Find a real experimental dataset that can quantitatively constrain the actual NeuroAdapt glutamate uptake equation `V_G*U*G/(K_G+G)`, and specifically one that can **separate** V_G and K_G, which (from Stage 2) requires concentration-dependent uptake spanning the saturation knee, plus a physical-to-model mapping.

## Search strategy

Europe PMC queries (helper `tools/epmc.py`), in three passes:
1. Title+abstract compound queries for astrocytic/synaptosomal uptake with Km and Vmax (no hits - too restrictive).
2. Free-text queries for uptake kinetics, regional synaptosomal uptake, reconstituted-liposome turnover, saturation kinetics.
3. Title-targeted queries for the canonical regional/functional uptake-kinetics papers.

I also re-examined the five Stage-1 papers (Dvorzhak 2019, Thomas 2009, Petr 2015, Schlag 1998, Arriza 1994) specifically for concentration-series data, and checked the one accessible full text (Thomas) for the concentrations actually used.

## What the search returned

- The modern index surfaces mostly **reviews** (Ryan 2021), **single-molecule/structural** transport studies (Trinco 2021 GltTk; Ciftci 2020), and **disease/mechanism** papers, not tissue-level concentration-response uptake curves. The classic tissue kinetic literature (Robinson, Danbolt, Rothstein-era synaptosomal Km/Vmax) is sparsely indexed and was not retrievable as usable numerical data here.
- Among the candidates, the ones that bear on E2 are the five already known plus Trinco 2021 (mechanistic) and Ryan 2021 (review). Full inventory: `candidate_dataset_inventory.csv`; verification: `source_and_data_verification.csv`.

## Key new clarification this stage

**Thomas 2009 does not provide a concentration-response curve.** Reading the full text, the "20, 40 and 60 microM l-glutamate" are **electrode calibration** solutions; the in vivo uptake measurement used a single ~125 microM local bolus. So Thomas gives one operating point, not a dose series. This matters because a single point cannot separate V_G from K_G (Stage 2).

Likewise:
- **Dvorzhak 2019** is a single evoked cleft transient per synapse (a fitted TauD), not a concentration isotherm.
- **Schlag 1998** does fit Vmax and Km to a concentration series (the abstract gives only the 2x fold change under cAMP; absolute values are in the full-text figures), but it is a **cortical astrocyte culture**, not striatal tissue, and the numbers are not on the model's normalized axis.
- **Arriza 1994** gives a transporter Km from a concentration series, but on the **cloned-protein** scale.
- **Petr 2015** gives fractional uptake changes, no dose series.

## Finding

**No retrieved dataset provides a striatal, astrocyte-specific, ambient-compartment, concentration-resolved uptake curve with an absolute concentration axis.** The closest to a true Vmax/Km concentration curve is Schlag 1998 (cortical culture, fold-only in the abstract). The closest in region is Dvorzhak/Thomas (striatal, but single-point and wrong compartment/timescale). See `candidate_dataset_comparison.csv` for the ranking and `calibration_recommendation.md` for the consequence.

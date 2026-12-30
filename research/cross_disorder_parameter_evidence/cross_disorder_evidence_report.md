# Cross-disorder parameter evidence report

**Status: research only.** No engine equation, Reference, profile, slider, UI or experiment file was changed. No profile value was changed. Nothing was committed or pushed. All files are in `research/cross_disorder_parameter_evidence/`. This stage synthesizes the verified evidence from the earlier research folders into a disorder-by-parameter classification; it did not repeat the literature search or dataset extraction.

## Method

For each of the 17 adjustable parameters and each of the four disorders (68 cells), I assigned one class:
- **A** direct quantitative support (human measurement of the same process + a defensible conversion),
- **B** quantitative indirect support (relevant measurement + a validated mapping/assumption),
- **C** directional evidence only,
- **D** contradictory or heterogeneous evidence,
- **E** no adequate evidence.

A cell earns A or B only if the measured **process** equals the model's process and the **units** are compatible. Numerical existence alone is not enough. The parameter roles, identifiability and confounds are carried from the dimensional and identifiability audits (`parameter_conversion_and_identifiability.csv`); the numeric findings are in `quantitative_measurement_inventory.csv`; the full grid is `disorder_parameter_evidence_matrix.csv`.

## Headline result

Across all 68 disorder-parameter cells: **0 class A, 0 class B, 6 class C, 4 class D, 58 class E.**

No disorder-parameter pairing reaches direct or indirect quantitative support. Six are directional-only, four are actively contradictory, and the large majority have no adequate evidence.

| Disorder | C (directional) | D (contradictory) | Everything else |
|---|---|---|---|
| MDD | V_G (reduce), k_Cy (cytokine up) | k_off | E |
| Schizophrenia | s_M (subgroup) | V_G, k_Cy | E |
| BD | s_M (subgroup), eta1, kappa1 | k_Cy | E |
| ADHD | none | none | all E |

## Why the strongest-looking cases still fall short

- **MDD V_G (C).** Expression is reduced (Choudary 2005 mRNA fold 0.65-0.85; Blacker 2019 review), a direction. But expression is not functional uptake, the data are cortical not striatal, the fold is rma-compressed, and bulk MRS Glx is *lower* (Arnone 2015) while the model's V_G reduction *raises* extracellular glutamate - an opposite sign. No magnitude, and the sign is not even clean. Directional at best.
- **Schizophrenia V_G (D).** The one *functional* uptake measurement is null (O'Donovan 2024, F(1,16)=0.014, P=0.907, n=10/group), mRNA is down in some ACC layers (Katsel 2011), and the pooled astrocyte profile is *up* (Toker 2018). The direction is genuinely contradictory.
- **MDD k_Cy (C), schizophrenia/BD k_Cy (D).** Cytokine *levels* differ (Enache 2019 SMDs; Haarman focal PET), but a level is not the feedback gain k_Cy, and the cytokine production/clearance constants q_M, k_C are frozen, so a level cannot identify the gain. In schizophrenia the TSPO direction itself disagrees across syntheses (Holmes +88% medicated vs Plaven-Sigray lower). Postmortem MDD/BD microglia are not activated (Snijders 2020; Sneeboer 2019), conflicting with the PET signal.
- **BD/schizophrenia s_M (C).** A single high-inflammation subgroup shows opposite transcript directions (Mendez-Victoriano 2026: BD down, SCZ up). A transcript is not a sensing capacity, and a subgroup is not the diagnosis.
- **BD eta1/kappa1 (C).** "Impaired plasticity" is qualitative (Machado-Vieira 2013), with no rate or gain in model units.
- **ADHD (all E).** No human quantitative glial measurement exists; the dopamine findings (Fusar-Poli 2012; Volkow 2009) map to no adjustable parameter.

## Why no cell reaches A or B (the structural barriers)

From the earlier audits, carried here:
- **Unit/scale gap:** V_G and K_G need a physical reference concentration Gref (G0 = 1 is defined, not measured) and a model-time mapping; neither exists.
- **Process mismatch:** cytokine/TSPO levels are not rate constants (k_Cy, k_off); microglial markers are not the abstract reactivity Mr; MRS Glx is not extracellular clearance; dopamine PET is not a plasticity rate. The task's forbidden conversions are exactly the ones that would be needed.
- **Confounding and degeneracy:** V_G with K_G and with U (product V_G*U); eta2 with lambda2 (exact); r7 with k_X7 (local); k_Cy with k_off; k_E with frozen k_T. Even a perfect single measurement would not isolate most parameters.
- **Frozen constants:** the dopamine coupling and cytokine kinetics the disorder evidence actually bears on are frozen, so that evidence has no adjustable target.

## Computational models

No published model supplies a transferable disorder-specific value (`computational_model_parameter_inventory.csv`): Flanagan (transporter cycle, incompatible structure), Vaughan (TBI M1/M2 cytokines, different states), Gurney (plasticity form only), Antal (metabolism, mM/min units), Dvorzhak (Huntington, relative clearance only). Names overlap; processes and units do not.

## Bottom line

The strongest evidence (MDD V_G direction; the subgroup s_M findings) is directional only and partly contradicted. **No disorder-parameter pairing supports a defensible numerical change.** Consequences for the profiles are in `disorder_profile_recommendations.md`, gaps in `remaining_evidence_gaps.md`, and the overall recommendation in `final_scientific_recommendation.md`.

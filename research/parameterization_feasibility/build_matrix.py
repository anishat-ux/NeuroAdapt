"""Builds parameterization_matrix.csv from hand-written assessments (below) and checks the numeric columns against the live
app (Reference values, slider bounds, slider scale) and the saved analysis CSVs. Read-only with respect to the project.
Every row cites evidence ids from research/evidence_audit/evidence_table.csv (G, C, P, M, D rows) and the original registry
(evidence/registry.csv, E rows), and analysis files in research/threshold_identifiability/. No value here is a proposed
parameter value."""
from __future__ import annotations
import csv
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from app.core import controls as C, display_names as DN  # noqa: E402

COLS = ["parameter", "slider_label", "model_group", "reference_value", "slider_min", "slider_max", "slider_scale", "registry_tier_valueclass_litconstrain",
        "mechanism_in_model", "relevant_disorders", "what_the_literature_supports", "direction_of_evidence", "evidence_quality_and_limitations",
        "affects_simulation", "outputs_affected", "class_boundaries_inside_slider_range", "independently_identifiable", "confounded_with",
        "defensible_numerical_range_now", "recommendation", "use_of_slider_in_exploratory_runs", "evidence_ids", "analysis_sources"]
ORDER = ("V_G", "K_G", "phi_Ca", "tau_Ca", "a_N", "k_E", "k_Ad", "r7", "s_M", "k_X7", "k_Cy", "k_off", "eta1", "eta2", "kappa1", "lambda2")
NO_RANGE = "No. No source supplies a value or a conversion to this model parameter."
A = "research/evidence_audit/evidence_table.csv"
T = "research/threshold_identifiability/"
R = {
 "V_G": dict(mech="Scale of maximal astrocytic glutamate uptake: uptake flux = V_G x U x G / (K_G + G) (equation E2, with capacity state U).",
   dis="MDD (weak direction); schizophrenia (contested); bipolar (few data); ADHD (none)",
   lit="Postmortem astrocyte-marker studies in MDD: 13 of 26 decreased, 2 increased, 11 no difference (Enache 2019). EAAT2 expression usually lower in depression (Blacker 2019, 40 studies). Schizophrenia: lower EAAT2 transcript in deep anterior cingulate (Katsel 2011); lower thalamic EAAT1/2 protein with neuronal compensation (McCullumsmith 2015); NO change in EAAT2 protein or in glutamate uptake in DLPFC (O'Donovan 2024, n=10/group); raised cortical astrocyte expression profile in pooled data (Toker 2018). Mouse stress mechanism (Fan 2023).",
   direc="MDD: mixed, leaning decrease (expression, not function). Schizophrenia: contested. Bipolar: unknown. ADHD: none.",
   qual="All findings measure expression or a transcript, not uptake. One functional assay exists and is null. Regions are frontolimbic cortex and thalamus, not striatum. The sources form a connected citation cluster. Only abstracts were read for 57 sources; no full paper. A step from expression fold-change to V_G needs three unestablished assumptions (audit section 9.2).",
   sim="Yes, substantial. Changes class at -7.9% (55.265); no stable resting state at or below about 37.3.",
   out="All 15 scalar outputs with local log-sensitivity above 0.01 (peak stress, glutamate, recovery, W1/W2, cytokine, reserve, ...); informing states spread over W1, R, U, Cy.",
   bnd="37.3243 (invalid -> persistent); 55.2649 (persistent -> recovered). 9 of 42 slider positions invalid, 9 persistent, 24 recovered.",
   ident="Locally visible, but mostly through a combination with K_G (unique information 0.068).",
   conf="K_G (cosine -0.994; boundary V* = 45.4 + 19.7 K_G, approximately linear, validated on 27 new points). Also shifts with k_Ad (+11% at x2), k_off (+12.7% at x0.5), k_Cy.",
   rec="Direction-only candidate", use="Yes, but always report which side of the boundary the run is on and vary V_G and K_G together.",
   ids="G01 G02 G06 G07 G08 G09 G10 G11; registry E01 E02 E03 E04", src=f"{A}; {T}threshold_boundaries.csv; {T}final_validation_vgkg.csv"),
 "K_G": dict(mech="Half-saturation of astrocytic glutamate uptake, normalized to baseline extracellular glutamate (not a concentration).",
   dis="None identified (all four disorders: no data)", lit="No study in either review measures a transporter half-saturation (Km) or equivalent in any disorder (G12).",
   direc="Unknown.", qual="Evidence gap, not a negative finding. The registry marks literature as only partly able to constrain it ('P').",
   sim="Yes, substantial. Changes class at +49% (0.7467); no invalid values in range.", out="14 scalar outputs (all except W2 end deviation).",
   bnd="0.746716 (recovered -> persistent). 14 of 42 slider positions recovered, 28 persistent.",
   ident="Locally visible, only jointly with V_G (unique information 0.075).", conf="V_G (cosine -0.994).", rec="Keep at Reference",
   use="Yes, jointly with V_G only.", ids="G12; registry E01", src=f"{A}; {T}threshold_boundaries.csv; {T}final_validation_vgkg.csv"),
 "phi_Ca": dict(mech="Gain of astrocytic calcium response to dopamine (equation E3). Astrocytic calcium is observational in the current configuration (rho_A = off).",
   dis="None established (MDD-like mouse, weak)", lit="Dopamine raises astrocyte calcium in mouse nucleus accumbens (Corkrum 2020) but is adrenergic-mediated in mouse prefrontal cortex (Pittolo 2022); calcium-deficient mice show depression-like behaviour (Liu 2022, mouse); reducing accumbens astrocyte calcium raised self-administration in rats (VanRyzin 2025, preprint). No human calcium measurement in any of the four disorders (C07).",
   direc="Unknown in humans; mouse findings point both ways by region and paradigm.", qual="Healthy-animal mechanism, two preprints, no human disease data. Biologically relevant, but the model has no downstream route from calcium while rho_A is off.",
   sim="Own output only. Exactly zero effect on stress, glutamate, recovery time, W1, reactivity and N1.", out="Peak astrocytic calcium only (1 of 16).",
   bnd="none found (all 42 positions recovered)", ident="Yes (unique information 0.94; acts only through Ca).", conf="None.", rec="Investigate further",
   use="Yes, harmless; shows only the calcium trace.", ids="C01 C02 C03 C04 C05 C06 C07; registry E05 E06 E07", src=f"{A}; {T}identifiability_results.csv"),
 "tau_Ca": dict(mech="Time constant of the astrocytic calcium response (equation E3).", dis="None established",
   lit="Dorsal-striatal astrocyte calcium responses accommodate with repeated dopamine-neuron stimulation (Lazaridis 2024, preprint, mouse). No human measurement.",
   direc="Unknown.", qual="One preprint in healthy mice. Same model limitation as phi_Ca.", sim="Own output only; effect on peak calcium is moderate at +-50%.",
   out="Peak astrocytic calcium only.", bnd="none found", ident="Yes (unique information 0.99), but weakest sensitivity of the identifiable group (norm 0.29).",
   conf="None.", rec="Investigate further", use="Yes, harmless.", ids="C03 C07; registry E05 E06", src=f"{A}; {T}identifiability_results.csv"),
 "a_N": dict(mech="Activity-dependent nucleotide (ATP/ADP) release (equation E4).", dis="None established",
   lit="Nothing in either review measures activity-dependent nucleotide release in any disorder (P04). Neuronal ATP release is a general mechanism (registry E08, recalled, not verified).",
   direc="Unknown.", qual="Evidence gap.", sim="Yes, moderate (changes by under 25% at +-50%).", out="12 scalar outputs.", bnd="none found",
   ident="Partly (unique information 0.165).", conf="k_Ad (cosine -0.79; separable).", rec="Keep at Reference", use="Yes.", ids="P04; registry E08", src=f"{A}; {T}identifiability_results.csv"),
 "k_E": dict(mech="Ectonucleotidase conversion of nucleotides to adenosine (equation E4).", dis="None established",
   lit="No measurement of ectonucleotidase activity in any disorder (P04). Microglia and others convert ATP to adenosine (registry E11, recalled).", direc="Unknown.",
   qual="Evidence gap.", sim="Yes, moderate at +-20%, substantial at +-50%.", out="14 scalar outputs.", bnd="none found",
   ident="No, not separately from s_M (unique information 0.0075).", conf="s_M (cosine 0.99997; a x0.8 change in k_E is offset by s_M x0.565 to 99%).",
   rec="Keep at Reference", use="Yes, but k_E and s_M should be treated as one combined effect.", ids="P04; registry E11", src=f"{A}; {T}identifiability_results.csv"),
 "k_Ad": dict(mech="Adenosine clearance rate (equation E5).", dis="None established; animal purinergic work in ADHD, MDD, schizophrenia (weak)",
   lit="No human measurement of adenosine clearance in any disorder (P04). Animal studies implicate P2X7 and A2A receptors in depression, OCD and ADHD (Illes 2023; Krugel 2015, reviews).",
   direc="Unknown.", qual="Evidence gap plus animal-only review-level assertions. The registry marks this as partly constrainable by general literature on nucleoside transporter kinetics; that search has not been done.",
   sim="Yes, substantial. Changes class at +72% (20.649).", out="14 scalar outputs; adenosine state carries 79% of its sensitivity.",
   bnd="20.6491 (recovered -> persistent). 36 recovered, 6 persistent slider positions.", ident="Yes, moderately (unique information 0.139).",
   conf="a_N (cosine -0.79). Shifts the V_G boundary by -8.6% (x0.5) to +11% (x2).", rec="Investigate further",
   use="Yes, with the boundary reported.", ids="P02 P04; registry E15", src=f"{A}; {T}threshold_boundaries.csv; {T}parameter_interactions.csv"),
 "r7": dict(mech="Normalized threshold ratio of the P2X7-type pathway: K_7 = r7 x K_12. Not an affinity and not a concentration.", dis="None established",
   lit="P2X7 involvement in mood and psychotic disorders is proposed from animal and cell studies (Tang 2022; Illes 2023; reviews). No human quantity maps to r7.",
   direc="Unknown (overactivity hypothesised).", qual="Weak, indirect. The parameter is normalized and uncalibrated, so no concentration or affinity measurement can be converted into it.",
   sim="Negligible near the Reference (no output above 1% at +-50%). At low values the model changes class.", out="None above 1% near Reference.",
   bnd="3.00589 (invalid -> persistent); 10.1302 (persistent -> recovered; -96.6% from Reference). 7 persistent, 1 invalid slider positions.",
   ident="No (unique information 4.7e-5).", conf="k_X7 (cosine -0.999999; local first-order collinearity because K_7 >> nucleotide level at r7 = 300; not a structural identity).",
   rec="Keep at Reference", use="Low values cross class boundaries; not informative near Reference.", ids="P01 P02 P04; registry E10", src=f"{A}; {T}identifiability_results.csv; research/threshold_identifiability/final_validation_report.md"),
 "s_M": dict(mech="Microglial nucleotide-sensing capacity (P2Y12-type); boosts nucleotide-to-adenosine conversion in the model.", dis="Bipolar (high-inflammation subgroup, very weak); schizophrenia subgroup (opposite sign)",
   lit="Midbrain mRNA in a high-inflammation bipolar subgroup showed lower P2RY12 and CX3CR1; a high-inflammation schizophrenia subgroup showed higher activation transcripts (Mendez-Victoriano 2026). Bipolar postmortem microglia are otherwise not immune-activated (Sneeboer 2019; Harrison 2018).",
   direc="Decrease in a bipolar subgroup only; not a diagnosis-level direction.", qual="One mRNA study, midbrain, subgroup-defined. A transcript is not a sensing capacity.",
   sim="Yes, moderate (changes by under 25% at +-50%).", out="14 scalar outputs.", bnd="none found", ident="No, not separately from k_E (unique information 0.0075).",
   conf="k_E (cosine 0.99997).", rec="Direction-only candidate", use="Yes, with k_E.", ids="M04 M06 M08; registry E09 E24", src=f"{A}; {T}identifiability_results.csv"),
 "k_X7": dict(mech="Gain of P2X7-type drive to microglial reactivity (equation E6).", dis="None established",
   lit="Postmortem MDD and bipolar microglia are not immune-activated (Snijders 2020; Sneeboer 2019); P2X7 involvement is proposed from animal and cell work (Tang 2022). No human measurement of the drive (M10).",
   direc="Unknown.", qual="Weak and indirect.", sim="Negligible near Reference.", out="None above 1%.", bnd="none found", ident="No (unique information 4.7e-5).",
   conf="r7 (cosine -0.999999; log-sensitivity of r7 is -2 times that of k_X7 at Reference).", rec="Keep at Reference", use="Not informative near Reference.",
   ids="M02 M04 M10 P01 P02; registry E10", src=f"{A}; {T}identifiability_results.csv; research/threshold_identifiability/final_validation_report.md"),
 "k_Cy": dict(mech="Gain of cytokine feedback onto microglial reactivity (equation E6).", dis="MDD (group-level cytokine level up; conflicting); bipolar and schizophrenia (heterogeneous)",
   lit="MDD: CSF IL-6 (SMD 0.37) and TNF-alpha (SMD 0.58) higher; TSPO-PET higher in anterior cingulate (SMD 0.78) and temporal cortex (SMD 0.52) (Enache 2019). Postmortem MDD microglia are homeostatic, not activated (Snijders 2020). Neuroinflammation applies to a subset (up to 27%) (Hassamal 2023). Schizophrenia: TSPO +4% in antipsychotic-free (n=8), +88% in medicated (n=8). Microglial changes track subgroups better than diagnoses (Nussbaumer 2026).",
   direc="MDD: cytokine level up at group level, contradicted postmortem. Others: unchanged, mixed or unknown.", qual="Strong for the CSF/PET finding, indirect for the parameter: a cytokine level cannot identify which rate constant changed, because the cytokine production and clearance constants (q_M, k_C) are frozen.",
   sim="Yes, moderate. Class boundaries inside the slider range.", out="13 scalar outputs.", bnd="0.04744 (recovered -> persistent; +137%); 0.1000015 (persistent -> invalid). 11 recovered, 11 persistent, 20 invalid slider positions.",
   ident="No, not separately from k_off (unique information 0.042).", conf="k_off (cosine -0.9989; k_off x1.06 offsets k_Cy x0.8 to 96%).", rec="Investigate further",
   use="Yes, but half of the slider range is persistent or invalid.", ids="M01 M02 M03 M05 M07 M08 M10; registry E19 E24", src=f"{A}; {T}threshold_boundaries.csv; {T}identifiability_results.csv"),
 "k_off": dict(mech="Decay rate of microglial reactivity (equation E6).", dis="None established",
   lit="No document measures reactivity decay in humans (M10).", direc="Unknown.", qual="Evidence gap.", sim="Yes, substantial. Changes class at -33% (0.0669).",
   out="13 scalar outputs.", bnd="0.0200081 (invalid -> persistent); 0.0668539 (persistent -> recovered). 26 recovered, 14 persistent, 1 invalid slider positions.",
   ident="No, not separately from k_Cy (unique information 0.042).", conf="k_Cy (cosine -0.9989). Shifts the V_G boundary by +12.7% (x0.5) to -10.7% (x2).",
   rec="Keep at Reference", use="Yes, with the boundary reported.", ids="M10", src=f"{A}; {T}threshold_boundaries.csv; {T}parameter_interactions.csv"),
 "eta1": dict(mech="Rate of D1-type synaptic-strength change (equation E9).", dis="Bipolar (qualitative, cellular/molecular)",
   lit="Impaired plasticity and cellular resilience in bipolar disorder at molecular and cellular level; glutamate spillover and immune signalling alter plasticity (Machado-Vieira 2013; Wohleb 2016, reviews).",
   direc="Decrease in bipolar, qualitative only.", qual="Review-level, mixed molecular, animal and human evidence; no rate measured.",
   sim="Own outputs: W1 deviations and recovery time. Little effect on stress or glutamate.", out="W1_Dmax, W1_end_dev, recovery time (3 outputs).", bnd="none found",
   ident="Yes, separable from kappa1 (unique information 0.64).", conf="kappa1 (cosine 0.41, separable because the depression term uses the fixed lambda1).",
   rec="Investigate further", use="Yes, shows effects on W1 and recovery time only.", ids="D01 D04; registry E17 E18 E19", src=f"{A}; {T}identifiability_results.csv"),
 "kappa1": dict(mech="Dopamine-gated potentiation gain for D1-type synapses (P1 = kappa1 x e1 x s_DA).", dis="Bipolar (qualitative)", lit="Same as eta1.",
   direc="Decrease in bipolar, qualitative only.", qual="Same as eta1.", sim="Own outputs: W1 deviations and recovery time.", out="W1_Dmax, W1_end_dev, recovery time (3 outputs).",
   bnd="none found", ident="Yes (unique information 0.68).", conf="eta1 (cosine 0.41; separable).", rec="Investigate further", use="Yes.", ids="D01 D04; registry E17", src=f"{A}; {T}identifiability_results.csv"),
 "eta2": dict(mech="Rate of D2-type synaptic-strength change (equation E10). With psi2 = off, only the product eta2 x lambda2 enters.", dis="None established",
   lit="No evidence maps to D2-type plasticity parameters (D01 is qualitative and pooled).", direc="Unknown.", qual="Evidence gap.",
   sim="Own output only: W2 maximum deviation.", out="W2_Dmax only.", bnd="none found", ident="No. Exactly interchangeable with lambda2 through the product (trajectory distance 0).",
   conf="lambda2 (structural: eta2 and lambda2 appear only as eta2 x lambda2 in the equations).", rec="Exploratory only",
   use="Only as a product with lambda2; never claim separate values.", ids="D01; registry E18", src=f"{A}; {T}identifiability_results.csv; {T}final_validation_report.md"),
 "lambda2": dict(mech="Dopamine-gated depression gain for D2-type synapses (Q2 = lambda2 x e2 x s_DA).", dis="None established", lit="As eta2.", direc="Unknown.", qual="Evidence gap.",
   sim="Own output only: W2 maximum deviation.", out="W2_Dmax only.", bnd="none found", ident="No (see eta2).", conf="eta2 (structural, exact).", rec="Exploratory only",
   use="Only as a product with eta2.", ids="D01; registry E18", src=f"{A}; {T}identifiability_results.csv; {T}final_validation_report.md"),
}


def main():
    rows = []
    for p in ORDER:
        c = C.BY_PARAM[p]
        d = R[p]
        rows.append({"parameter": p, "slider_label": DN.alias_of(p) or p, "model_group": c.group, "reference_value": c.default,
                     "slider_min": c.bounds[0], "slider_max": c.bounds[1], "slider_scale": c.spec.scale,
                     "registry_tier_valueclass_litconstrain": f"{c.spec.tier}/{c.spec.value_class}/{c.spec.lit_could_constrain}",
                     "mechanism_in_model": d["mech"], "relevant_disorders": d["dis"], "what_the_literature_supports": d["lit"], "direction_of_evidence": d["direc"],
                     "evidence_quality_and_limitations": d["qual"], "affects_simulation": d["sim"], "outputs_affected": d["out"],
                     "class_boundaries_inside_slider_range": d["bnd"], "independently_identifiable": d["ident"], "confounded_with": d["conf"],
                     "defensible_numerical_range_now": NO_RANGE, "recommendation": d["rec"], "use_of_slider_in_exploratory_runs": d["use"],
                     "evidence_ids": d["ids"], "analysis_sources": d["src"]})
    rows.append({"parameter": "M_bias", "slider_label": "M_bias", "model_group": "other (Custom Brain only)", "reference_value": 0.0, "slider_min": -1.0, "slider_max": 1.0,
                 "slider_scale": "lin (step 0.05)", "registry_tier_valueclass_litconstrain": "not in the parameter registry (protocol-level input)",
                 "mechanism_in_model": "Abstract circuit bias that scales both tonic cortical drive (u0 = 1 + mu_g M) and cue gain (c_cue (1 + mu_c M)).",
                 "relevant_disorders": "Bipolar (motivating theory only)", "what_the_literature_supports": "Reward-hypersensitivity theories of bipolar disorder motivated a tunable bias (registry E22, recalled, not verified, rated 'challenged'). Dopamine and reward imaging findings (D02, D03) are state-dependent and have no adjustable model counterpart.",
                 "direction_of_evidence": "None for a model value.", "evidence_quality_and_limitations": "M_bias is a mathematical device, not a measured quantity. The existing record warns against treating it as a measured or universal feature.",
                 "affects_simulation": "Yes, substantial. On A-secondary, +0.10 recovers and +0.15 is persistent (critical value about +0.109); +1.00 has no stable resting baseline; -1.00 to -0.05 recover with lower stress.",
                 "outputs_affected": "All (shifts the resting state and the cue response).", "class_boundaries_inside_slider_range": "Between +0.10 and +0.15 (recovered -> persistent); +1.00 invalid. 23 of 41 positions recovered, 17 persistent, 1 invalid (mbias_scan.csv).",
                 "independently_identifiable": "Not assessed in the identifiability analysis (it is not one of the 16 model parameters).", "confounded_with": "Not assessed.",
                 "defensible_numerical_range_now": NO_RANGE, "recommendation": "Keep at Reference", "use_of_slider_in_exploratory_runs": "Custom Brain only; not tied to any diagnosis.",
                 "evidence_ids": "D02 D03; registry E22", "analysis_sources": "research/parameterization_feasibility/mbias_scan.csv; experiments/mbias_magnitude_report.md; docs/decisions_log.md"})
    with (HERE / "parameterization_matrix.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()

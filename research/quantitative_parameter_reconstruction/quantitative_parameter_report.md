# NeuroAdapt quantitative parameter reconstruction

**Status: research and analysis only.** No equation, engine file, Reference value, profile, slider bound, experiment store or UI was changed. Everything is in `research/quantitative_parameter_reconstruction/`. Nothing was committed or pushed.

This stage went past "insufficient human evidence". It searched experimental neuroscience, animal and cellular measurements, physiology, and published computational models, and asked, for each parameter, whether a number can be measured, converted, calibrated, or only explored. The honest result is that the model's parameters are mostly in normalized units on an hours timescale that the measured quantities do not share, so most numbers cannot transfer even when a good measurement exists. Details below, with every value traced to a source or a calculation.

## 1. The model as the source of truth (parameter-to-equation map)

Read from `src/neuroadapt_model/equations.py` (E1-E12), `algebra.py`, `baseline.py`, `params.py`, `registry.py` and `configs/reference.yaml`. The app files named in the task (`app/core/architecture.py`, `equation_terms.py`, `mechanisms.py`) describe the same engine for the UI; the engine is the authority.

| Param | Equation | Exact role in the math | Units (registry) | Direct effect | Independently identifiable? |
|---|---|---|---|---|---|
| V_G | E2 | numerator of the saturable uptake `V_G*U*G/(K_G+G)` | 1/h | extracellular glutamate G, then stress/recovery | coupled to K_G |
| K_G | E2 | half-saturation of that term, in units of baseline G | - (normalized) | G | coupled to V_G |
| phi_Ca | E3 | gain of the calcium drive `dCa=(-Ca+phi_Ca*(...))/tau_Ca` | - | Ca only (no downstream route at rho_A=off) | yes |
| tau_Ca | E3 | relaxation time constant of Ca | h | Ca only | yes |
| a_N | E4 | weight of activity-dependent nucleotide release `a_N*Nbar` | 1/h | nucleotide pool Nu | partly (with k_Ad) |
| k_E | E4 | ecto-nucleotidase conversion `k_E*(1+eps_M*Mp)*Nu` | 1/h | Nu, adenosine Ad | not apart from s_M |
| k_Ad | E5 | adenosine clearance `-k_Ad*Ad` | 1/h | Ad | moderately |
| r7 | E6 via K_7=r7*K_12 | normalized P2X7 threshold ratio (K_7 is not a concentration) | - | microglial reactivity Mr (negligibly at Reference) | not apart from k_X7 (local) |
| s_M | algebra (Mp) | microglial sensing capacity `Mp=s_M*y12*(1-nu*Mr)` | - | nucleotide conversion, Mr | not apart from k_E |
| k_X7 | E6 | P2X7 drive to reactivity `k_X7*x7` | 1/h | Mr (negligibly at Reference) | not apart from r7 (local) |
| k_Cy | E6 | cytokine feedback drive to reactivity `k_Cy*c_hat` | 1/h | Mr, cytokine Cy | not apart from k_off |
| k_off | E6 | reactivity decay `-k_off*Mr` | 1/h | Mr, Cy | not apart from k_Cy |
| eta1 | E9 | D1 plasticity rate (scales the whole W1 term) | 1/h | W1 and recovery time | yes |
| eta2 | E10 | D2 plasticity rate | 1/h | W2 only | only product eta2*lambda2 |
| kappa1 | E9 via P1 | D1 potentiation gain `P1=kappa1*e1*s_DA` | - | W1 and recovery time | yes |
| lambda2 | E10 via Q2 | D2 depression gain `Q2=lambda2*e2*s_DA` | - | W2 only | only product eta2*lambda2 |
| M_bias | algebra (u) | abstract bias scaling tonic drive and cue gain | - | everything (shifts the resting state) | not in the 16-parameter identifiability analysis |

States are not parameters. G, Ca, Ad, Nu, Cy, Mr are dynamical variables; V_G, k_Ad, k_Cy, etc. are the constants that govern them. A measured glutamate or cytokine *level* is a state value, not a parameter value, and the two are mapped separately below.

Two unit facts decide most of the outcome:
- The engine is **normalized**: G0 = Nu0 = Ad0 = U0 = W0 = 1 at the Reference baseline, and K_G, K_12, r7 are expressed relative to those baselines. They are not concentrations.
- The engine runs on an **hours** timescale (the primary protocol spans about 18 days of model time). Measured glutamate clearance, nucleotide conversion and calcium transients are sub-second to tens of seconds. A rate measured in ms or s cannot be written into a 1/h lumped parameter without a model of the intervening averaging, which does not exist here.

## 2. Evidence gathered (databases)

- `experimental_measurements.csv`: 16 mechanism measurements (M01-M16) plus 20 disorder rows (D-*). Each row records the quantity, value, units, variability, n, species, region, method, groups, whether it is direct or a proxy, whether it maps to model units, limitations, citation and verification level.
- `computational_model_parameters.csv`: 8 published models (C01-C08), their equations, values, structural match, scaling, and whether a conversion is possible (none was).
- `source_verification.csv`: 43 sources with DOI, type, primary/secondary, full-text access, and whether the number was independently checked.

Reading depth (be explicit): I read the **full text** of 7 sources closely enough to extract or confirm the number (Thomas 2009, Diez 2017, Choudary 2005, O'Donovan 2024, Sekar 2016, and selected text of Shen 2008, Flanagan 2018, Vaughan 2018, Antal 2026, Gachet 2012). I confirmed Howes d=0.79 against two publisher pages. Every other source is **abstract-level**. A DOI that resolves confirms the paper exists; it does not confirm the finding.

## 3. Mechanism-level measurements and why most numbers do not transfer

**Astrocytic glutamate uptake (V_G, K_G).**
- Measured: cloned human EAAT Km 18-97 microM (Arriza 1994); astrocyte transporter cycling 11.6 ms at 36C (Bergles Jahr 1998); ambient extracellular glutamate ~25 nM by sensing, up to ~4 microM by other methods (Herman Jahr 2007); GLT-1 knockout raises residual glutamate and causes seizures (Tanaka 1997).
- In-vivo striatal clearance (the closest to the model's compartment): resting glutamate ~1.5 microM, uptake rate ~7.4 microM/s, T80 ~3.2 s in mouse striatum (Thomas 2009).
- Why no V_G number: E2's `V_G*U*G/(K_G+G)` uses G normalized to the baseline ambient level, not an absolute cleft concentration, and acts on a minutes-to-hours ambient pool (E25 in the engine's own registry says G is not synaptic-cleft glutamate). The Michaelis-Menten **form** is well supported; the **number** is not transferable. The most we have is that the Reference's qualitative behaviour (saturable uptake, a clearance timescale) is physiologically shaped. **Category 5** for the value, Category 3 for the form.

**Astrocytic calcium (phi_Ca, tau_Ca).** Astrocyte Ca2+ responds to dopamine in the accumbens (Corkrum 2020) and shows diverse fluctuations in processes (Srinivasan 2015), on a seconds timescale. The model's tau_Ca range (0.02-0.5 h = 1.2-30 min) is slower; 0.05 h = 3 min. This is an order-of-magnitude, direction-level anchor at best (**Category 3 for tau_Ca order, Category 5 for phi_Ca**), and in the frozen configuration Ca has no downstream effect (rho_A off), so neither parameter changes any outcome.

**Purinergic conversion and clearance (k_E, k_Ad).** ATP converts to adenosine with T1/2 ~200 ms (Dunwiddie 1997); evoked striatal adenosine clears in ~15 s (Cechova 2008); extracellular adenosine half-life is "of the order of seconds" (review statement, not independently verified here). All say conversion and clearance are fast, which supports *large* k_E and k_Ad in direction, but the measured sub-second-to-seconds kinetics cannot be written into the engine's 6/h and 12/h lumped ambient rates. **Category 3 (direction/order), not a value.**

**Purinergic receptor thresholds (r7, k_X7, s_M).** P2X7 is a low-affinity ATP receptor (high EC50, species-dependent; Donnelly-Roberts 2009); P2Y12 is high-affinity (platelet Kd 3.3 nM; Gachet 2012) and is required for microglial chemotaxis (Haynes 2006). The affinity contrast supports r7 = K_7/K_12 >> 1 in *direction* (a high P2X7 threshold relative to P2Y12), which matches the Reference r7 = 300 as a regime choice. But r7 is explicitly normalized and uncalibrated (engine registry E10, baseline.py note), so no receptor affinity converts into it. **Category 3 (direction) for r7; Category 5 for k_X7, s_M.**

**Microglia and cytokines (k_Cy, k_off).** ATP drives microglial responses within minutes (Davalos 2005). No study measures a reactivity decay rate or a cytokine-feedback gain in human brain. Vaughan 2018 is a full microglia-cytokine ODE model with a parameter table, but it separates M1/M2 phenotypes and four named cytokines and is calibrated to traumatic brain injury; its decay rates cannot map onto the single lumped Mr and Cy. **Category 5.**

**Striatal plasticity (eta1, eta2, kappa1, lambda2).** The three-factor, dopamine-gated, bidirectional D1/D2 rule in E9/E10 is well supported: D1-MSN LTP with coincident dopamine and D2-MSN LTD (Shen 2008), dopamine-dependent corticostriatal STDP with a -30/+10 ms timing window (Pawlak 2008), and a 0.3-2 s dopamine reinforcement window (Yagishita 2014). These support the **structure** (which term potentiates, which depresses, the dopamine gate) but give no rate constant or gain in model units. **Category 3 (form) for eta1/kappa1; Category 5 for eta2/lambda2**, which in any case enter only as the product eta2*lambda2 while psi2 is off.

## 4. Published computational models

None supplied a directly transferable value (`computational_model_parameters.csv`). The closest in structure:
- Flanagan 2018 (astrocytic glutamate) uses an explicit transporter cycle, not one Michaelis-Menten term, so its parameters do not map onto V_G/K_G.
- Vaughan 2018 (neuroinflammation) has the right kind of ODEs but a different state partition and disease.
- Gurney 2015 and the Shen 2008 data support the plasticity rule's form.
- Antal 2026 shows the usual unit conventions (mM, per-minute) that differ from NeuroAdapt's normalized, hours scale, which is exactly the mismatch that blocks transfer.

The general lesson: a published parameter with the same name (for example a glutamate Vmax) is **not** NeuroAdapt's V_G, because the equations, units, normalization and timescale differ. I did not copy any published number into a model parameter.

## 5. Reference baseline

See `reference_calibration_assessment.md`. In short: every Reference value is labelled class X (exploratory placeholder) in the registry; the configuration is mathematically self-consistent (the baseline calibration in `baseline.py` imposes G0=Nu0=Ad0=U0=W0=1, N1_0=N2_0=0.2 and solves the one coupled pair Mr0-Cy0), but mathematical consistency is not biological realism. A few values are defensible in **order of magnitude or direction** (tau_Ca minutes; r7 >> 1; fast k_E, k_Ad); none is a measured value.

## 6. Disorder-specific evidence

See `disorder_quantitative_evidence.md` for the full numbers. Summary of what is quantitative and what it can carry:
- **MDD:** cortical SLC1A2/SLC1A3 mRNA fold changes 0.65-0.85 (Choudary 2005) and a 40-study review of decreased EAAT2 expression (Blacker 2019) give a **direction** (reduce astrocytic uptake) but not a V_G magnitude; CSF IL-6/TNF SMDs 0.37/0.58 and TSPO SMD 0.52-0.78 (Enache 2019) are cytokine/PET **levels**, not rate constants. Bulk MRS Glx is lower (Arnone 2015), the opposite sign to the model's V_G-reduction effect on extracellular glutamate, so MRS cannot support a V_G reduction.
- **Schizophrenia:** layer-specific EAAT2 mRNA and thalamic protein reductions (Katsel 2011; McCullumsmith 2015) versus a **null functional uptake** measurement in DLPFC (O'Donovan 2024, ANCOVA F(1,16)=0.014, P=0.907, n=10/group) versus an increased pooled astrocyte profile (Toker 2018). The direction is contested; C4A (Sekar 2016) and presynaptic dopamine d=0.79 (Howes 2012) have no adjustable model counterpart.
- **BD:** microglia not activated postmortem (Sneeboer 2019); a focal TSPO increase (Haarman 2014); a subgroup transcript decrease in s_M-related receptors (Mendez-Victoriano 2026). Neither a direction nor a magnitude at diagnosis level.
- **ADHD:** only dopamine-imaging (DAT/D2-D3, Fusar-Poli 2012; Volkow 2009), which maps to no adjustable parameter, and in-vitro/genetic astrocyte claims (Dury 2025). No glial number.

## 7. Integration with the previous NeuroAdapt analyses

Every proposed range was checked against the threshold and identifiability work (`research/threshold_identifiability/`). Consequences recorded in `proposed_parameter_values.csv`:
- V_G has a persistent/recovered boundary at 55.2649 (-7.9%) and no stable baseline below ~37.3; K_G flips at 0.7467 (+49%). A literature-sized V_G change would cross the boundary, and which side it lands on would be set by the assumed magnitude, not by biology.
- V_G and K_G act nearly through one combination (V* ~= 45.4 + 19.7 K_G), so a V_G value cannot be read independently of K_G.
- eta2 and lambda2 are exactly interchangeable (product only). r7 and k_X7 are locally near-degenerate at the Reference and nearly silent there.
- k_Ad, k_off, k_Cy also cross boundaries inside their slider ranges.
- A strong effect on the graphs (V_G, K_G, k_Ad, k_off, M_bias) is not evidence about the biological value; these are exactly the parameters with no measured counterpart.

## 8. Direct answers to the final questions

1. **Direct experimental numerical support (Category 1): none.** No measurement is in the model's units for the quantity the parameter represents.
2. **Mathematically converted (Category 2): none.** Every candidate conversion fails on normalization (V_G, K_G, r7) or timescale (k_E, k_Ad, tau_Ca).
3. **Constrained by published models (Category 3, form/order only):** the Michaelis-Menten form of V_G/K_G; the three-factor plasticity form of eta1/kappa1 (and eta2/lambda2); the order of tau_Ca (minutes); the direction r7 >> 1; the direction that k_E, k_Ad are fast. No model supplies a transferable value.
4. **Reference values reasonably supported (in order or direction):** tau_Ca (minutes), r7 (>> 1 regime), and the *forms* of E2, E9, E10. "Reasonably supported" means the order or direction is physiologically plausible, not that the number is measured.
5. **Reference values that may need eventual recalibration:** V_G and K_G (their joint position relative to the boundary should be a deliberate choice), k_Ad and k_off (high leverage, no anchor), and the whole timescale question (the engine's hours vs. measured seconds).
6. **Quantitative disorder-specific evidence:** only proxies (expression fold changes, SMDs, PET levels, effect sizes). No disorder has a quantitative value for any adjustable parameter.
7. **BD defensible range:** none; keep at Reference. Record only a subgroup s_M direction as a hypothesis.
8. **MDD defensible range:** none numerically; a weak direction (reduce V_G) that should not be turned into a number given the boundary and the sign conflict with MRS.
9. **Schizophrenia defensible range:** none; the direction is contested and the one functional measurement is null.
10. **ADHD defensible range:** none; no glial number exists.
11. **Remain exploratory (Category 5):** V_G, K_G, phi_Ca, a_N, s_M, k_X7, k_Cy, k_off, eta2, lambda2, M_bias (value), plus eta1, kappa1, tau_Ca, k_E, k_Ad, r7 as direction/form only.
12. **Identifiability limits on interpretation:** eta2/lambda2 (exact), V_G/K_G, k_E/s_M, k_Cy/k_off (strong), r7/k_X7 (local) cannot be separated, so even a perfect measurement of one member would not pin the model value without the other.
13. **Next calibration/validation experiment:** see section 9 and `reference_calibration_assessment.md` - calibrate the model's *timescale* first (does one model hour correspond to a defensible physiological interval?), because that single choice governs whether any rate (k_E, k_Ad, k_off) can ever be anchored.

## 9. Recommended numerical parameterization strategy for the five profiles

1. **Reference:** keep every value. Treat it as a normal/baseline *model* condition, not a measured brain. Before any future recalibration, settle the timescale mapping (section 8.13), because it determines the meaning of every 1/h parameter.
2. **BD, MDD, schizophrenia, ADHD:** keep all values at Reference now. The evidence supports at most a direction for V_G (MDD; contested in schizophrenia) and a subgroup direction for s_M (BD). None supports a number. It is acceptable and correct for the four profiles to be identical until evidence justifies a difference.
3. **If exploration is wanted later:** do it in a separate, clearly labelled exploratory set (Custom Brain), not in the primary profiles; vary V_G and K_G together and report the boundary side; treat eta2*lambda2, k_E/s_M, k_Cy/k_off as single combined effects; never present an exploratory number as a measured disorder value.
4. **Before assigning any number:** obtain (a) a functional, striatal uptake measurement in the disorder, (b) a defensible expression-to-capacity bridge, and (c) a timescale mapping. These are the three gaps that currently make every value exploratory (`unresolved_parameter_gaps.md`).

All numbers in the deliverables are traceable to a source row in the CSVs or to a stated calculation. No parameter value, biological range or disorder multiplier was invented.

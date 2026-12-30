# Biological-transferability revision of the conversion audit

**Status: research only.** No engine equation, Reference value, profile, slider, UI or experiment-store file was changed. Nothing was committed or pushed. This file revises the conclusions of `conversion_audit_report.md` after a closer reading of the primary kinetic sources. It does not delete that report; it corrects two of its claims and tightens the rest.

## 0. What this revision corrects

The dimensional audit was right that `k_Ad` and `tau_Ca` are mathematically clean first-order terms and that a unit conversion (s to h) is arithmetically valid. It then **overstepped** by treating published numbers as if they measured the same process, and in one place stated a biological conclusion ("the Reference adenosine is 20-100x too slow"). On re-examination:

- The adenosine numbers it used are **transient durations** (release plus clearance), not extracellular decay constants. The "20-100x too slow" claim is **retracted** as a biological conclusion.
- For `tau_Ca` and `k_off`, the model's lumped process is **not** the same as the processes the literature measures, so a measured time constant should not be substituted even though the units match.

The corrected position: **mathematical unit convertibility and biological calibration are separate.** Two parameters are unit-convertible; **none** is biologically calibrated, because no measurement of the matching process exists. The four separate axes are tabulated in `revised_parameter_conversion_assessment.csv`.

## 1. Adenosine (`k_Ad`)

Model: E5 is `dAd/dt = a_Ad0 + xi*J_ect - k_Ad*Ad`. The decay term `-k_Ad*Ad` is a clean first-order clearance of the extracellular adenosine pool; its e-folding time is exactly `1/k_Ad` (verified in `tools/decay_test.py`). So the *model* side is a genuine extracellular-decay time constant.

What the cited measurements actually are (`adenosine_kinetics_comparison.csv`):
- **Cechova & Venton 2008** (animal; rat caudate-putamen; FSCV after 1 s substantia-nigra stimulation): adenosine "accumulation was slightly delayed and cleared in about 15 seconds". This is the **duration of a whole evoked transient** - delayed formation (from nucleotide breakdown) followed by clearance - not an exponential e-folding time and not a half-life. The ~15 s contains both formation and removal.
- **Nguyen et al. 2014** (animal; rat caudate and PFC; FSCV): spontaneous adenosine transients have an average **duration** of 2.9 +/- 0.1 s (caudate), concentration 0.17 microM (range 0.04-3.2). Again a transient duration, not a decay constant.
- **Borgus et al. 2021** (animal; mouse): characterizes transient coincidence and receptor regulation, no decay constant.
- **Dunwiddie et al. 1997** (animal; rat hippocampus): ATP-to-adenosine conversion T1/2 ~200 ms. This is adenosine **formation** from nucleotides - the `xi*J_ect` side of E5, the opposite of clearance.
- **Diez et al. 2017** (animal; mouse hippocampus): an adenosine biosensor signal decays with ~175-200 s, but the authors explicitly attribute this to **diffusion of adenosine and its metabolites out of the slice**, not to clearance. It is the only decay-like constant, and it is diffusion-confounded and from hippocampus, not striatum.

Distinguishing the processes the task asks for:
- **Extracellular adenosine uptake** (equilibrative nucleoside transporters): the clearance the model's `k_Ad` represents. No clean fitted constant for it in striatum was found.
- **Intracellular metabolism** (adenosine kinase): removes adenosine after uptake; sets the free intracellular level, not the extracellular decay directly.
- **Formation from nucleotide breakdown** (ecto-5'-nucleotidase): the `xi*J_ect` term; Dunwiddie's 200 ms measures this, not clearance.

**Correction and verdict.** The previous audit converted a ~15 s transient duration into a rate (~240-1200/h) and concluded the Reference `k_Ad = 12/h` is 20-100x too slow. That conversion is **not supported by the source**, because the 15 s is not an e-folding time and mixes formation with clearance. I **retract** the "too slow" biological conclusion. `k_Ad` stays **mathematically convertible but biologically uncalibrated**: if a study reported a fitted first-order extracellular-adenosine clearance constant (controlled application or a decay fit, in striatum), it would convert directly; no such value is in hand. All the available numbers are durations or formation times.

A further caveat applies to every "= N seconds" statement: it assumes **1 model hour = 1 real hour**, which is itself unverified (the time-mapping gap). Even the model-side "300 s" is conditional on that.

## 2. Astrocytic calcium (`tau_Ca`)

Model: E3 is `dCa/dt = (-Ca + phi_Ca*(w_D*hill(d_tilde) + (1-w_D)*hill(g_tilde)))/tau_Ca`. This is a single first-order relaxation of **one lumped calcium variable** toward a dopamine/glutamate drive. `tau_Ca` is its time constant (verified: the relaxation e-fold equals `tau_Ca`).

What the measurements are (`calcium_kinetics_comparison.csv`):
- **Corkrum et al. 2020** (animal; mouse nucleus accumbens): dopamine-evoked astrocyte Ca2+ elevations - the right region and the same drive the model uses - but the abstract reports no fitted single-exponential decay constant.
- **Shigetomi et al. 2013** (animal; mouse hippocampus): numerous, highly localized Ca2+ **microdomain** transients in fine branchlets and endfeet, seconds-scale durations. Spatially resolved, not one relaxation.
- **Srinivasan et al. 2015** (animal; mouse): diverse Ca2+ fluctuations, mostly in processes, not a single process.

The model lumps all of this - somatic transients, microdomains, wave propagation, recovery after repeated stimulation - into one scalar with one tau. A measured microdomain duration or a somatic transient half-width is **not** the same quantity as the model's lumped relaxation constant, so it should not be substituted even though both are in seconds. And because `rho_A = 0`, the calcium variable has no downstream effect, so `tau_Ca` changes no model outcome regardless.

**Verdict.** `tau_Ca` is **unit-convertible** (it is already a time) but **biologically uncalibrated**: there is no fitted single-exponential astrocyte Ca2+ decay for the lumped process the model represents, in the relevant region, and the measured processes are more heterogeneous than one tau. I do not treat a generic return-to-baseline duration as a fitted exponential constant.

## 3. Microglial reactivity decay (`k_off`)

Model: E6 is `dMr/dt = (1-Mr)*(k_X7*x7 + k_Cy*c_hat + k_MS*S_hat)*Gamma - k_off*Mr`. `Mr` is a single **abstract inflammatory-reactivity index** in [0,1], not a cell count, a phenotype fraction, or a cytokine concentration. `-k_off*Mr` is its linear decay; the observed relaxation rate is `(drive + k_off)`, which equals `k_off` only at the Reference where the drive is ~0.

What "microglial resolution" means in the literature (`microglial_resolution_comparison.csv`), and why it is a different process:
- **Davalos 2005 / Haynes 2006** (animal; mouse cortex): **process motility and chemotaxis** to ATP/ADP over minutes - morphology, not a reactivity decay.
- **Pan 2023 (IGFBPL1)** (animal + human cells): resolution is a **transcriptome reset** from inflammatory to homeostatic over hours to days.
- **Bo 2025 (Resolvin D1)** (animal): a pharmacological **resolution program** (BDNF/TrkB) over days.
- **Chen 2025 (efferocytosis)** (review): resolution by **clearance of apoptotic cells**, days.

These are activation, deactivation, phenotype switching, cytokine resolution and cell turnover - distinct mechanisms on distinct (mostly day-scale) timescales. None is a single scalar decaying at a fixed rate. Equating any of their time constants with `1/k_off` would require a mechanistic justification that does not exist, so I do not. `k_off` is also confounded with the reactivity drive and with `k_Cy` (preserved from the identifiability analysis).

**Verdict.** `k_off` is **unit-convertible** but **biologically uncalibrated**: there is no measurement of the single-index reactivity decay the model uses, and the published resolution processes are mechanistically different.

## 4. Glutamate normalization (`V_G`, `K_G`): full dimensional derivation

Physical astrocytic uptake (Michaelis-Menten):
```
J_phys = Vmax * [Glu] / (Km + [Glu])          Vmax in (concentration / time), Km in concentration
```
Introduce a reference ambient concentration `Gref` and define the normalized state `G = [Glu] / Gref` (so the model's baseline `G0 = 1` corresponds to `[Glu] = Gref`). Substitute `[Glu] = G * Gref`:
```
J_phys = Vmax * (G*Gref) / (Km + G*Gref)
       = Vmax * G / (Km/Gref + G)
```
Compare with the model's uptake term in E2, `J_model = V_G * U * G / (K_G + G)` (at baseline `U = 1`):
```
K_G  = Km / Gref                          (dimensionless; Km measured in units of Gref)
V_G  = Vmax / Gref   in (1/time)          so  Vmax = V_G * Gref   (concentration/time)
```
and the time unit of `V_G` (per hour) must match the time unit of `Vmax` (so a per-second Vmax needs the hour mapping).

So the two conversions each need exactly one physical constant:
- `K_G` needs `Gref` alone: `Km_phys = K_G * Gref`.
- `V_G` needs `Gref` and the time unit: `Vmax_phys = V_G * Gref` per model-hour.

**Is the model's baseline glutamate anchored?** No. `G0 = 1` is **defined**, not measured; the code (`baseline.py`) imposes `G0 = 1` and solves for the release scale `s_G` to make it consistent. There is no physical `Gref` recorded anywhere. So `Gref` is a free, unknown constant.

**Range of possible conversions when `Gref` is unknown.** Since `Km_phys = K_G * Gref = 0.5 * Gref`:
- If `Gref` = 25 nM (Herman & Jahr 2007 sensor ambient): `Km_phys` = 12.5 nM.
- If `Gref` = 1.5 microM (Thomas 2009 striatal resting, microdialysis-scale): `Km_phys` = 0.75 microM.
- If `Gref` = 4 microM (upper microdialysis): `Km_phys` = 2 microM.
The measured transporter `Km` is 18-97 microM (Arriza 1994, cloned human EAAT). To make `K_G = 0.5` consistent with that `Km`, `Gref` would have to be 36-194 microM - far above any measured ambient level. So across the plausible `Gref` range (25 nM to 4 microM), the model's implied half-saturation (12.5 nM to 2 microM) is **one to three orders of magnitude below** the transporter `Km`. This is a reported range, not a single picked value, and it shows `K_G` is on the *ambient* scale, not the *transporter-affinity* scale.

**Distinguishing the four glutamate quantities** (the task's explicit request):
- **Transporter Km** (affinity): 18-97 microM, cloned protein (Arriza 1994). Maps to `K_G` only through `Gref` and only if the model operated on the Km scale (it does not).
- **Vmax** (maximum uptake rate): maps to `V_G * Gref` per hour. Not measured for the model's compartment/timescale.
- **Uptake capacity**: in the model this is the separate state `U` (E8), not `V_G`. `V_G` is the maximal *rate scale*.
- **Measured clearance rate** (e.g. Thomas 2009, 7.4 microM/s applied-bolus): an applied-bolus clearance on a seconds timescale, a different observable from the model's hours-scale ambient homeostasis.

**Verdict.** `V_G` and `K_G` are **conditionally calibratable by curve fitting** (needs `Gref`, the time mapping, and a real uptake curve at two or more concentrations in the right compartment), none of which exists. They are **not** convertible from a single published number, and no biological calibration is justified now.

## 5. Corrected evidence categories (four separate axes)

Full table: `revised_parameter_conversion_assessment.csv`. The four axes are kept separate so that mathematical convertibility never, by itself, counts as biological calibration.

| Parameter | Math unit convertible | Biological process equivalence | Suitable measurement available | Calibration justified now |
|---|---|---|---|---|
| k_Ad | yes | not established (durations, not decay constants) | no | no |
| tau_Ca | yes (already a time) | weak (lumped vs microdomain/population) | no | no |
| k_off | yes | weak (resolution != scalar decay) | no | no |
| V_G | partial (needs Gref + time) | different observable (ambient vs bolus) | no (single points only) | no |
| K_G | partial (needs Gref) | half-saturation vs Km (different scale) | no | no |
| k_E | unit-valid, not isolatable | formation != pool decay | no | no |
| eta1, kappa1 | unit-valid / n/a | form only (magnitude/timing, not a rate) | no | no |
| eta2, lambda2 | n/a (product only) | structurally non-identifiable | no | no |
| r7, k_X7 | ratio / unit-valid | near-silent at Reference | no | no |
| phi_Ca, a_N, s_M, k_Cy | n/a / unit-valid | no equivalent isolated observable | no | no |
| M_bias | n/a | no counterpart | no | no |

**No parameter is biologically calibrated.** Two (k_Ad, tau_Ca) and, conditionally, three more (V_G, K_G, k_off) are mathematically convertible or curve-fittable, but each lacks a measurement of the matching process. The previous audit's upgrades to "B" stand only as *mathematical* convertibility, re-labelled here as "B-math only; biologically uncalibrated".

## 6. The synthetic fitting demonstration, clarified

`tools/inverse_fit_demo.py` recovered `k_Ad = 12.10/h` from data **generated by the model itself** at `k_Ad = 12/h`. This demonstrates only **numerical fitting feasibility and local identifiability** of a clean first-order parameter - that the fitting machinery can recover a parameter when the data come from the same equations. It is **not** biological validation and says nothing about whether `12/h` is correct.

What real data would be needed to test the method biologically:
- For `k_Ad`: a controlled-application or evoked **extracellular adenosine decay curve** in striatum with a fitted single-exponential clearance constant, with formation and diffusion separated (none of the cited FSCV studies isolates clearance).
- For `V_G`/`K_G`: an **uptake curve** J([Glu]) at two or more concentrations in striatal astrocytes, plus `Gref` and the time mapping; a single operating point cannot fit two parameters.
- For `tau_Ca`: a fitted single-exponential **astrocyte Ca2+ decay** for the lumped process, in the relevant region (and the model's `rho_A` coupling would need to be on for it to matter).
- For `k_off`: a **reactivity-resolution curve** for a single reactivity index, with the drive known independently.

Joint vs unidentifiable:
- **Joint fitting required:** V_G with K_G (strong collinearity, V* ~= 45.4 + 19.7 K_G); k_Cy with k_off; k_off with its drive; eta1 with kappa1 (weak).
- **Structurally unidentifiable:** eta2 and lambda2 (only the product enters while psi2 = 0) - no experiment separates them in this configuration.
- **Practically unidentifiable at the Reference:** r7 with k_X7 (near-silent, locally collinear).
- **Independently fittable in principle (clean first-order):** k_Ad, tau_Ca - but only once real matching data exist.

## 7. Bottom line

- Mathematical convertibility is confirmed for k_Ad and tau_Ca and partial for V_G/K_G, but **biological calibration is justified for none**, because the matching measurements do not exist.
- The previous audit's specific biological claim (k_Ad "20-100x too slow") is **retracted**: it rested on reading a transient duration as a decay constant.
- The structural and practical identifiability limits (V_G-K_G, eta2-lambda2, r7-k_X7, k_Cy-k_off) are preserved.
- The synthetic fit shows method feasibility only, not validation.
- No value should be applied. The prerequisites remain: a model-time-to-physiology mapping, a `Gref`, and real decay/uptake/resolution curves for the lumped processes the model actually uses.

All numbers are reproduced by scripts in `tools/` or traced to a row in the comparison CSVs here and in `../quantitative_parameter_reconstruction/experimental_measurements.csv`. Evidence type (human / animal / cellular / computational) is recorded per row in the comparison CSVs; every kinetic source cited here is **animal or computational** - no human kinetic measurement of these processes was found.

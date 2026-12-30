# Independent audit of numerical parameter conversion and calibration

**Status: research only.** No equation, engine file, Reference value, profile, slider or UI was changed. All new files are in `research/quantitative_parameter_conversion_audit/`. Nothing was committed or pushed. Scripts that produced the numbers: `tools/decay_test.py`, `tools/glutamate_scaling.py`, `tools/inverse_fit_demo.py` (read-only; each builds `ModelParams`/`Derived` from the frozen engine and integrates by hand or fits synthetic data).

## 0. What this audit changes in the previous conclusion

The quantitative reconstruction concluded that "no adjustable parameter reaches Category 1 or 2 because NeuroAdapt uses normalized variables and an hours-based timescale." The audit confirms the broad picture but **corrects it in specific, important ways**:

- The blanket "no conversion because normalized / hours" is too strong. Being normalized or hours-based does not block conversion; it requires **one scaling constant** (a concentration reference, or just the time unit) that in some cases is available.
- **k_Ad and tau_Ca are genuine first-order rate/time constants** (verified numerically). A measured clearance or decay time converts to them by an ordinary unit change (seconds to hours). These are Category B (convertible), not Category 5.
- For k_Ad the conversion is valid but the **Reference value is 20-100x too slow** compared with measured striatal adenosine clearance. The barrier is a wrong value, not an impossible conversion.
- Some "rate" parameters are **not** isolated decay rates (k_E, k_off away from Reference, the plasticity rates), so a measured half-time does not equal 1/k; the previous report was right about those, for a reason the audit now states precisely.
- The structural facts (V_G-K_G collinearity, eta2-lambda2 exact degeneracy, r7-k_X7 local near-degeneracy) are preserved and bound what calibration can do.

## 1. The normalization argument, audited

Read from `equations.py`, `algebra.py`, `baseline.py`, `state.py`, `params.py`, `registry.py`.

**What is normalized.** The calibration in `baseline.py` imposes the resting state G0 = Nu0 = Ad0 = U0 = W1_0 = W2_0 = R0 = 1 and N1_0 = N2_0 = 0.2, with Ca0 = 0 and S0 = 0. So the six pool/strength states (G, Nu, Ad, U, W1, W2) are expressed as multiples of their own baseline, and firing is a fraction. D is a normalized dopamine elevation (baseline 1). Mr, Cy are fractions/indices; S, R are latent indices.

**What is dimensionless vs has units** (full table in `dimensional_analysis.csv`):
- Dimensionless (gains, ratios, normalized thresholds): K_G, phi_Ca, r7, s_M, kappa1, lambda2, M_bias.
- Rates (1/h): V_G, a_N, k_E, k_Ad, k_X7, k_Cy, k_off, eta1, eta2.
- Time (h): tau_Ca.

**Reference scales.** The engine has a defined **time** scale (hours) stated in the registry units and the protocol. It has an implicit **concentration** scale for each pool: "1" = that pool's resting level. It does not record the physical value of that resting level (for example, what G0 = 1 is in micromolar). So a concentration reference `Gref` exists conceptually but is not pinned to a number anywhere in the code.

**Dimensional consistency.** Every equation is dimensionally consistent as written: in E2, `V_G*U*G/(K_G+G)` has units (1/h)x(1)x(1) = 1/h, matching `dG/dt`; in E5, `k_Ad*Ad` is (1/h)x(1) = 1/h; and so on. I checked E2-E12 term by term; no inconsistency.

**Can normalized variables be related to measurements?** Yes, in principle, through one scaling constant each:
- A state X (normalized) relates to a physical quantity [X] by `X = [X]/Xref`, where Xref is the resting physical level. Pick Xref and the state is physical.
- A rate k (1/h) relates to a measured rate by the time unit alone (1/s = 3600/h).
So the correct statement is not "conversion is impossible" but "conversion needs a specified Xref and/or the time unit, which are available for some parameters and not others."

## 2. Time-based parameters, tested numerically

`tools/decay_test.py` integrates single equations from the frozen engine and measures the e-folding time, then compares with 1/k.

| Parameter | Is 1/k the observable decay time? | Measured e-fold | Verdict |
|---|---|---|---|
| **k_Ad** (E5, `-k_Ad*Ad`) | **yes** | 1/k_Ad = 0.0833 h = **300 s exactly** | clean first-order; unit conversion valid |
| **tau_Ca** (E3) | **yes** | tau_Ca = 0.05 h = **180 s exactly** | genuine time constant; conversion valid |
| **k_off** (E6, `-k_off*Mr`) | only at the Reference | 1/(drive+k_off); at Reference drive ~= 0 so e-fold = 10 h ~= 1/k_off | the resolution rate is drive+k_off, not k_off, in general |
| **k_E** (E4) | **no** | Nu pool decays at ~ k_T + k_E*(1+eps_M*Mp); k_E alone is not an e-fold | entangled with k_T |

**Valid conversion vs invalid biological equivalence.** The arithmetic (1/s -> 1/h is x3600) is always valid; the question is whether the *process* is the same. For k_Ad and tau_Ca it is: the model term is exactly first-order relaxation of the same pool, so a measured single-exponential clearance/decay maps straight on. For k_E and k_off (in general) the model's observable decay mixes other terms, so equating a measured half-time with 1/k would be an invalid biological equivalence.

**k_Ad, the concrete number.** Reference k_Ad = 12/h gives a 300 s adenosine e-fold. Striatal adenosine is cleared in ~15 s (Cechova 2008). Reading 15 s as an e-fold gives k ~ 240/h; as a 95% clearance (3 time constants) gives ~720/h; as a short half-life gives ~1200/h. All are **20-100x the Reference value**. So: the conversion is valid and the measurement is directly usable, and it says the Reference adenosine pool is far too slow. This is a finding about the *value*, available because the conversion works.

## 3. Glutamate uptake (V_G, K_G), re-assessed

`tools/glutamate_scaling.py`. Matching the shape of E2's uptake term to Michaelis-Menten `Vmax*[Glu]/(Km+[Glu])` with `G = [Glu]/Gref` gives, exactly:
- `K_G = Km / Gref` (so K_G is the transporter Km measured in units of the reference ambient level);
- `V_G * U * Gref = Vmax` in physical concentration per hour (so V_G is a rate scale once Gref and the hour unit are fixed).

**What the numbers say:**
- To make K_G = 0.5 agree with the cloned-protein Km (18-97 microM), Gref would have to be 36-194 microM. Measured ambient glutamate is ~25 nM (sensor) to ~1.5-4 microM (dialysis). So **K_G = 0.5 is not on the cloned-Km scale**: the model's half-saturation sits at half the baseline ambient level, whereas the transporter Km is far above ambient. This is a deliberate operating regime, not an error, but it means K_G cannot take a cloned Km directly.
- Choosing Gref = 1.5 microM (striatal resting ambient, so G0 = 1 matches it), the model's baseline uptake is V_G*Gref/(K_G+1) = 60 microM/h = 0.017 microM/s, against a measured applied-bolus clearance of 7.4 microM/s (Thomas 2009): the model clears ambient glutamate ~440x slower, because it models **ambient homeostasis on an hours timescale**, not synaptic-bolus clearance on a seconds timescale. Different observable.

**Uptake capacity vs maximum rate vs affinity vs expression** (the distinction the task asks for):
- *Expression* (SLC1A2/SLC1A3 mRNA or EAAT protein; Choudary 2005, Katsel 2011) is a count, not a rate or a Km.
- *Affinity* (Km; Arriza 1994) maps to K_G only through Gref, and only if the model ran on the Km scale (it does not).
- *Maximum rate* (Vmax) maps to V_G*Gref per hour.
- *Capacity* in the model is the separate state U (E8), not V_G; V_G is the maximal rate scale.
Conflating any two of these is the main way a published number would be misapplied.

**Verdict:** V_G and K_G are **Category C** (estimable by curve fitting), not convertible from a single number. The required inputs are (1) Gref, partly available (~1.5 microM striatal resting), (2) a model-time-to-hours mapping, not established, and (3) a measured uptake curve J([Glu]) at two or more concentrations in the right compartment and timescale, which does not exist (the one functional dataset is a single operating point). A full curve plus Gref and the time mapping would calibrate V_G and K_G jointly - but only jointly, because of the V_G-K_G collinearity preserved from the threshold analysis.

## 4. Inverse estimation, demonstrated

`tools/inverse_fit_demo.py`. To show the method (not to calibrate against real data, which do not exist at the model's timescale), I generated a synthetic adenosine clearance curve from E5 at a known k_Ad = 12/h, added 2% noise, and fit the model:
- recovered k_Ad = **12.10/h** (true 12.0). A clean first-order parameter is identifiable from one decay curve with a known start and asymptote, plus the s->h rescale. This is exactly how a real adenosine clearance curve would estimate k_Ad.

Contrast, same script:
- **k_off**: a resolution curve measures the relaxation rate (drive + k_off) and the asymptote drive/(drive + k_off). At the Reference drive ~= 0, so only the sum is observed and k_off is confounded with the reactivity drive unless the drive is known independently.
- **eta2/lambda2**: no fit can separate them (product only, psi2 = 0).
- **V_G/K_G**: fittable only jointly (one operating point cannot fit two parameters; a curve can).

General identifiability answers (per `calibration_target_assessment.csv`):
- Independently estimable from one clean curve: k_Ad, tau_Ca.
- Estimable only jointly or with extra data: V_G+K_G, k_off (+ drive), eta1+kappa1.
- Not estimable in this configuration: eta2, lambda2 (structural), r7, k_X7 (near-silent at Reference), k_Cy (level != gain), s_M, a_N (entangled).
- One experiment is sufficient only for the clean first-order parameters; everything else needs multiple observations (different concentrations, or an independently measured companion term).

## 5. Revised categories for all 17 (summary; full rows in `revised_parameter_evidence_categories.csv`)

Using A (directly transferable), B (convertible by scaling), C (estimable by curve fitting), D (constrained by comparable models, form), E (exploratory). A parameter can hold more than one.

| Parameter | Previous | Revised | Change |
|---|---|---|---|
| k_Ad | 3 | **B (+C)** | upgrade; clean first-order; Reference value flagged 20-100x too slow |
| tau_Ca | 3 | **B (+C)** | upgrade; verified time constant; Reference on the slow side |
| V_G | 5 | **C (+D form)** | upgrade; curve-fittable jointly with K_G given Gref + time mapping |
| K_G | 5 | **C** | upgrade; maps to Km/Gref; not on the cloned-Km scale |
| k_off | 5 | **C** (conditional) | upgrade; needs a resolution curve and the drive |
| eta1 | 3 | **D (+C form)** | clarified; form supported, no rate |
| kappa1 | 3 | **D** | clarified |
| k_E | 3 | **D/E** | clarified; fast conversion supports direction, value not isolatable |
| r7 | 3 | **E** (direction r7>>1) | unchanged in substance |
| phi_Ca, a_N, s_M, k_X7, k_Cy, eta2, lambda2, M_bias | 5 | **E** | unchanged |

No parameter reaches A (directly measured and transferable). Two reach B (k_Ad, tau_Ca). Three more reach C (V_G, K_G, k_off). The rest stay D/E.

## 6. Reference configuration

`calibration_target_assessment.csv` lists the targets. In short:
- **Plausible calibration targets exist** for k_Ad (adenosine clearance curve), tau_Ca (Ca decay curve), V_G+K_G (an uptake curve + Gref), and k_off (a microglial resolution curve + the drive).
- **Cannot be independently identified:** eta2/lambda2 (exact degeneracy, preserved), r7/k_X7 (local near-degeneracy at the Reference, preserved), k_E (entangled with frozen k_T), s_M (confounded with k_E), k_Cy (confounded with k_off; level != gain).
- **Confounded pairs to hold together or fix:** V_G-K_G (preserved collinearity, V* ~= 45.4 + 19.7 K_G), k_Cy-k_off, k_E-s_M.
- **Should remain fixed during any calibration:** the frozen constants that the derived calibration depends on (k_T, q_M, k_C, K_12, and the switches rho_A, psi2), because altering them changes what the free parameters mean.
- **Additional measurements needed:** a model-time-to-physiology mapping (the single most important, it unblocks every 1/h parameter's value), Gref for glutamate, and curves (not single points) for uptake, adenosine clearance, Ca decay and microglial resolution, in the striatal compartment.

The previous threshold and identifiability findings are retained unchanged and used as constraints: V_G/K_G interaction, eta2/lambda2 structural degeneracy, r7/k_X7 local near-degeneracy.

## 7. Bottom line

- Normalized + hours does **not** forbid conversion. It requires a stated scaling constant.
- **k_Ad and tau_Ca convert** (Category B); for k_Ad the measurement shows the Reference value is implausibly slow.
- **V_G, K_G, k_off are calibratable by curve fitting** (Category C) once the missing scale/curve/time-mapping exist.
- The rest stay form-only (D) or exploratory (E), for the specific structural or entanglement reasons shown, not a blanket normalization argument.
- No value should be applied now: the time mapping is unset, the curves do not exist, and the confounds (V_G-K_G, eta2-lambda2, k_Cy-k_off) still bind. See `recommended_calibration_strategy.md`.

Every number here is reproduced by a script in `tools/` or traced to a row in `../quantitative_parameter_reconstruction/experimental_measurements.csv`.

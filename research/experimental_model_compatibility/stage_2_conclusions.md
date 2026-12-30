# Stage 2 conclusions: experimental-to-model compatibility

Research only. No engine, Reference, profile, slider, UI or experiment file was changed; nothing committed or pushed. Findings reproduced by `tools/estimability_test.py` and `tools/relaxation_check.py` and recorded in `experimental_compatibility_matrix.csv` and `parameter_estimability_assessment.csv`.

## The decisive new result

Working the **actual** E2 equation with its Reference calibration (`s_G = (V_G/(K_G+1) + k_G)/r0`) shows:
1. The resting glutamate level is **uninformative** about V_G and K_G, because `s_G` is recomputed to keep G0 = 1 for any pair (verified: steady-state residual 0 across V_G 30-90, K_G 0.2-1.5).
2. A single relaxation/clearance curve constrains only the **combination** `m = V_G*K_G/(K_G+1)^2 + k_G`. Two pairs with the same m (V_G=60/K_G=0.5 and V_G=54/K_G=0.8) give indistinguishable relaxation (RMS 3.0e-4); a different m is distinguishable (RMS 1.0e-2).
3. Separating V_G from K_G requires the **curvature** of the saturating term, i.e. uptake at two or more glutamate concentrations, which in turn needs Gref and the time mapping - none of which exists.

This is a sharper statement than the earlier stages: it is not only that the data are on the wrong timescale, but that the model's own calibration structure makes a resting level and a single curve insufficient in principle.

## Answers to the final questions

1. **Can V_G receive a defensible numerical value now?** No. It is not computable (needs Gref + time map) and not fixed by any resting level (s_G absorbs it).
2. **Can K_G?** No. The one scale-free number (transporter Km 18-97 microM) is three to four orders above the ambient scale K_G represents, so it is the wrong quantity.
3. **Can both be independently estimated?** No. Even jointly they need a two-concentration curve; from any single curve only the combination m is identifiable, and the V_G-K_G collinearity (boundary V* ~= 45.4 + 19.7 K_G) persists.
4. **Closest dataset to the actual glutamate equation?** Dvorzhak 2019 (striatal perisynaptic clearance TauD) - right region and transporter mechanism - but it is a synaptic-cleft millisecond process, not the ambient hours-scale pool, so it is close in mechanism and region yet not in compartment or timescale. Thomas 2009 is next (striatal, but applied-bolus seconds).
5. **Exact additional measurements for glutamate calibration?** Gref (physical resting ambient glutamate), a model-time-to-physical-time mapping, and a striatal astrocytic uptake curve at two or more concentrations. See `minimum_additional_measurements.md`.
6. **Any other parameter calibratable from existing real data?** No. Adenosine (durations/formation/diffusion, not clearance), calcium (no lumped tau; uncoupled), microglia (different process; peripheral levels), plasticity (direction/timing only; eta2/lambda2 degenerate).
7. **Identifiable mathematically but lacking biological calibration?** k_Ad and tau_Ca (clean first-order terms; no matching measurement). k_off is conditionally fittable but lacks an equivalent measurement.
8. **Cannot be independently identified under the current equations?** V_G and K_G (joint only); eta2 and lambda2 (structural, psi2=0); r7 and k_X7 (local near-degeneracy); k_E (with frozen k_T) and s_M (with k_E); k_Cy (with k_off, and a level cannot give a gain).
9. **Most valuable next dataset?** A striatal astrocytic glutamate **uptake curve at multiple concentrations** (to separate V_G from K_G), paired with fixing Gref and the time mapping. Extracting the full Dvorzhak concentration/uptake-block series is the accessible first step.

## Overall

The connection between experimental biology and the actual equations is now mapped precisely. For glutamate the blocker is specific and nameable (Gref, the time mapping, and a multi-concentration curve), not vague insufficiency; for every other mechanism the measurements fail the compartment/process/timescale test. **No parameter can take a defensible numerical value from current evidence, and no real fit is scientifically justified.** The usable progress is relative-change, directional targets for a joint V_G/K_G exploration, clearly labelled as such.

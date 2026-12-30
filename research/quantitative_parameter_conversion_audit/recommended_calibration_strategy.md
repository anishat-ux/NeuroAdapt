# Recommended calibration strategy

Research only. A plan, not an action. Nothing here is applied; the engine, Reference, profiles, sliders and UI are unchanged. The order follows what unblocks the most parameters for the least assumption, and respects the structural limits from the threshold and identifiability work.

## Step 0 (prerequisite): fix the model-time-to-physiology mapping

Every parameter in 1/h (V_G, k_Ad, k_E, k_off, k_X7, k_Cy, a_N, eta1, eta2) and the one time constant (tau_Ca) inherits its physical meaning from a single unstated choice: what one model hour represents. Until that is set, a measured rate in 1/s cannot be compared with a model rate, and the k_Ad "20-100x too slow" finding (section 2 of the audit report) cannot be acted on, only noted. This is an analysis/decision task, not a wet experiment, and it should come first. It changes no code; it records a convention.

## Step 1: convert the two clean first-order parameters (Category B)

Once the time unit is accepted:
- **tau_Ca**: a single astrocyte Ca2+ decay curve gives the relaxation time directly; convert s -> h. Caveat: Ca is uncoupled at rho_A = 0, so this changes no model outcome; it is a consistency check, not a lever.
- **k_Ad**: a striatal adenosine clearance curve (FSCV, as Cechova 2008) gives a single-exponential rate; convert s -> h. The method is verified (synthetic recovery 12.0 -> 12.1 in `tools/inverse_fit_demo.py`). Expect a value 20-100x the current 12/h. Before changing anything, check that value against the threshold analysis (k_Ad has a persistent/recovered boundary at 20.65/h) and the protocol timescale, because a much faster k_Ad changes the adenosine dynamics the protocol relies on.

Do both as **separately labelled exploratory recalibrations**, not edits to the Reference, until their downstream effects are understood.

## Step 2: calibrate V_G and K_G jointly by curve fitting (Category C)

Requires three inputs, two of which are missing:
1. **Gref** (the physical ambient glutamate that G0 = 1 represents). Partly available: striatal resting ~1.5 microM (Thomas 2009). Choosing Gref fixes the concentration scale.
2. **A model-time mapping** (Step 0).
3. **An uptake curve J([Glu])** at two or more concentrations in striatal astrocytes on the model's timescale. This does not exist; the one functional dataset is a single operating point.

Objective: least squares of the model uptake term `V_G*U*G/(K_G+G)` (in physical units via Gref) against J([Glu]). Fit V_G and K_G **together** only; the V_G-K_G collinearity (V* ~= 45.4 + 19.7 K_G, from the threshold analysis) means a single operating point cannot separate them, and even a curve will have correlated errors. Report the boundary side of any fitted V_G (persistent/recovered at V_G ~= 55.265).

Do not map a cloned-protein Km (18-97 microM) onto K_G: the audit showed K_G = 0.5 sits at half the ambient level, not on the Km scale.

## Step 3: k_off only with an independent reactivity drive (Category C, conditional)

A microglial resolution curve measures (drive + k_off) and the asymptote drive/(drive + k_off). Estimating k_off alone needs the reactivity drive measured or set independently; at the Reference the drive is ~0, so the curve gives the sum. k_off is also confounded with k_Cy (preserved from the identifiability analysis). Treat k_off and k_Cy as one combined resolution effect unless two independent observations are available.

## Step 4: leave the rest at Reference

- **eta2, lambda2**: structurally non-identifiable (product only, psi2 = 0). No experiment separates them in this configuration; do not assign separate values.
- **r7, k_X7**: locally near-degenerate and near-silent at the Reference; not estimable there. r7 >> 1 is the only defensible statement.
- **k_E**: entangled with the frozen k_T; not isolatable without manipulating the microglial boost term.
- **s_M, a_N**: confounded / no isolated observable.
- **k_Cy**: a cytokine level is not the feedback gain (q_M, k_C are frozen).
- **eta1, kappa1**: the three-factor form is supported; magnitude-time plasticity curves could constrain them, but the model's W1 magnitude scale is not mapped to a physical one, so this is form-level only.
- **phi_Ca**: observational while rho_A = 0.
- **M_bias**: abstract; no target.

## Constraints to honor throughout

- Hold frozen the constants the Reference calibration depends on: k_T, q_M, k_C, K_12, and the switches rho_A and psi2. Changing them redefines the free parameters.
- Keep the V_G-K_G, k_Cy-k_off and (form) k_E-s_M pairs together.
- Every calibrated value is an exploratory recalibration in a separate, labelled set, checked against the threshold boundaries before it is ever considered for the Reference or a profile.
- Disorder-specific values remain out of scope here: this strategy calibrates the *Reference* mechanism scales, not disorder differences, which still lack functional striatal data (see `../quantitative_parameter_reconstruction/`).

## What a first validation experiment should investigate

If one experiment could be chosen, it is a **striatal adenosine clearance curve** (clean, first-order, directly convertible to k_Ad) combined with settling Step 0. It would (a) test the audit's prediction that the Reference adenosine is far too slow, (b) exercise the whole convert-and-check loop on the easiest parameter, and (c) expose whether a faster k_Ad is even compatible with the protocol's behaviour. A **striatal glutamate uptake curve** is the higher-value but harder second target, because V_G/K_G carry the model's main leverage and its class boundary.

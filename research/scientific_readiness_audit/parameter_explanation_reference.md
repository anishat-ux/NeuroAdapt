# Parameter explanation reference

Research/documentation only. No parameter was changed. The "represents / increasing / decreasing / model limitation" lines below are the **verified** strings already shipped in the app's parameter guide (`app/core/param_guide.py`); I reproduce them so the judge-facing wording matches the app exactly, and I add two columns from this research line: **biological calibration** and **confounding/identifiability**. Three layers are kept separate, as requested: (1) the intended biological interpretation, (2) the mathematical model behavior, (3) whether any numerical value is calibrated or exploratory.

Legend for calibration: **none** = no defensible numerical calibration (every adjustable parameter is currently here). Confounds are from the dimensional/identifiability audits.

## Astrocytic glutamate

**V_G - astrocytic glutamate uptake capacity.** Biological (intended): the maximal rate astrocytes clear extracellular glutamate. Model: increasing it clears glutamate faster so G falls; decreasing raises G. Calibration: none (Michaelis-Menten form and value not calibrated). Confounding: identifiable only jointly with K_G, and the uptake term is V_G*U so V_G is confounded with the capacity state U. Use: exploratory; has a class boundary (a ~8% drop flips the outcome).

**K_G - glutamate uptake half-saturation.** Biological: the glutamate level at which uptake runs at half-maximum. Model: higher K_G means uptake saturates later (G rises); lower means more effective clearance. Calibration: none; normalized to baseline glutamate, not a concentration (the transporter Km is on a different scale). Confounding: with V_G. Use: exploratory, jointly with V_G.

## Astrocytic calcium

**phi_Ca - calcium response gain.** Biological: how strongly astrocytic calcium responds to dopamine/glutamate drive. Model: larger gain, larger Ca excursions. Calibration: none. Note: **observational** at the frozen default (rho_A = 0), so it changes only the Ca trace and no outcome. Use: exploratory/illustrative only.

**tau_Ca - calcium time constant.** Biological: how quickly calcium follows its drive. Model: larger tau = slower kinetics. Calibration: none (mathematically a clean time constant, but no fitted lumped-process measurement; and observational at rho_A = 0). Use: exploratory/illustrative only.

## Purinergic signaling

**a_N - activity-driven nucleotide release.** Biological: how much nucleotide neuronal activity releases. Model: higher a_N raises the nucleotide pool Nu. Calibration: none (lumped gain). Confounding: entangled in the Nu balance (with k_E, k_Ad).

**k_E - nucleotide-to-adenosine conversion rate.** Biological: how fast nucleotides convert to adenosine. Model: faster conversion lowers Nu, raises Ad. Calibration: none; the measured conversion is sub-second (formation), while the Nu pool's decay also involves the frozen k_T, so k_E is not isolatable.

**k_Ad - adenosine clearance rate.** Biological: how fast extracellular adenosine is removed. Model: faster clearance lowers Ad. Calibration: none (mathematically a clean first-order rate; but the cited numbers are transient durations/formation/diffusion, not a fitted extracellular clearance constant). Has a class boundary at higher values.

**r7 - P2X7/P2Y12 activation-threshold ratio.** Biological: how much higher the inflammatory P2X7 threshold is than the P2Y12 sensing threshold. Model: higher ratio makes inflammatory drive harder to trigger. Calibration: none; a **normalized ratio, not an affinity or concentration**. Confounding: locally near-degenerate with k_X7 and near-silent at the Reference. Direction r7 >> 1 is supported; no value.

## Microglial signaling

**s_M - microglial nucleotide sensing capacity.** Biological: how strongly surveilling microglia sense nucleotides (P2Y12-type). Model: stronger sensing engagement. Calibration: none; confounded with k_E. A bipolar/schizophrenia subgroup transcript finding suggests a direction only.

**k_X7 - P2X7-type drive to reactivity.** Biological: how strongly P2X7 activation pushes microglia reactive. Model: stronger drive raises reactivity Mr. Calibration: none; near-silent at the Reference; confounded with r7.

**k_Cy - cytokine feedback to reactivity.** Biological: strength of the positive cytokine->reactivity loop. Model: stronger loop. Calibration: none; a cytokine *level* (what disorder studies measure) is not this *gain*, and the cytokine production/clearance constants are frozen. Confounding: with k_off. Part of the loop behind the persistent high-stress state; has class boundaries.

**k_off - microglial reactivity decay rate.** Biological: how fast reactive microglia return to rest. Model: faster decay lowers Mr. Calibration: none; microglial "resolution" in the literature is phenotype/transcriptome switching over days, a different process. Confounding: with k_Cy and the reactivity drive. Has class boundaries.

## Synaptic plasticity

**eta1 - D1-pathway plasticity rate.** Biological: how fast D1 synaptic strength W1 changes. Model: higher = faster W1 change. Calibration: none (rate-based surrogate for calcium-dependent plasticity). Affects W1 and recovery time, not stress. Partly separable from kappa1.

**eta2 - D2-pathway plasticity rate.** Biological: how fast W2 changes. Model: higher = faster W2 change. Calibration: none. **Structurally non-identifiable**: with psi2 = 0, only the product eta2*lambda2 enters the equations, so eta2 and lambda2 cannot be separated.

**kappa1 - D1 potentiation gain.** Biological: strength of dopamine-gated D1 potentiation. Model: higher pushes W1 up when activity and dopamine coincide. Calibration: none (lumped gain). Partly separable from eta1.

**lambda2 - D2 depression gain.** Biological: strength of dopamine-gated D2 depression. Model: higher pushes W2 down. Calibration: none; literature assessment contested. **Structurally non-identifiable** with eta2 (product only).

## Other

**M_bias - hypothetical circuit-bias parameter.** Biological: none - an **abstract** knob (M = 0 is the Reference) that jointly scales tonic drive and cue gain. Model: higher raises drive and cue gain together. Calibration: none; a hypothetical perturbation, literature assessment "challenged". Do not read non-zero M as a patient or a disease state. Kept at 0 in all primary profiles; adjustable in Custom Brain only. Has a class boundary near +0.11.

## Three-layer summary (applies to every parameter)

1. **Literature-supported biological interpretation:** only *directions* for a few (V_G reduce in MDD; s_M subgroup direction); no parameter has a literature-supported numerical value.
2. **Mathematical model behavior:** fully specified and verified (the increase/decrease columns above are exact model effects).
3. **Exploratory assumptions:** every adjustable numerical value is an exploratory placeholder, not a calibrated biological value. Sliders are for labelled exploration, not realistic interventions.

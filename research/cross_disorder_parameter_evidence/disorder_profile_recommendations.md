# Disorder profile recommendations

Research only. No profile was changed. Recommendations follow from `disorder_parameter_evidence_matrix.csv`.

## Per profile

### Reference (baseline)
Keep unchanged. It is the frozen mathematical baseline; prior stages showed its calibration (s_G compensation) keeps the resting state consistent for any V_G/K_G, and no parameter has a defensible value.

### BD-inspired
**Keep equal to Reference.** The only non-E cells are directional (s_M decrease, subgroup only; eta1/kappa1 decrease, qualitative) or contradictory (k_Cy). None supports a number. The subgroup s_M finding (Mendez-Victoriano 2026) is one midbrain transcript study and must not become a diagnosis-level value; and s_M is confounded with k_E.

### MDD-inspired
**Keep equal to Reference.** The best case, V_G reduce, is directional-only (expression, not function; cortex, not striatum) and the sign conflicts with lower MRS Glx. k_Cy reflects a cytokine level, not the gain. No number is defensible, and the one parameter with a direction (V_G) is the one whose outcome would be decided by an arbitrary magnitude relative to its class boundary (threshold analysis).

### Schizophrenia-inspired
**Keep equal to Reference.** V_G is contradictory (null function vs down mRNA vs up astrocyte profile); k_Cy is medication-dependent and disputed across syntheses; s_M is a subgroup transcript. Nothing defensible.

### ADHD-inspired
**Keep equal to Reference.** Every cell is E. No human quantitative glial measurement exists, and the dopamine findings map to no adjustable parameter.

## Is it acceptable for profiles to be identical?

Yes, and here it is the correct scientific position. The task's own framing is that the goal is not to force different numbers. Identical profiles honestly represent "no defensible parameter change yet", and the existing profile metadata already states that identical outputs do not establish biological equivalence.

## Can the sliders still support exploratory experiments?

Yes, with labelling. The sliders can be used for **exploratory, clearly-labelled** parameter experiments (Custom Brain), provided:
- a slider combination is never presented as a real disorder profile;
- runs that cross a class boundary (V_G, K_G, k_Ad, k_off, k_Cy, M_bias) report which side they land on;
- confounded sets are moved together (V_G with K_G; eta2 with lambda2; k_Cy with k_off);
- the directional-only findings (V_G down in MDD; s_M down in a BD subgroup) may motivate an *exploration direction*, labelled as a hypothesis, never as a calibrated value.

## Summary

All four disorder-inspired profiles should remain equal to Reference at this stage. The sliders remain available for labelled exploration, not for disorder claims.

# Calibration decision report

Research only. No engine, equation, parameter, profile, config, UI, or saved experiment was changed; nothing was committed. This stage re-opened the "evidence insufficient" conclusion with a verification-first literature search across BD, MDD, schizophrenia, and ADHD, and reassessed all 68 disorder–parameter cells.

## Headline result

**No disorder–parameter cell reaches class A or B. No defensible numerical change can be assigned to any of the four disorder-inspired profiles on any of the 17 parameters.** All four remain identical to the Reference.

Reassessed 68-cell distribution (post-audit correction): **E = 61, D = 6, C = 1, B = 0, A = 0.**
(Prior stage was E = 58, D = 4, C = 6. The net shift is toward *less* support, after verification demoted C cells and re-sourced others. The independent audit then corrected two over-generous cells — MDD s_M C→D and MDD kappa1 C→E — for internal consistency; the earlier interim distribution was E = 60, D = 5, C = 3. See `../disorder_specific_parameter_calibration_audit/`.)

## Answers to the ten questions

1. **BD — any defensible numerical change?** No. Every cell is E except k_Cy (D, focal PET up vs postmortem no-activation). The prior C ratings for s_M, eta1, kappa1 were downgraded to E (the s_M "transcript down" claim was not in the cited paper; the plasticity claims were qualitative and unverifiable).
2. **MDD — any?** No. V_G is directional only (expression down ≠ uptake; sign conflicts with MRS Glx); s_M contradictory (TSPO ≠ sensing capacity and in-vivo TSPO up vs postmortem homeostatic, D); k_X7 contradictory (D); kappa1 unsupported (reward imaging/behavior ≠ a D1 gain, E, matching eta1). No magnitude anywhere.
3. **Schizophrenia — any?** No. V_G contradictory (null functional uptake vs down mRNA vs up astrocyte profile); s_M contradictory (homeostatic-marker loss without activation; heterogeneous TSPO); k_Cy medication/state-dependent. Dopamine elevation is robust but maps to no adjustable parameter.
4. **ADHD — any?** No. All 17 cells are E. The best ADHD biology (striatal/accumbens DAT) maps to no adjustable parameter and its direction flips with stimulant history; glutamate/cytokine data are concentrations (and cytokines are *lower*), not rates/gains.
5. **Which exact parameters qualify for A or B?** None, for any disorder.
6. **What numerical values/ranges are supported?** None. No value or range meets the standard; `proposed_profile_parameter_values.csv` keeps every disorder value equal to the Reference, marked `not_calibrated`.
7. **Which parameters remain directional / contradictory / unsupported?**
   - Directional (C): MDD V_G only — process-adjacent (glutamate-transporter expression direction), explicitly non-numeric.
   - Contradictory (D): BD k_Cy; MDD s_M; MDD k_X7; SCZ V_G, s_M, k_Cy.
   - Unsupported (E): the remaining 61 cells, including all 17 for ADHD.
8. **What evidence would calibrate the rest?** Highest-value first:
   - A physical reference concentration **Gref** and a **model-hour-to-real-time mapping** (unblocks every rate parameter).
   - A striatal, astrocyte-specific glutamate-uptake curve across ≥2 concentrations spanning the saturation knee, in absolute units, with resting ambient glutamate in the same tissue at rest (U=1) — to place V_G and K_G jointly.
   - An independent uptake-capacity measurement during the assay — to break the V_G·U confound.
   - Functional (not expression) disorder-specific striatal measurements, subgroup/state/medication-resolved — to turn a direction into a magnitude.
   - CNS cytokine/reactivity *rate* measurements (not levels) — for k_Cy/k_off, which also need q_M/k_C unfrozen to be identifiable.
   - A redesign would be needed before eta2/lambda2 could be set separately (exact degeneracy) or before dopamine evidence (SCZ, ADHD) had any adjustable target (frozen coupling).
9. **Are the five profiles scientifically ready for disorder-specific numerical configuration?** No. They are ready only to remain identical to the Reference, with the sliders reserved for clearly-labeled, un-named exploratory experiments. A disorder profile should change only when a process-matched, unit-compatible, identifiable measurement supports a specific value, recorded with its evidence.
10. **Does the answer differ between disorders or parameters?** The *outcome* (no defensible number) is uniform. The *reason* differs: ADHD is a clean evidence gap (all E); BD/MDD/SCZ have directional or contradictory signals that still fail process-match, unit-compatibility, or identifiability. No parameter is close to A/B for any disorder.

## Changes recorded against the prior matrix (all toward verification, none inventing support)
Nine cells changed class relative to the prior matrix (`cross_disorder_parameter_evidence/disorder_parameter_evidence_matrix.csv`):
- BD s_M: C → E (claimed source content not found; likely SCZ misattribution).
- BD eta1, kappa1: C → E (qualitative, source unverifiable).
- SCZ s_M: C → D (postmortem marker-loss-without-activation; TSPO heterogeneous).
- MDD k_Cy: C → E (level cannot identify the gain; recorded as inflammation context only).
- MDD k_X7: E → D (in-vivo PET activation vs postmortem non-activation; contradictory).
- MDD k_off: D → E (no reactivity-decay rate measured; practically confounded with k_Cy).
- MDD s_M: E → D (post-audit correction, item C-1): TSPO does not map to the sensing-capacity parameter and conflicts with postmortem data — contradictory, not directional; matches SCZ s_M = D.
- MDD kappa1: E → (interim C) → E (post-audit correction, item C-2): reward imaging/behavior does not map to the D1 gain; the same evidence rates MDD eta1 = E, so kappa1 = E for consistency. Net class vs the prior matrix: unchanged (E).
- Source re-qualifications (no class change): MDD V_G, SCZ V_G, SCZ k_Cy — sources verified and requalified; Choudary folds demoted to unverified; Sneeboer 2019 corrected from MDD to BD.

The two audit corrections above supersede the interim entry "MDD s_M, kappa1: E → C" from the pre-audit draft of this report.

## Unresolved questions / limits
- Most sources were read at abstract level; several effect sizes (Choudary folds, Howes d, O'Donovan F/P, Holmes TSPO) remain unverified.
- Primary disorder studies on astrocyte calcium, purinergic kinetics, and plasticity rates were largely not found; absence from these searches is not proof of absence.
- Even with better disorder data, the structural confounds (V_G·U, V_G/K_G joint, k_Cy/k_off, eta2/lambda2, r7/k_X7, k_E/k_T) and the missing Gref + time mapping would block most calibrations.

## Recommendation

Keep all four disorder-inspired profiles identical to the Reference. Do not implement any numerical change. The defensible, teachable outcome is a rigorously justified null plus a precise map of the measurements that would be required — stronger science than manufactured disorder differences. Await explicit approval before any profile configuration or software change.

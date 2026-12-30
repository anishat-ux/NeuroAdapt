# Independent audit report — disorder-specific parameter calibration

Adversarial, independent QC of `research/disorder_specific_parameter_calibration/` (all eleven deliverables), tested against the model equations, the registry, the identifiability scripts (re-run), and live DOI resolution. Read-only; the original package was not modified.

## Headline

**The core conclusion survives: no disorder–parameter cell reaches A or B, and all four disorder-inspired profiles should remain identical to the Reference.** The package is honest, well-sourced, and structurally sound. However, **two classifications are internally inconsistent and should be corrected**, and **two change-log entries are mislabeled/undisclosed**. None of these changes the bottom line.

## What holds up (strengths)

1. **Matrix structure:** 68 rows, 12 columns each, 4×17 complete, no duplicates, no malformed/shifted rows, valid classes, every reason populated. Distribution A0/B0/C3/D5/E60 is mathematically correct; transition bookkeeping from the prior matrix balances exactly.
2. **Proposed values:** all 17 parameters present; reference values match the registry exactly; every disorder column equals Reference; all `not_calibrated`; **no numeric change is proposed anywhere.** No structure implies false calibration.
3. **Source verification is accurate and conservative:** every DOI checked resolves to the cited paper; verification levels match what is actually accessible; unverified magnitudes (Choudary folds, O'Donovan F/P, Howes d, Holmes TSPO) are explicitly flagged and not relied on. The **BD microglial misattribution correction** (Méndez-Victoriano 2026 shows no BD transcript decrease; likely a schizophrenia misattribution) is a genuine, valuable fix.
4. **Identifiability:** V_G·U product, V_G/K_G joint (script-confirmed, RMS 3e-4), eta2·lambda2 exact degeneracy (psi2=0 confirmed), r7/k_X7 local near-degeneracy, and k_E/k_T all accurately describe the implemented equations.
5. **Parameter→biology mappings** are described correctly against `equations.py`/`algebra.py` (s_M = sensing gain; kappa1 = D1 gain; k_Cy = feedback gain; calcium observational with rho_A=0; dopamine coupling frozen).
6. **No A/B was manufactured.** Every magnitude-level claim respects process-match and unit-compatibility; the "level ≠ rate/gain," "expression ≠ kinetics," and "animal ≠ human" rules are applied.

## What does not hold up (defects)

### D-1 (substantive) — Two MDD upgrades are inconsistent with the package's own rules
- **MDD s_M: E→C** is not defensible. s_M is a sensing-capacity gain; the cited TSPO-PET is an activation/abundance binding signal (not a sensing capacity) and is contradicted by postmortem data. By the protocol's mapping rule that is **D or E**, not C. The same evidence pattern gave **SCZ s_M = D** and **BD s_M = E** — MDD is the outlier. **Recommend D (preferred) or E.**
- **MDD kappa1: E→C** is not defensible. kappa1 is a D1 potentiation gain; reward BOLD (Keren) and behavioral RL reward sensitivity (Huys) map to neither a rate nor a gain. Decisively, **MDD eta1 is rated E on the same two sources** — so kappa1 = C is internally contradictory. **Recommend E.**
- The package itself concedes (in prose) that both sets of evidence are "process-mismatched" and "explicitly non-numeric," yet still labels them C. The honest flagging mitigates the harm but does not make the class correct.

### D-2 (documentation) — Change log is inaccurate on two cells
- **MDD k_X7** changed **E→D** but is labeled "class unchanged / source re-qualified" in both the CSV tag and the decision report.
- **MDD k_off** changed **D→E** but is tagged `unchanged` and is **absent** from the decision report's change log.
- The total transition count is 9; the report narrates 7 correctly and misstates these 2. Distribution arithmetic is still correct.

### D-3 (wording) — One identifiability claim overstates
- "k_Cy and k_off are jointly confounded — only a combination is observable" overstates: in E6 they enter distinct functional forms (saturable drive vs linear decay), so they are *practically* confounded at steady state, not an exact structural degeneracy like eta2·lambda2. No classification depends on this.

## Three-level distinction (as the task requires)

The package correctly keeps these separate, and the audit confirms the separation is warranted:
1. **A mechanism differs between diagnostic groups:** genuinely supported for some signals (MDD glutamate-transporter expression down; MDD/SCZ/BD inflammation markers elevated; ADHD/SCZ dopamine altered).
2. **A specific NeuroAdapt parameter differs:** **not** established for any parameter — every candidate is a process/compartment/unit mismatch (expression ≠ V_G kinetics; TSPO ≠ s_M; cytokine level ≠ k_Cy gain; DAT/dopamine → frozen coupling).
3. **The magnitude of a parameter difference is estimable:** **not** for any cell — blocked by missing Gref + time mapping and by the identifiability confounds, independent of evidence quality.

No parameter reaches level 2, so none can reach A/B. This logic is sound.

## Answers to the final-report questions

1. **Does the conclusion survive independent review?** Yes. No A/B; all four profiles should stay identical to Reference.
2. **Any A/B justified?** No. None exists and none should be created.
3. **Are the two MDD increases justified?** No. MDD s_M → should be **D** (or E); MDD kappa1 → should be **E**. Both are inconsistent with the package's own mapping rule and with how identical evidence was treated elsewhere (SCZ s_M = D; MDD eta1 = E).
4. **Are the matrix/CSV files structurally correct?** Yes — 68 rows, complete, valid, registry-accurate, no malformed rows, correct distribution; two change-log labels are wrong (traceability only).
5. **Are source-verification descriptions accurate?** Yes — conservative and correct; DOIs resolve; unverified magnitudes flagged; BD misattribution corrected.
6. **Are parameter mappings and identifiability claims correct?** Mappings: yes. Identifiability: yes, except the overstated k_Cy/k_off "exact" wording.
7. **Every correction recommended:** see `correction_recommendations.md` (C-1 s_M→D/E; C-2 kappa1→E; C-3 k_X7 label; C-4 k_off label/disclosure; C-5 k_Cy/k_off wording; C-6 optional M_bias naming).
8. **Should the four profiles remain identical to Reference?** **Yes, unchanged.** Even after the recommended corrections the result is A=0, B=0, no numeric proposal — keep all four equal to the Reference.

## Net effect of recommended corrections

Applying C-1 and C-2 yields A0/B0/**C1/D6/E61** (or C1/D5/E62 if s_M→E). The scientific conclusion is identical; the corrections only restore internal consistency and an accurate change log.

## Change-control confirmation

This audit created only the seven documents in `research/disorder_specific_parameter_calibration_audit/`. No original calibration deliverable, application file, equation, parameter, profile, config, or saved experiment was modified. Scripts were run read-only. Nothing was committed, pushed, stashed, reset, discarded, or deleted.

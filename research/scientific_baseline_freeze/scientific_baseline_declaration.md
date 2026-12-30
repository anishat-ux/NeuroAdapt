# NeuroAdapt scientific baseline declaration

**Status:** FROZEN (authoritative scientific baseline)
**Baseline ID:** NAB-1 (NeuroAdapt Baseline 1)
**Scope:** disorder-specific parameter calibration evidence and the resulting profile configuration.
**Governs:** whether the four disorder-inspired profiles may differ numerically from the Reference.

This document declares the corrected disorder-specific parameter calibration package as the authoritative version of that research. It records what is frozen, the single scientific conclusion it certifies, and the exact artifacts and their content hashes. It changes no model code, equation, parameter, profile, configuration, or saved experiment.

## 1. The conclusion this baseline certifies

**Across all 68 disorder–parameter combinations (4 disorders × 17 adjustable parameters), zero are defensibly calibratable. No disorder-specific numerical parameter value is supported for bipolar disorder, major depressive disorder, schizophrenia, or ADHD. Therefore all four disorder-inspired profiles remain identical to the Reference.**

Corrected 68-cell classification (post-audit): **A = 0, B = 0, C = 1, D = 6, E = 61.**
- A/B (calibratable) = 0 — no cell has process-matched, unit-compatible, identifiable evidence supporting a number.
- C (directional only) = 1 — MDD V_G (glutamate-transporter expression decrease; direction, no magnitude; process-adjacent, not uptake kinetics).
- D (contradictory/context-dependent) = 6 — BD k_Cy; MDD s_M; MDD k_X7; SCZ V_G; SCZ s_M; SCZ k_Cy.
- E (insufficient) = 61 — including all 17 ADHD cells.

This is a **negative / identifiability result**, not a claim that the four disorders are biologically identical. Identical profiles mean "no defensible numbers yet," recorded with the exact measurements that would be required to change that (see §5).

## 2. What is frozen

Frozen as the authoritative baseline (category A + B in the manifest):
- The corrected calibration package: `research/disorder_specific_parameter_calibration/` (11 files), including the 68-cell matrix and the proposed-values table (all disorder values = Reference, every cell `not_calibrated`).
- The independent audit package: `research/disorder_specific_parameter_calibration_audit/` (7 files).

Frozen as dependencies the baseline relies on (category D in the manifest), already under the project's engine freeze:
- `configs/reference.yaml` (SHA-256 in manifest; md5 `3bd485bd24de5430160ef8327dd36dbd`).
- `src/neuroadapt_model/equations.py`, `algebra.py`, `baseline.py`, `registry.py`.

Recorded as consistency-corrected downstream docs (category C in the manifest): the four documents updated to the corrected sub-counts.

The authoritative content hashes are in `baseline_content_manifest.txt`. Integrity is re-checkable at any time with `verify_baseline.sh`.

## 3. What this baseline does NOT claim

- It does **not** claim the model is biologically calibrated or validated.
- It does **not** claim the disorders are biologically equivalent.
- It does **not** convert any directional (C) or contradictory (D) evidence into a parameter value. C and D cells carry **no** number.
- It does **not** freeze the model engine's scientific correctness beyond what prior stages established; it freezes the *calibration decision* and its evidence.

## 4. Certified facts at freeze time (verified this stage)

- `profiles.PRIMARY_KEYS = ('reference','bd_inspired','mdd_inspired','scz_inspired','adhd_inspired')`; each disorder profile has **0 changed settings** vs Reference.
- `disorder_parameter_calibration_matrix.csv`: 68 rows, 4×17 complete, no duplicates/malformed rows, classes {C:1, D:6, E:61}, **0 A/B cells, 0 numeric estimates**.
- `proposed_profile_parameter_values.csv`: 17 parameters, every disorder column equals the Reference value, all rows `status=not_calibrated`.
- Engine frozen-file set: clean against the architecture-start checkpoint.

## 5. The only conditions that would unfreeze a disorder parameter

A disorder profile may depart from the Reference on a specific parameter **only** when that parameter–disorder cell reaches class **A or B** under the recorded standard, which requires all of:
1. a **process-matched** measurement (the measured quantity is what the parameter governs — not a related marker/level/expression);
2. **unit/scale compatibility** with a defensible, written conversion (for the glutamate axis this needs the physical reference concentration Gref and the model-hour-to-real-time mapping, neither of which exists);
3. **mathematical identifiability** in NeuroAdapt (the parameter is not confounded into a single observable — e.g. V_G·U product, V_G/K_G joint, eta2·lambda2 exact degeneracy, k_E with frozen k_T);
4. an explicit numerical value with uncertainty and the calculation, recorded with its sources.

Directional (C) or contradictory (D) evidence never suffices. See `baseline_change_control.md` for the amendment procedure.

## 6. Provenance

- Evidence package: `research/disorder_specific_parameter_calibration/` (verification-first literature review; sources logged with verification level).
- Independent adversarial audit: `research/disorder_specific_parameter_calibration_audit/` (found and corrected two over-generous MDD classifications and two change-log errors; main conclusion survived).
- Corrections applied and downstream materials reconciled before this freeze.

This declaration, the manifest, the change-control policy, the rationale, and the verification script together constitute Baseline NAB-1.

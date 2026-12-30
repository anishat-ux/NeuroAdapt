# Baseline change-control policy (NAB-1)

Governs how the frozen scientific baseline may be read, cited, and amended. Purpose: prevent future work from accidentally treating unsupported disorder-specific values as established, while leaving a clear, honest path to update the baseline if real evidence arrives.

## 1. What the freeze protects

The freeze protects a single decision and its evidence: **no disorder-inspired profile may carry a numerical parameter value different from the Reference unless the governing calibration cell reaches class A or B.** At NAB-1, no cell does, so all four profiles equal the Reference.

## 2. Standing rules for any future work that touches this baseline

1. **Do not present C or D cells as values.** Directional (C: MDD V_G) and contradictory (D: 6 cells) evidence are explicitly non-numeric. They may motivate a *labeled exploration hypothesis* on the Explore page only, never a named disorder profile change.
2. **Do not raise a classification without evidence.** Classifications may be lowered on re-verification at any time; raising a cell (toward support) requires newly located, verified primary evidence that meets the mapping and identifiability tests. This mirrors the discipline already applied in the audit.
3. **Do not quote superseded counts.** The authoritative sub-counts are A0/B0/C1/D6/E61. The earlier A0/B0/C6/D4/E58 (cross_disorder matrix) is historical; cite it only as history, dated.
4. **The headline is stable regardless of sub-counts:** "0 of 68 disorder–parameter combinations are defensibly calibrated." Downstream materials should prefer this headline over sub-counts.
5. **No silent edits to frozen artifacts.** Any change to a file listed in the manifest breaks the baseline and requires an amendment (below).

## 3. Amendment procedure (how to produce NAB-2)

A baseline amendment is required to change any frozen artifact or to move a disorder profile off the Reference. Steps:

1. **New evidence dossier.** Add the new primary source(s) with verification level (accessed/read, not recalled), the measured quantity, population, compartment, and units.
2. **Mapping proof.** Show the measurement is process-matched and unit-compatible to the specific parameter, with the explicit conversion (including Gref and the time mapping for the glutamate axis).
3. **Identifiability proof.** Show the parameter is independently identifiable (not blocked by V_G·U, V_G/K_G joint, eta2·lambda2, k_Cy/k_off practical confound, r7/k_X7, or k_E/k_T). Re-run the identifiability scripts.
4. **Reclassification.** Update the governing cell to A or B in a new matrix, with value + uncertainty + calculation. Only A/B cells may yield a number.
5. **Independent re-audit.** An adversarial audit (as for NAB-1) must confirm the reclassification and mapping before any profile changes.
6. **Explicit human approval.** No profile value, configuration, or frozen file changes without the maintainer's explicit go-ahead for that specific change.
7. **New manifest + declaration.** Produce NAB-2 declaration and a fresh content manifest; retain NAB-1 for provenance.

Downgrades (A/B/C/D → lower) and corrections of errors do **not** require a profile change and follow the lighter path used in the calibration-audit stage: document, re-hash, note supersession.

## 4. Integrity verification

`verify_baseline.sh` re-hashes every manifest file and reports any mismatch, plus re-checks that all five profiles are identical to the Reference and that the matrix has 0 A/B cells. Run it before any downstream freeze or submission step. A mismatch means an artifact changed and the baseline must be re-declared or the change reverted.

## 5. Change log for this baseline line

| Baseline | Date basis | Summary | Matrix A/B/C/D/E |
|---|---|---|---|
| (pre) cross_disorder matrix | earlier stage | first full 68-cell review | 0/0/6/4/58 |
| (pre) calibration matrix, pre-audit | calibration stage | verification-first re-review | 0/0/3/5/60 |
| **NAB-1** | this freeze | audit-corrected; MDD s_M→D, kappa1→E; change-log fixed | **0/0/1/6/61** |

All lines share the same bottom line: 0 of 68 defensibly calibrated; all four profiles identical to Reference.

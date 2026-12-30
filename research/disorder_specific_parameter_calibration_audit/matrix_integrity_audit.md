# Matrix integrity audit

Independent, programmatic audit of `disorder_parameter_calibration_matrix.csv` and `proposed_profile_parameter_values.csv`. Read-only; the originals were not modified.

## Matrix CSV structure — PASS

Verified with Python's `csv` reader:
- Header: 12 columns (`disorder,parameter,class,direction_if_any,proposed_numeric_estimate,uncertainty_or_range,best_source,source_verification,evidence_type,maps_to_parameter,reason_for_class,change_vs_prior_matrix`).
- **68 data rows**, every row exactly 12 fields (no shifted/truncated/malformed rows; quoting of comma-bearing fields is correct).
- **4 disorders × 17 parameters**, each disorder has all 17; **no duplicate** (disorder,parameter) pairs; **no missing** combinations.
- All `class` values ∈ {C,D,E} (valid); **no empty `reason_for_class`** cell.

## Reported distribution — mathematically correct

Counted independently: **E=60, D=5, C=3, A=0, B=0.** This matches the task's stated matrix (C=3, D=5, E=60) and the decision report's headline. Bookkeeping from the prior matrix (E=58, C=6, D=4) balances exactly through 9 transitions (see change log below): net ΔC=−3, ΔD=+1, ΔE=+2.

## Proposed-values CSV — PASS on structure, with a caveat

- 9 columns, 17 parameter rows, every row 9 fields.
- Reference values match the registry exactly (spot-checked all 17 against `neuroadapt_model.registry`): V_G 60, K_G 0.5, phi_Ca 1.0, tau_Ca 0.05, a_N 3.0, k_E 6.0, k_Ad 12.0, r7 300, s_M 1.0, k_X7 0.5, k_Cy 0.02, k_off 0.1, eta1 0.2, kappa1 1.0, eta2 0.2, lambda2 0.5, M_bias (M) 0.0.
- **Every disorder column equals the reference value for all 17 parameters**; all rows marked `not_calibrated`. No numerical change is proposed anywhere. No A/B evidence exists, so this is correct.
- Caveat (minor): the file lists `M_bias` while the registry symbol is `M` (tier H). The mapping is correct but the name differs from the engine identifier; harmless here, noted for consistency.

Could the structure imply false calibration? No — the explicit `status=not_calibrated` column and identical columns make the "unchanged" state unambiguous.

## Complete change log vs the prior matrix (`cross_disorder_parameter_evidence/disorder_parameter_evidence_matrix.csv`)

Nine cells changed class. The decision report discloses seven of them correctly and **misdescribes two**:

| # | Cell | Prior | New | CSV `change` tag | Decision-report disclosure | Audit note |
|---|---|---|---|---|---|---|
| 1 | BD s_M | C | E | downgraded_C_to_E | "C → E" ✓ | correct |
| 2 | BD eta1 | C | E | downgraded_C_to_E | "C → E" ✓ | correct |
| 3 | BD kappa1 | C | E | downgraded_C_to_E | "C → E" ✓ | correct |
| 4 | MDD k_Cy | C | E | downgraded_C_to_E | "C → E" ✓ | correct |
| 5 | SCZ s_M | C | D | downgraded_C_to_D | "C → D" ✓ | correct |
| 6 | MDD s_M | E | C | raised_E_to_C_flagged | "E → C, flagged" ✓ | **class change; justification disputed (see classification audit)** |
| 7 | MDD kappa1 | E | C | raised_E_to_C_flagged | "E → C, flagged" ✓ | **class change; justification disputed** |
| 8 | MDD k_X7 | E | D | unchanged_source_requalified | listed as "class unchanged" ✗ | **FALSE: class DID change E→D; both the CSV tag and the report call it unchanged** |
| 9 | MDD k_off | D | E | unchanged | not mentioned ✗ | **UNDISCLOSED: class changed D→E; CSV tag says "unchanged"** |

All other 59 cells are unchanged in class.

## Findings

- **M-INT-1 (minor/documentation):** MDD k_X7 is tagged `unchanged_source_requalified` in the CSV and described as "class unchanged" in the decision report, but it changed **E→D**. Mislabel.
- **M-INT-2 (minor/documentation):** MDD k_off changed **D→E** but is tagged `unchanged` in the CSV and is **absent** from the decision report's change log. Undisclosed change.
- Neither affects the final distribution arithmetic (which is correct) nor the bottom-line conclusion (no A/B, no numeric proposals). They are integrity/traceability defects in the change log, not evidence errors.

## Verdict

Structurally the CSVs are sound: correct dimensions, no malformed rows, valid classes, registry-accurate values, and no hidden numerical changes. The distribution is mathematically correct. Two class transitions (k_X7, k_off) are mislabeled/undisclosed in the change log and should be corrected for an accurate audit trail.

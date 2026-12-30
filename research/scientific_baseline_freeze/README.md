# Scientific baseline freeze — NAB-1

This directory formally freezes the corrected disorder-specific parameter calibration research as NeuroAdapt's authoritative scientific baseline (**NAB-1**). It is governance and documentation only: no model code, equation, parameter, profile, configuration, or saved experiment was changed to create it.

## Contents

| File | Purpose |
|---|---|
| `scientific_baseline_declaration.md` | The declaration: what is frozen, the single conclusion certified (0 of 68 calibratable; profiles identical), scope, and unfreeze conditions. |
| `why_profiles_remain_identical.md` | Durable scientific rationale for the identical profiles, for a future maintainer or judge. |
| `baseline_change_control.md` | Rules for reading/citing the baseline and the amendment procedure to produce NAB-2 if real evidence arrives. |
| `baseline_content_manifest.txt` | SHA-256 hashes of every artifact in the baseline (trust anchor). |
| `verify_baseline.sh` | Read-only integrity check: re-hashes the manifest and re-checks profiles/matrix/proposed-values. |
| `README.md` | This index. |

## The one-line conclusion

Across all 68 disorder–parameter combinations, **0 are defensibly calibratable** (A=0, B=0, C=1, D=6, E=61); the four disorder-inspired profiles therefore **remain identical to the Reference**. This is a documented negative/identifiability result, not a claim of biological calibration or of disorder equivalence.

## How to check the baseline is intact

From the repository root:

```
sh research/scientific_baseline_freeze/verify_baseline.sh
```

Exit 0 and "BASELINE NAB-1 INTACT" means every frozen artifact matches its recorded hash and the certified facts still hold. Any mismatch means an artifact changed: either revert it or follow the amendment procedure in `baseline_change_control.md`.

## Relationship to other stages

- Evidence: `research/disorder_specific_parameter_calibration/` (the frozen package).
- Independent audit: `research/disorder_specific_parameter_calibration_audit/`.
- Downstream materials (final submission, poster, rehearsal) use the stable headline "0 of 68 defensibly calibrated"; the specific sub-counts were reconciled to A0/B0/C1/D6/E61 before this freeze.

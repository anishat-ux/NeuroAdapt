# Five-profile preset audit

Read-only. No profile was altered.

## Do all five profiles exist and are they selectable?

**Verified — yes.**
- Preset files on disk: `profiles/primary/{reference,bd_inspired,mdd_inspired,scz_inspired,adhd_inspired}.json` (5 files).
- `profiles.PRIMARY_KEYS = ('reference','bd_inspired','mdd_inspired','scz_inspired','adhd_inspired')`; `load_primary_all()` returns all five.
- UI: `app/views/saved_experiments.py` `_options()` lists all five primaries plus Custom Brain in the `se_profile` selectbox; `run_all_primary()` runs all five.

## Does each profile currently match the Reference?

**Verified — yes, all four disorder profiles are identical to the Reference.**
- Live check this stage: `load_primary_all()` → each disorder profile `changed_settings = 0`.
- Five-run test this stage: every experiment recorded `changed_vs_reference = 0`.
- NAB‑1 verifier: "all 5 identical to Reference (0 changed settings)"; proposed-values table all `not_calibrated`.

## Are the five independently identifiable despite identical values?

**Verified — yes.** Each profile keeps a distinct `key`, `name`, and `kind`, and each saved experiment records `profile: {key, name, kind, hypothetical, parameterized}`. Identity is carried by metadata, not by parameter differences — so the five remain distinguishable in lists, results, and comparison even while numerically identical.

## Does the interface communicate exploratory status?

**Verified (code-level):**
- Every non-Reference profile is `hypothetical=True` and `parameterized` is `False` when no value differs (`parameterization_status`: "unparameterized: every value equals the Reference").
- `profiles.validate()` enforces that every non-Reference profile is hypothetical, and **refuses diagnosis words in Custom Brain names** (`_DIAGNOSIS_WORDS`).
- `Profile.to_dict()` emits `clinically_validated: False` and a `parameterization_status` string for display.
- The disorder names carry "-inspired" in `PRIMARY_KEYS`/filenames.

## How future evidence-supported values could be introduced without breaking NAB‑1

The architecture already supports this cleanly:
- Disorder profiles are JSON files (`profiles/primary/*.json`) separate from the frozen `reference.yaml`. A future evidence-supported value would edit a disorder JSON's `parameter_settings`, flipping that profile to `parameterized=True` with a `value_basis`/`confidence`/`evidence` annotation (fields already present in the schema and surfaced in `saved_experiments.py`).
- Per NAB‑1 change-control, such a change requires a calibration cell to reach class A/B, an independent re-audit, and explicit approval — and does **not** touch the Reference.

## Status classification

- **Verified existing:** five presets exist, selectable, independently identifiable; all four disorder profiles identical to Reference; exploratory status enforced in code; a non-destructive path exists to add evidence-based values later.
- **Partially implemented / to confirm at implementation:** that the on-screen disorder labels and caveats read exactly as intended for judges (wording only).
- **Do not:** invent disorder-specific values or make any profile appear calibrated.

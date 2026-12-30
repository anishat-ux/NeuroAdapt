# Reference baseline audit

Read-only. Reference parameter values were not changed.

## Is the Reference the central baseline, used consistently?

**Verified — yes.** Evidence from source:

- `app/core/profiles.py`: `REFERENCE_KEY = "reference"`, `PRIMARY_KEYS = ('reference','bd_inspired','mdd_inspired','scz_inspired','adhd_inspired')`. `load_reference()` builds the Reference from `reference_values()` (the registry defaults) with `hypothetical=False`; it is the only non-hypothetical profile.
- `profiles.save_primary()` **refuses to write the Reference** (`"the Reference profile is locked and cannot be saved"`), and refuses it via `is_reference`/`REFERENCE_KEY`.
- `app/core/experiment_store.run_all_primary()` reloads the Reference from its saved file and **guards its content hash** before and after a batch (`"the Reference configuration does not match its frozen hash"`, `"the Reference changed during the batch"`), and checks `engine.config_hash == eb.FROZEN_CONFIG_HASH`.
- `app/core/comparison.py`: `build_set()` designates the Reference experiment as the comparison reference (`ref`), and `difference()`/`comparison_rows()` compute disorder-vs-Reference deltas.
- `app/core/controls.py`: model-parameter controls default to the registry (Reference) values; a hypothetical altered condition perturbs *from* the Reference.
- `configs/reference.yaml` md5 `3bd485bd24de5430160ef8327dd36dbd` — unchanged (see repository audit).

## User-facing name vs scientific caveat

- The profile's stored display name comes from `profiles/primary/reference.json` and is rendered in the dropdown. The requested communication — **"Reference — Typical (Normal) Neural-System Baseline"** — is a labeling choice. **Partially implemented / to verify at implementation time:** the code consistently frames the Reference as a *mathematical baseline* (profile kind `reference`, `clinically_validated: false`), and the UI/tutorial repeatedly state it is "not a biologically normal human brain." Whether the exact phrase "Typical (Normal) Neural-System Baseline" appears verbatim should be set in `profiles/primary/reference.json`'s `name`/`description` at implementation, keeping the caveat ("mathematical baseline, not a validated healthy brain") adjacent.
- **Scientific distinction preserved:** `Profile.to_dict()` emits `clinically_validated: False`; the Reference is `hypothetical=False` but never labeled biologically validated. Good.

## Status classification

- **Verified existing:** Reference is the central, consistently-used baseline; it is locked against modification; comparison and batch logic treat it as the reference; config is frozen and unchanged.
- **Partially implemented:** the precise requested display string "Typical (Normal) Neural-System Baseline" — present in spirit (mathematical baseline framing) but the exact wording should be confirmed/set in `reference.json` without changing any parameter value.
- **Do not:** change Reference parameter values, recalibrate, or overwrite `reference.yaml`/`reference.json` values. Only the display `name`/`description` text may be adjusted at implementation, with the caveat retained.

# Parameter slider and Custom Brain audit

Read-only. No bounds or values changed.

## Coverage of the 17 adjustable parameters

The required set: `V_G, K_G, phi_Ca, tau_Ca, a_N, k_E, k_Ad, r7, s_M, k_X7, k_Cy, k_off, eta1, kappa1, eta2, lambda2, M_bias`.

**Verified — all 17 are controllable, via two surfaces:**
- **16 model parameters** have Explore/altered-condition controls in `app/core/controls.py` `CONTROLS` (one `Control` each for V_G, K_G, phi_Ca, tau_Ca, a_N, k_E, k_Ad, r7, s_M, k_X7, k_Cy, k_off, eta1, eta2, kappa1, lambda2). An assertion locks the catalogue to the engine whitelist: `assert MODEL_CONTROL_PARAMS == eb.ADJUSTABLE_MODEL_PARAMS`.
- **M_bias (`M`)** is deliberately **not** in the Explore catalogue. It is the abstract circuit-bias knob (registry tier H), adjustable **only** for Custom Brain (`Profile.allows_m_bias`) and in the Experiments page (`app/views/experiment.py`, "circuit-bias-only perturbation"). `saved_experiments.py` exposes its slider only when `allows_m_bias` is true and states "M_bias = 0 in all five primary profiles; adjustable in Custom Brain only."

This is a **design choice, not a defect**: M_bias is an abstract perturbation, kept out of the standard Explore sliders and confined to researcher-defined Custom Brains. Flagged so implementation keeps the distinction explicit.

## Bounds, units, descriptions

**Verified:**
- `controls.Control.bounds` reads `REGISTRY[param].sample_range`; `is_int` from the registry; slider positions from `options()` (log/linear per `scale`, always including the default and documented preset/protocol values).
- Units and descriptions come from the registry via `app/ui/param_ui.py` (`slider_label`, `under_slider`) using `app.core.mathtext` (KaTeX), e.g. "Astrocytic glutamate uptake capacity ($V_G$, h⁻¹)".
- `controls.fixed_parameters()` renders a table marking each parameter "adjustable (altered condition)" vs "fixed (frozen default)" with Reference value and value-used.

## Values passed correctly into the simulation

**Verified:** `controls.build_request()`/`RunRequest` route UI values into `engine_bridge.run`; `engine_bridge` rejects any override not in `ADJUSTABLE_MODEL_PARAMS` (`bad = [...]` check). In Reference mode, model values and M_bias are ignored (frozen). The five-run and 126-test checks exercised these paths.

## Custom Brain save/run and overwrite protection

**Verified — strong protection:**
- `profiles.save_custom()` **refuses** a name whose slug collides with `PRIMARY_KEYS` or `CUSTOM_BRAIN_KEY` ("reserved for a primary profile"), and refuses an existing custom name unless `overwrite=True`.
- `save_primary()` **refuses the Reference entirely** and requires explicit `confirm_overwrite` for other primaries, archiving the prior file to `history/` first.
- Custom names with diagnosis words are refused (`_DIAGNOSIS_WORDS`).
- A Custom Brain runs through the same `run_experiment()` path and saves as an independent record (`kind="custom"`, `comparison_group="exploratory"`).
- **Saving a Custom Brain cannot overwrite an official profile** (different directory `_custom_dir` vs `_primary_dir`, plus the key-collision guard).

## Return to original preset without losing it

**Verified:** `saved_experiments.py` `_reset(sel)` reloads the saved preset into the widgets; working edits live only in session state (`_working`), never written unless explicitly saved. A "Modified" warning appears when sliders differ from the saved profile.

## Honesty guard on arbitrary combinations

**Verified:** `param_ui.GROUP_HINTS` and `controls` notes state the identifiability caveats (V_G·K_G coupling, eta2·lambda2 degeneracy, r7/k_X7 near-degeneracy, calcium observational at default). The UI does not claim arbitrary slider combinations represent real brains/disorders.

## Status classification

- **Verified existing:** all 17 parameters controllable (16 Explore + M_bias via Custom Brain/Experiments); registry-sourced bounds/units/descriptions; values routed and validated into the engine; Custom Brain save/run independent; robust overwrite protection; reset path; honesty caveats.
- **Partially implemented / note:** M_bias has no Explore slider by design — implementation should keep this explicit so the "17 adjustable" claim is not read as "17 Explore sliders."
- **Do not:** change bounds or values.

# Slider range assessment

Scope: an assessment only. No slider was removed, narrowed or changed. Bounds were read from `app/core/controls.py` and the engine registry (`sample_range`, identical to `hard_range`). Class counts come from `slider_grid_classes.csv` (this folder) using the boundaries bisected in `research/threshold_identifiability/threshold_boundaries.csv`. The `M_bias` scan is `mbias_scan.csv`.

## 1. Three kinds of range, kept apart

| Kind | Meaning | What defines it here |
|---|---|---|
| **Computationally permitted range** | Values the code accepts and the engine can attempt | The slider bounds (registry `sample_range`). A value inside it may still give "no stable resting state" and fail at run time |
| **Biologically supported range** | Values a measurement or review justifies | **Empty for every slider.** No source supplies a value, an interval or a conversion for any of the 16 model parameters or for `M_bias` |
| **Exploratory range** | Values useful for mathematical exploration, not claimed to be biological | Not defined by literature. The only objective sub-range available is where the one-parameter model result is still "recovered" (column 5 below). That is a model property, not a plausibility range |

## 2. Coverage

- **All 16 adjustable model parameters and `M_bias` have sliders** in Explore mode and in the profile editor (a code assertion requires `MODEL_CONTROL_PARAMS == ADJUSTABLE_MODEL_PARAMS`). Protocol inputs (amplitude, pulse duration, count, interval, recovery window) are separate controls and are locked to A-secondary for the primary experiments.
- **No neuronal or dopamine-coupling parameter has a slider** (`beta1`, `beta2`, `tau_D`, `kappa_N`, `zeta` and others are frozen). That limits the profiles to glial, purinergic and plasticity parameters plus `M_bias`.
- **Sliders are discrete.** Each has 41 to 44 positions (log-spaced for the nine log-scale parameters) and always includes the Reference value.

## 3. Bounds, what they are, and where the model changes class

"Class" below is the label for one-parameter moves from the Reference on the primary protocol, using the combined label from the threshold analysis (`recovered`, `persistent`, `invalid` = no stable resting baseline, so no run).

| Slider (label) | Bounds (Reference) | Scale | Where the bounds come from | Biologically supported range | Recovered sub-range (model property) | Slider positions: recovered / persistent / invalid |
|---|---|---|---|---|---|---|
| `V_G` (mxG) | 20 – 100 (60) | lin | Registry sampling window, tier E, class X | None | 55.26 – 100 | 24 / 9 / 9 |
| `K_G` (Gu_hS) | 0.2 – 2 (0.5) | lin | same | None | 0.2 – 0.747 | 14 / 28 / 0 |
| `phi_Ca` | 0 – 2 (1) | lin | same, tier L | None | all | 42 / 0 / 0 |
| `tau_Ca` | 0.02 – 0.5 (0.05) | log | same | None | all | 42 / 0 / 0 |
| `a_N` | 0 – 10 (3) | lin | same | None | all | 41 / 0 / 0 |
| `k_E` | 2 – 20 (6) | log | same | None | all | 42 / 0 / 0 |
| `k_Ad` | 2 – 30 (12) | log | same | None | 2 – 20.65 | 36 / 6 / 0 |
| `r7` | 3 – 3000 (300) | log | same; normalized ratio, structural set {3, 30, 300, 3000} noted | None | 10.13 – 3000 | 34 / 7 / 1 |
| `s_M` | 0 – 1.5 (1) | lin | same | None | all | 44 / 0 / 0 |
| `k_X7` | 0 – 2 (0.5) | lin | same | None | all | 42 / 0 / 0 |
| `k_Cy` | 0 – 0.2 (0.02) | lin | same, value class C (constrained by a validity condition) | None | 0 – 0.0474 | 11 / 11 / 20 |
| `k_off` | 0.02 – 0.5 (0.1) | log | same | None | 0.0669 – 0.5 | 26 / 14 / 1 |
| `eta1` | 0.02 – 1 (0.2) | log | same | None | all | 42 / 0 / 0 |
| `eta2` | 0.02 – 1 (0.2) | log | same | None | all | 42 / 0 / 0 |
| `kappa1` | 0 – 3 (1) | lin | same | None | all | 42 / 0 / 0 |
| `lambda2` | 0 – 1 (0.5) | lin | same | None | all | 41 / 0 / 0 |
| `M_bias` | −1 to +1 (0), step 0.05 | lin | App design; abstract device | None | −1.00 to about +0.11 | 23 / 17 / 1 |

**Are the bounds scientifically defensible?** No bound is defended by a literature range. The registry calls the bounds sampling and validation windows. Several are multiples of the placeholder Reference (for example `k_E` 2–20 around 6, `k_Ad` 2–30 around 12). They serve as computational safeguards and for sensitivity sampling. A few look structural: `r7`'s four-value structural set, and `k_Cy` carrying a validity-constraint class. I found no document that justifies any bound biologically, and the previous analyses did not set any.

## 4. Abrupt transitions

Six model sliders and `M_bias` cross a class boundary inside their range.

| Slider | Boundary (A-secondary) | Nearest slider positions either side | Notes |
|---|---|---|---|
| `V_G` | 55.2649 (and 37.3243 invalid below) | 54.0 persistent; 56.0 recovered | Reference only 7.9% away. Peak stress jumps from about 0.2 to about 42 |
| `K_G` | 0.746716 | 0.74 recovered; 0.785 persistent | |
| `k_Ad` | 20.6491 | 19.99 recovered; 21.39 persistent | |
| `k_off` | 0.0668539 (and 0.0200081 invalid below) | 0.0617 persistent; 0.06687 recovered | The 0.06687 position is 2.3e-4 relative above the boundary |
| `k_Cy` | 0.0474406 (and 0.1000015 invalid above) | 0.045 recovered; 0.05 persistent | 20 of 42 positions invalid |
| `r7` | 3.00589 and 10.1302 | 10.05 persistent; 11.94 recovered | Low values only |
| `M_bias` | between +0.10 and +0.15 (about +0.109) | +0.10 recovered; +0.15 persistent | +1.00 invalid |

These transitions are discontinuous in the outcome (stress jumps about 180-fold), not gradual. On the recovered side near a boundary, recovery time grows by about 16–18 h per decade of distance, so a value very close to a boundary can be recovered but slow.

I ran the slider positions nearest to each boundary through the app's request path. Recovered positions had recovery times of 233 to 295 h (Reference 217.7 h) and were not censored within the 336 h window. The k_off 0.06687 position, closest to a boundary, recovered in 266 h. No slider position falls in the "recovered (slow)" band, which appears only within roughly 1e-7 to 1e-8 relative distance of a boundary.

## 5. Censored, non-recovering, invalid and persistent results

- **Invalid (no run):** the app reports "no stable low-stress no-input baseline" and does not draw curves. This occurs at low `V_G` (≤ 35), `r7` = 3, `k_off` = 0.02, high `k_Cy` (above 0.1) and `M_bias` = +1.00. 14 of 385 one-parameter points were invalid. Invalid is a model-validity condition (the resting state the protocol starts from does not exist), not a biological outcome.
- **Persistent:** the run completes, stress stays high, recovery is censored. The app labels the end state; it does not show a pre-run warning.
- **Censored recovery within the recovered class:** none found at slider positions.
- Warnings in my test runs: none were raised for persistent results (the warning list was empty).

## 6. Combinations that are mathematically valid and biologically unsupported

Every combination inside the bounds is valid in the sense the engine accepts, and none has a biological basis. Specific concerns:

1. **Combining sliders crosses boundaries that one slider does not.** On a coarse `V_G` × `K_G` grid (13 × 21 = 273 points, step 4 in `V_G`), only 131 are recovered, 63 persistent and 79 invalid. The `V_G` boundary also moves by up to ±12.7% with `k_Ad` and `k_off` (`V_G` boundary shifts at ×0.5/×2: `k_Ad` −8.6%/+11.1%, `k_off` +12.7%/−10.7%, `k_Cy` −2.4%/+6.1%). Moving several sliders in a "plausible" direction can therefore change class even when each alone does not.
2. **Pairs that cannot be told apart.** `eta2` with `lambda2` (exact), `k_E` with `s_M`, `k_Cy` with `k_off`, `V_G` with `K_G`, `r7` with `k_X7` (local). A slider setting that differs in two members of a pair may produce a trajectory that a single-parameter change reproduces.
3. **Sliders with no effect on the headline outcomes.** `phi_Ca`, `tau_Ca`, `eta1`, `eta2`, `kappa1`, `lambda2`, `r7`, `k_X7` leave stress, glutamate and (for most) recovery unchanged. A user could move them and conclude nothing changed, or conclude something from a visible change in an own-output trace.
4. **Values the profile code accepts without any basis.** The profile validator accepts any value in bounds as long as it carries `exploratory_assumption` status by default. That is a bookkeeping safeguard, not a scientific one.

## 7. Which sliders can responsibly be used for future modeling

"Responsibly" means: used as labelled exploratory variables, with the class reported, and without claims about a disorder.

| Group | Sliders | Condition |
|---|---|---|
| Use with a class report | `V_G` with `K_G` (jointly), `k_Ad`, `k_off` with `k_Cy` (jointly), `M_bias` | Report which side of each boundary the run is on; do not present as disorder alterations |
| Use for what they can show | `k_E` with `s_M` (jointly), `a_N` | Moderate effects; treat the pair as one effect |
| Use only for their own traces | `phi_Ca`, `tau_Ca` (calcium trace); `eta1`, `kappa1` (W1 and recovery time) | These do not change stress or glutamate |
| Use only as a product | `eta2` with `lambda2` | Never as separate values |
| Low value for exploration near Reference | `r7`, `k_X7` | Negligible effect; low `r7` crosses boundaries |

## 8. Recommendations for the sliders (not applied)

These are options for later decisions. None was implemented.

1. Keep all sliders and bounds as they are for now.
2. Consider a read-only note beside each slider stating "bound is a computational window, not a literature range".
3. Consider a pre-run indication of the boundary location for the six crossing sliders and for `M_bias`.
4. Consider an identifiability note when a user changes `eta2` and `lambda2` at the same time.
5. If narrower exploratory ranges are wanted later, derive them from the model's class boundaries or from measured intervals, and label which one was used.

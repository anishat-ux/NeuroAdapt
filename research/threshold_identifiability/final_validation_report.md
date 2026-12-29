# Final validation of the threshold and identifiability analysis

The approved report (`threshold_identifiability_report.md`) is unchanged. This file adds checks and states two refinements. No equation, profile, parameter value or UI file was changed. Script: `06_final_validation.py`. Outputs: `final_validation_threshold.csv`, `final_validation_vgkg.csv`, `final_validation_rank.csv`.

## 1. Independent threshold verification

Method differs from `03_threshold.py`: the class indicator is peak stress (S_peak < 1 means recovered-like; recovered runs give about 0.22, the other side about 37–46), not the engine's fate classifier. The root finder is `scipy.optimize.brentq` on a ±1 indicator, with different starting brackets (V_G 45–70, K_G 0.3–1.2) and LSODA rtol 1e-9, atol 1e-11. The fate classifier was applied afterward as a cross-check.

| Boundary | Independent root | Reported | Relative difference |
|---|---|---|---|
| V_G | 55.26491117 | 55.26491096 | 3.9e-9 |
| K_G | 0.74671567 | 0.74671568 | 1.9e-8 |

- **Classification transition** [Observed]: the fate classifier agrees with the stress indicator at every tested point on both sides (δ = 1e-3, 1e-6, 1e-9 for both parameters; 1e-11 for V_G): `recovered` where S_peak ≈ 0.22, `persistent` where S_peak ≈ 38–42.
- **Abrupt, not continuous** [Observed]: at δ = 1e-3 to 1e-9 on each side the peak stress stays near 0.22 on one side and 37.8–41.7 on the other. V_G: 0.2194 vs 41.66 (δ 1e-3), 0.22083 vs 40.88 (1e-6), 0.22083 vs 39.09 (1e-9). K_G: 0.21634 vs 41.36 (1e-3), 0.21663 vs 40.41 (1e-6), 0.21663 vs 37.76 (1e-9). The jump (about 180×) does not shrink as the gap closes. The recovered-side recovery time keeps rising (V_G 84 h at 1e-6, 143 h at 1e-9, fate time 199 h at 1e-11).
- **Resolution limit**: at δ = 1e-11 for K_G both sides read persistent. This is the numerical resolution of the root (solvers disagree about the K_G root at the 1e-8 level, see below), not evidence of a continuous transition.
- **Solver and tolerance stability** [Observed]: eight solver settings (Radau 1e-6/1e-8, 1e-8/1e-10, 1e-10/1e-12; BDF; LSODA two tolerances; DOP853 two tolerances). V_G root spread: 55.264905–55.264921, at most 1.75e-7 relative from the reported value. K_G root spread: 0.7467154–0.7467166, at most 1.2e-6 relative. The largest deviations come from the loosest tolerances (Radau rtol 1e-6, DOP853 rtol 1e-8, BDF).

## 2. V_G–K_G relationship

The original fit used 13 K_G points. I re-derived the boundary at 27 new K_G values (K_G 0.21 to 1.95; 13 hand-chosen off-grid values and 14 uniform random draws, seed 20240607), plus the 13 original points. Each is a fresh brentq root with V_G bracket 40–100.

- **Out-of-sample prediction** [Observed]: the reported line V* = 45.369 + 19.693·K_G predicts the 27 new points with maximum absolute residual 0.145 V_G units (0.2% of V*) and RMS 0.092.
- **Refit on all 40 points**: V* = 45.388 + 19.681·K_G; RMS residual 0.090, max 0.166, R² 0.99992. Fit on the 27 new points only: 45.398 + 19.674·K_G.
- **Not exactly linear** [Observed]: a quadratic fit lowers the RMS residual to 0.032 (max 0.064) with a small curvature term (0.32·K_G²). The relationship is a gently curved line. The residuals are small but systematic, so "≈ linear over 0.2 to 2" is the accurate wording and no exact combination is implied.
- **No missed boundaries** [Observed]: a V_G scan with step 1.0 (38–100) at five K_G values (0.2, 0.5, 1.0, 1.5, 2.0) and a K_G scan with step 0.01 (0.2–2.0) at three V_G values (50, 60, 80) each show exactly one sign change, at the expected location (for example V_G 55–56 at K_G 0.5, K_G 0.74–0.75 at V_G 60). A narrower window than the scan step cannot be excluded.
- Range tested: K_G across the whole slider range (0.2 to 2.0), V_G 38 to 100. Only A-secondary.

## 3. Structural identifiability: why only the product eta2·lambda2 matters

Equations read from `src/neuroadapt_model/equations.py` (E10) and `algebra.py`:

- `dW2 = eta2·g_C·(P2·(W_max − W2) − Q2·(W2 − W_min)) − (W2 − 1)/tau_W2`
- `P2 = psi2·e2·(1 − s_DA)`
- `Q2 = lambda2·e2·s_DA`

In the Reference, psi2 is "off" (0). Then `dW2 = −(eta2·lambda2)·g_C·e2·s_DA·(W2 − W_min) − (W2 − 1)/tau_W2`. `eta2` and `lambda2` occur nowhere else in the equations (a search of `src/` finds them only here, plus the diagnostic copies in `audit.py` and the `equations.py` flux printout, which are outputs, not dynamics). The baseline is computed at W2 = 1, where dW2 = 0 for any values, so neither parameter enters the resting state. Therefore any pair with the same product gives the identical trajectory of all 12 states and all algebraic outputs. This is exact, and the distance between the Reference and (eta2 ×1.25, lambda2 ÷1.25) is 0 in the saved test.

Three different things are involved here, and they should not be mixed:

| Notion | Meaning | Applies to |
|---|---|---|
| Structural non-identifiability | Different parameter values give identical outputs for every protocol and every output, by the form of the equations | eta2 and lambda2 while psi2 = 0 |
| Practical non-identifiability | Different values give outputs that are distinguishable in principle but closer than the measurement noise | see the noise table below |
| Low sensitivity at the Reference | The derivative of the outputs with respect to the parameter is small at this point; it can be large elsewhere | r7 and k_X7 (and tau_Ca moderately) |

- If psi2 is switched on (it is an app switch and is not adjustable now), `eta2·psi2` and `eta2·lambda2` are two separate combinations. With psi2 fixed, eta2 and lambda2 would then be separately identifiable in principle. This was not tested, since psi2 is off in every primary profile.
- eta1 and kappa1 are *not* degenerate: dW1 has `eta1·(kappa1·e1·s_DA·(W_max − W1) − lambda1·e1·(1 − s_DA)·(W1 − W_min))`, and lambda1 is fixed and nonzero, so the two terms scale differently. Cosine 0.41 in the sensitivity analysis fits this.
- **r7 and k_X7 are not structurally degenerate. They are a low-sensitivity pair.** `x7 = hill2(Nu, K_7)` with `K_7 = r7·K_12`; k_X7 multiplies x7 in dMr. At the Reference r7 = 300, so K_7 is far above Nu and x7 ≈ (Nu/K_7)². Then only k_X7/r7² enters at leading order, and the log-sensitivity of r7 is −2 times that of k_X7 (norm ratio 0.0598/0.0299 = 2.00). The 15th singular value shrinks in proportion to the finite-difference step (2.9e-6 at step 0.005, 1.4e-5 at 0.02, 9.9e-5 at 0.08), so the first-order derivative is exactly collinear and the residual is a second-order effect. The collinearity would break where K_7 is comparable to Nu (small r7). This is the reason the one-parameter scan finds a boundary at r7 ≈ 3 to 10 but nothing near 300. This corrects the approved report in one respect: it calls r7 and k_X7 "not exactly degenerate", which is correct, but it should say the near-degeneracy is specific to the high-threshold regime of the Reference.

## 3b. Where "14 independent combinations" comes from

- **Observations**: 12 state variables sampled every 0.25 h from 0 to 432.25 h = 1730 time points × 12 = **20,760 observations**.
- **Matrix**: Jacobian of those observations with respect to ln p for the 16 adjustable parameters: **20,760 × 16**. Each entry is a central difference with relative step ±2% (Radau rtol 1e-10, atol 1e-12), divided by the Reference excursion of the state (max |X − X(0)|, floor 1e-6) so that states of different scale count equally. Each column is then scaled to unit length so that parameters are compared by direction, not by size.
- **Rank method**: singular value decomposition; rank = number of singular values with σ_i/σ_1 above a cutoff.
- **Result** [Observed]: normalized singular values σ_i/σ_1: …, 0.043 (11th), 0.021, 0.012, 0.0022 (14th), then 1.4e-5 (15th) and 1.8e-10 (16th). The rank is 14 for any cutoff between 1.4e-5 and 2.2e-3 (tested: 1e-3 and 1e-4). It is 13 at 1e-2 and 15 at 1e-6.
- **Step-size check** (new, `final_validation_rank.csv`): at steps 0.005, 0.01, 0.02, 0.04, 0.08 the rank is 13 / 14 / 14 / 15 at cutoffs 1e-2 / 1e-3 / 1e-4 / 1e-6 for every step. The 14th value is stable (0.0022 to 0.0024). The 16th value reaches rounding level at small steps (1e-16, the exact eta2·lambda2 degeneracy). The 15th value is not stable (2.9e-6 to 9.9e-5), which is why it is classified as a first-order null direction. So "14" = 16 − 1 (eta2·lambda2, exact) − 1 (r7 with k_X7, first-order). It is a statement about first-order sensitivity at the Reference, with a cutoff range stated above; it is not a count of parameters that could be estimated from data.
- The 14 directions are not equally strong: σ_14/σ_1 = 0.002, so the weakest identifiable direction (essentially k_E versus s_M) is about 450 times less visible than the strongest.

**Practical identifiability** (new). Using the raw sensitivity matrix (not column-normalized), noiseless-model Fisher-style estimate with independent Gaussian noise of size f × (Reference excursion of each state) on every sample. The 2 structural directions are excluded. [Numerical, idealized: independent noise, perfect model, 20,760 samples.]

| Noise f | Directions with SE < 0.1 in ln p | < 1 | < 10 |
|---|---|---|---|
| 10% | 10 | 13 | 14 |
| 1% | 13 | 14 | 14 |
| 0.1% | 14 | 14 | 14 |

Joint standard errors (in ln p) at 1% noise: V_G 3.5e-4, K_G 1.7e-3, k_Ad 1.2e-4, eta2 and lambda2 5.4e-4 for the product only (the pair is not separable), k_E 5.1e-3, s_M 1.2e-2, k_Cy 1.5e-2, tau_Ca 3.5e-2, r7 0.31 and k_X7 0.16 (both essentially unconstrained). At 10% noise r7 and k_X7 have SE above 1, and k_Cy, s_M, tau_Ca between 0.1 and 0.35.
Caveat: the joint SE in the table for eta2 and lambda2 is for the pseudo-inverse solution, which assigns the identifiable product, not each parameter. Real data would have correlated noise, missing states, a different sampling grid and model error, none of which are included. [Unsupported] These numbers do not say what could be estimated from experiments.

## 4. Reproducibility

All five analysis scripts were rerun from a clean copy (`/tmp/repro`, symlinked to the unchanged `app`, `src`, `configs`, `profiles`) with the original CSV and JSON outputs deleted first. The originals in `research/` were not overwritten.

| File | Rows | Result of rerun versus saved |
|---|---|---|
| `one_parameter_sensitivity.csv` | 385 | all 28,105 cells identical |
| `one_parameter_summary.csv` | 16 | all cells identical |
| `threshold_scan.csv` | 276 | all cells identical |
| `threshold_boundaries.csv` | 44 | all cells identical |
| `parameter_interactions.csv` | 607 | all cells identical |
| `identifiability_results.csv` | 241 | all cells identical |
| `baseline.json` | | identical except wall-clock times and git metadata (commit string, uncommitted count) |

Identical means the string in every cell is the same, so trajectory hashes, boundaries and ranks reproduce bit for bit on this machine. No cell in any CSV is NaN or infinite. Run times: 01 0.2 min, 02 0.8 min, 03 3.9 min, 04 8.1 min, 05 2.5 min (6 workers).
Limits: same machine, Python 3.12.16 and library versions. The hashes were recorded on Python 3.13.7, and the earlier hash audit found them equal here as well, but a different platform is untested.

## 5. Changes in this validation step

- New analysis script and outputs only (`06_final_validation.py`, three `final_validation_*.csv`, this file).
- `.gitignore`: one comment line and one pattern appended (see the final message). The PDF's SHA-256 (`930bc96f…05e65`), size (675,470 bytes) and modification time are unchanged.
- The frozen 83-file check shows no difference.

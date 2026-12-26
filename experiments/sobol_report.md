# Sobol analysis in the transformed admissible space (Decision 4): feasibility report

Config hash `57c5fec3b47f18f3...`. Equations and defaults unchanged. Exploratory model; no biological claim.

**Interpretation (mandatory).** Any index produced by this design is a sensitivity WITHIN THE TRANSFORMED ADMISSIBLE SPACE defined below. It is not a sensitivity across the original registered ranges, because C_S and f_conv are drawn conditionally on other parameters, which changes their marginals and induces dependence. The Reference is a mathematical reference condition, not a biologically established typical neural system.

## 1. Transformation

- `f_conv = 0.2 + u_f (f_max - 0.2)`, `f_max = min(0.9, k_E (1 + eps_M Mp0) / k_Ad)`; guarantees xi = f_conv k_Ad / [k_E (1 + eps_M Mp0)] <= 1.
- `C_S = C_lo + u_C (2.0 - C_lo)`, `C_lo = max(0.1, Cy0)`; guarantees C_S >= Cy0 (so S0 = 0).
- `u_f`, `u_C` ~ U[0,1] independent; Mp0, Cy0 come from the calibration of the OTHER sampled parameters (neither depends on C_S or f_conv). All other parameters keep their registered ranges and scales.
- Empty interval (f_max < 0.2, or Cy0 > 2): the draw is INVALID and recorded with its reason.

## 2. Plain Monte Carlo (10000 unit rows, seed 20261224, D = 71)

| class | count |
|---|---|
| valid_quiescent | 2978 (29.8%) |
| valid_non_quiescent | 3919 (39.2%) |
| rejected_empty_interval_C_S | 2706 (27.1%) |
| rejected_empty_interval_f | 397 (4.0%) |
| rejected_params | 0 (0.0%) |
| rejected_calibration | 0 (0.0%) |
| **total** | 10000 |

Invalid fraction: **31.0%** (pre-specified threshold 2%).
- `rejected_empty_interval_C_S`: Cy0 > 2 (Cy0 median 4.21, range 2-22.6); baseline Mr0 of these draws: median 0.598.
- `rejected_empty_interval_f`: f_max < 0.2 (f_max median 0.156, min 0.0769).
- Largest |Spearman| of base parameters with the C_S-rejection indicator: k_C -0.51, q_M +0.34, k_off -0.25, k_Cy +0.19, K_c -0.10, k_Ad -0.04, r7 -0.04, k_E +0.03.
- Largest |Spearman| with the f-rejection indicator: k_Ad +0.28, k_E -0.27, eps_M -0.10, s_M -0.09, k_off -0.03, K_12 +0.02, U_max -0.02, iota_C -0.02.

Among valid draws: non-quiescent 3919 / 6897 (56.8%); these stay in and are flagged.
Constraint checks over valid draws: max xi = 0.999972 (<= 1), min(C_S - Cy0) = 0.000102 (>= 0).

## 3. Marginals of the transformed parameters (valid draws) vs registered ranges

| parameter | registered range | min | 5% | 25% | median | 75% | 95% | max |
|---|---|---|---|---|---|---|---|---|
| f_conv | 0.2-0.9 (uniform: median 0.55) | 0.2 | 0.215 | 0.304 | 0.461 | 0.657 | 0.848 | 0.9 |
| C_S | 0.1-2 (uniform: median 1.05) | 0.1 | 0.284 | 0.828 | 1.33 | 1.72 | 1.95 | 2 |

## 4. Induced dependence (Spearman, valid draws)

| f_conv vs | rho | | C_S vs | rho |
|---|---|---|---|---|
| k_E | +0.205 | | r7 | -0.060 |
| eps_M | +0.072 | | k_X7 | +0.016 |
| k_Ad | -0.256 | | k_Cy | +0.083 |
| s_M | +0.071 | | k_off | -0.133 |
| K_12 | -0.015 | | q_M | +0.149 |
| nu | -0.028 | | k_C | -0.107 |
| r7 | +0.014 | | K_c | -0.085 |
| k_X7 | +0.002 | | K_12 | -0.027 |
| k_Cy | +0.003 | | s_M | +0.009 |
| k_off | +0.014 | | nu | +0.006 |
| q_M | -0.020 | |  | |

Under independent sampling these would be ~0 (approximate 95% null band |rho| < 0.024 at n = 6897). Values outside the band are dependence induced by the transformation (and, for C_S, by conditioning on validity).

## 5. Saltelli designs (mapped only; no ODE evaluation)

Saltelli with calc_second_order = False uses N (D + 2) rows in N blocks of D + 2 = 73 rows; one invalid row makes its block unusable.

| N | seed | rows | invalid | invalid % | complete blocks / N |
|---|---|---|---|---|---|
| 64 | 64064 | 4672 | 1529 | 32.7% | 18 / 64 |
| 32 | 32032 | 2336 | 797 | 34.1% | 7 / 32 |

## 6. Decision under the pre-specified rule

The invalid fraction (31.0% in plain MC) exceeds the 2 % threshold, so imputation is not permitted and most Saltelli blocks are incomplete. **The Sobol run was not performed.** No indices are reported; no draws were imputed, dropped or re-sampled to force the analysis.

Limitation: after reparameterizing C_S and f_conv, the remaining source of invalidity is the calibrated baseline itself: a large share of draws calibrate to Cy0 > 2 (above the registered upper bound of C_S), and a smaller share have k_E (1 + eps_M Mp0) / k_Ad < 0.2. Neither can be fixed within the authorized transformation. Options requiring a separate decision: (a) Sobol restricted to the valid sub-region via a further transformation of the parameters that set Cy0 (not authorized); (b) a quiescent/valid-only analysis with a different estimator for dependent inputs (e.g. Shapley effects or a given-data method); (c) keeping the existing PRCC results as the global screen.

Outputs: `experiments/sobol_feasibility.json`, `experiments/sobol_mc_draws.csv`. Runtime 8 s.

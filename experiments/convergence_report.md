# Solver convergence study (outcome level)

EXPLORATORY model, frozen parameters. No universal state-level threshold is imposed. Each scientific outcome (positive peaks, stress AUC+, synaptic deviations, residuals, recovery times, censoring) is compared with a tight-tolerance reference; error = |y - y_ref| / max(|y_ref|, outcome floor).

- Config hash `57c5fec3b47f18f3...`
- Reference solution: Radau, rtol 1e-10, atol 1e-12.
- **Acceptance rule:** every outcome error <= 0.001 (10% of the smallest neutral band tested, 1%) and the censoring status agrees for every recovery outcome.

## Reference, n=1 (single input)

Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error 5.51e-11 (worst: res_abs_G), censoring mismatches: none.

| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |
|---|---|---|---|---|---|---|
| Radau | 0.0001 | 6.27e-05 | res_abs_G | yes | 0.06 | 712 |
| Radau | 1e-05 | 1.40e-05 | res_abs_G | yes | 0.08 | 1167 |
| Radau | 1e-06 | 3.32e-06 | W1_D_neg | yes | 0.13 | 1848 |
| Radau | 1e-07 | 1.21e-07 | res_abs_G | yes | 0.16 | 3253 |
| Radau | 1e-08 | 8.80e-09 | res_abs_G | yes | 0.26 | 5623 |
| Radau | 1e-09 | 6.27e-10 | res_abs_G | yes | 0.42 | 9925 |
| Radau | 1e-10 | 0.00e+00 | peak_N1_first | yes | 0.66 | 17058 |
| LSODA | 1e-08 | 8.28e-07 | res_abs_G | yes | 0.08 | 2414 |
| LSODA | 1e-10 | 1.20e-08 | res_abs_G | yes | 0.12 | 4220 |
| BDF | 1e-09 | 9.94e-08 | W1_D_neg | yes | 0.19 | 2965 |
| DOP853 | 1e-08 | 9.55e-07 | W1_D_neg | yes | 0.64 | 28473 |
| DOP853 | 1e-10 | 5.45e-09 | W1_D_neg | yes | 0.98 | 43467 |

## Reference, n=2 (recovers)

Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error 1.59e-08 (worst: W2_D_max), censoring mismatches: none.

| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |
|---|---|---|---|---|---|---|
| Radau | 0.0001 | 7.94e-05 | res_abs_G | yes | 0.09 | 1139 |
| Radau | 1e-05 | 9.55e-06 | S_peak | yes | 0.12 | 1841 |
| Radau | 1e-06 | 2.11e-06 | W2_D_max | yes | 0.16 | 2983 |
| Radau | 1e-07 | 2.41e-06 | W2_D_max | yes | 0.28 | 5250 |
| Radau | 1e-08 | 5.73e-07 | W2_D_max | yes | 0.41 | 9137 |
| Radau | 1e-09 | 3.28e-08 | W2_D_max | yes | 0.64 | 16100 |
| Radau | 1e-10 | 0.00e+00 | peak_N1_first | yes | 1.15 | 27711 |
| LSODA | 1e-08 | 2.37e-07 | W2_D_max | yes | 0.17 | 3999 |
| LSODA | 1e-10 | 2.97e-07 | rec_W2 | yes | 0.15 | 4783 |
| BDF | 1e-09 | 2.69e-07 | W2_D_max | yes | 0.30 | 4739 |
| DOP853 | 1e-08 | 6.12e-06 | S_peak | yes | 0.72 | 31783 |
| DOP853 | 1e-10 | 1.21e-07 | rec_W2 | yes | 1.32 | 51172 |

## Reference, n=3, tau_p=0.25 (recovers)

Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error 8.49e-09 (worst: rec_W2), censoring mismatches: none.

| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |
|---|---|---|---|---|---|---|
| Radau | 0.0001 | 1.28e-04 | res_abs_G | yes | 0.16 | 1499 |
| Radau | 1e-05 | 2.24e-05 | rec_W2 | yes | 0.18 | 2455 |
| Radau | 1e-06 | 2.61e-06 | S_peak | yes | 0.27 | 3939 |
| Radau | 1e-07 | 7.08e-06 | rec_W2 | yes | 0.43 | 6754 |
| Radau | 1e-08 | 7.34e-07 | rec_W2 | yes | 0.65 | 11579 |
| Radau | 1e-09 | 2.13e-07 | rec_W2 | yes | 1.11 | 20258 |
| Radau | 1e-10 | 0.00e+00 | peak_N1_first | yes | 1.70 | 35475 |
| LSODA | 1e-08 | 4.13e-06 | rec_W2 | yes | 0.15 | 5220 |
| LSODA | 1e-10 | 4.10e-07 | rec_W2 | yes | 0.21 | 6687 |
| BDF | 1e-09 | 1.15e-06 | rec_W2 | yes | 0.45 | 6172 |
| DOP853 | 1e-08 | 5.65e-06 | rec_W2 | yes | 0.97 | 34796 |
| DOP853 | 1e-10 | 1.83e-06 | W2_D_max | yes | 1.60 | 54092 |

## Reference, n=5 Experiment B (persistent state)

Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error 8.34e-10 (worst: W2_at_last_pulse_end), censoring mismatches: none.

| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |
|---|---|---|---|---|---|---|
| Radau | 0.0001 | 9.09e-05 | W1_at_last_pulse_end | yes | 0.19 | 1957 |
| Radau | 1e-05 | 2.41e-05 | W1_at_last_pulse_end | yes | 0.25 | 3198 |
| Radau | 1e-06 | 6.64e-07 | W1_at_last_pulse_end | yes | 0.33 | 5263 |
| Radau | 1e-07 | 5.14e-07 | W1_at_last_pulse_end | yes | 0.53 | 9099 |
| Radau | 1e-08 | 2.59e-08 | W2_at_last_pulse_end | yes | 0.73 | 15784 |
| Radau | 1e-09 | 1.14e-09 | W2_at_last_pulse_end | yes | 1.27 | 27840 |
| Radau | 1e-10 | 0.00e+00 | peak_N1_first | yes | 2.22 | 47596 |
| LSODA | 1e-08 | 1.03e-06 | W2_end | yes | 0.24 | 6075 |
| LSODA | 1e-10 | 1.64e-08 | W2_at_last_pulse_end | yes | 0.34 | 9855 |
| BDF | 1e-09 | 1.44e-07 | W2_end | yes | 0.61 | 8359 |
| DOP853 | 1e-08 | 9.66e-06 | W1_at_last_pulse_end | yes | 0.61 | 21166 |
| DOP853 | 1e-10 | 5.61e-08 | W2_at_last_pulse_end | yes | 1.10 | 36280 |

## M_bias +0.5, n=2

Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error 1.39e-10 (worst: W2_at_last_pulse_end), censoring mismatches: none.

| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |
|---|---|---|---|---|---|---|
| Radau | 0.0001 | 1.48e-04 | rec_W2 | yes | 0.13 | 906 |
| Radau | 1e-05 | 1.37e-05 | W2_at_last_pulse_end | yes | 0.18 | 1495 |
| Radau | 1e-06 | 2.57e-06 | W2_at_last_pulse_end | yes | 0.22 | 2400 |
| Radau | 1e-07 | 2.51e-06 | W2_at_last_pulse_end | yes | 0.34 | 4016 |
| Radau | 1e-08 | 1.29e-07 | W2_at_last_pulse_end | yes | 0.53 | 6867 |
| Radau | 1e-09 | 2.27e-09 | rec_W2 | yes | 0.95 | 12315 |
| Radau | 1e-10 | 0.00e+00 | peak_N1_first | yes | 1.32 | 21516 |
| LSODA | 1e-08 | 3.34e-07 | W2_end | yes | 0.26 | 3424 |
| LSODA | 1e-10 | 8.01e-09 | W2_at_last_pulse_end | yes | 0.27 | 5108 |
| BDF | 1e-09 | 1.47e-07 | W2_D_max | yes | 0.46 | 3973 |
| DOP853 | 1e-08 | 2.15e-06 | W2_at_last_pulse_end | yes | 0.83 | 21796 |
| DOP853 | 1e-10 | 5.66e-08 | W2_at_last_pulse_end | yes | 1.12 | 30298 |

## Glia G3 reduce, n=2

Reference solution self-check (rtol 1e-10 vs 1e-12): max outcome error 3.41e-10 (worst: rec_W2), censoring mismatches: none.

| Method | rtol | max outcome error | worst outcome | acceptable | wall (s) | RHS evals |
|---|---|---|---|---|---|---|
| Radau | 0.0001 | 6.61e-05 | res_abs_G | yes | 0.13 | 1159 |
| Radau | 1e-05 | 1.85e-05 | W2_D_max | yes | 0.14 | 1844 |
| Radau | 1e-06 | 3.80e-06 | W2_D_max | yes | 0.19 | 3023 |
| Radau | 1e-07 | 2.08e-07 | W2_D_max | yes | 0.28 | 5140 |
| Radau | 1e-08 | 1.83e-07 | W2_D_max | yes | 0.45 | 8996 |
| Radau | 1e-09 | 6.17e-08 | W2_D_max | yes | 0.65 | 15994 |
| Radau | 1e-10 | 0.00e+00 | peak_N1_first | yes | 1.19 | 27381 |
| LSODA | 1e-08 | 1.73e-06 | W2_D_max | yes | 0.11 | 3191 |
| LSODA | 1e-10 | 3.02e-07 | rec_W2 | yes | 0.17 | 4984 |
| BDF | 1e-09 | 5.52e-07 | W2_D_max | yes | 0.34 | 4724 |
| DOP853 | 1e-08 | 1.75e-06 | W2_D_max | yes | 0.87 | 31600 |
| DOP853 | 1e-10 | 2.92e-07 | rec_W2 | yes | 1.43 | 49558 |

## Stiffness diagnostics

- Baseline Jacobian eigenvalue range: -23.83 to -0.02; stiffness ratio 1191.
- High-stress equilibrium: eigenvalue range -20 to -0.01646; ratio 1215.
- The ratio is ~10^3, mildly stiff: implicit methods (Radau, LSODA, BDF) are the default; explicit DOP853 is usable here because the stiffness is moderate, and its RHS-evaluation counts are shown above for comparison.

## Production tolerance decision

- Radau rtol 0.0001: acceptable in 6/6 cases
- Radau rtol 1e-05: acceptable in 6/6 cases
- Radau rtol 1e-06: acceptable in 6/6 cases
- Radau rtol 1e-07: acceptable in 6/6 cases
- Radau rtol 1e-08: acceptable in 6/6 cases
- Radau rtol 1e-09: acceptable in 6/6 cases
- Radau rtol 1e-10: acceptable in 6/6 cases

Coarsest tolerance acceptable in ALL cases: **rtol = 0.0001** (atol = 1e-2 * rtol). A margin is advisable; the recommended production setting is one decade tighter (rtol = 1e-05) pending review.

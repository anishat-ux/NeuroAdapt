# Reference equilibrium report (Task 4)

EXPLORATORY and NOT validated: every parameter below is a placeholder. This report checks mathematical consistency only.

- Config: `configs/reference.yaml`, hash `57c5fec3b47f18f3...`
- Baseline class: **quiescent**; Lambda = 0.04; external drive a = 2.469e-06
- Mr0 = 4.1147e-05, Cy0 = 8.2294e-05, c_hat0 = 8.22872e-05 (closed-form unique positive root)
- Interpretation: `Lambda < k_off + a` identifies a low-reactivity baseline under a small-Mr linearisation. It is NOT an existence condition.

## Hand-value verification (no default was altered)

| Quantity | Computed | Hand value | Relative diff | > 1e-5? | Within hand-value rounding? |
|---|---|---|---|---|---|
| Mr0 | 4.1146981e-05 | 0.00004115 | 7.34e-05 | YES | yes |
| Cy0 | 8.2293962e-05 | 0.00008229 | 4.81e-05 | YES | yes |
| Mp0 | 0.3999917706 | 0.399992 | 5.74e-07 | no | yes |
| a_0 | 16.19990125 | 16.19990 | 7.70e-08 | no | yes |
| xi | 0.7777848897 | 0.777785 | 1.42e-07 | no | yes |
| a_Ad0 | 3.6 | 3.6 | 1.23e-16 | no | yes |
| s_G | 62.5 | 62.5 | 0.00e+00 | no | yes |
| theta1 | 0.8799069236 | 0.879907 | 8.68e-08 | no | yes |
| theta2 | 0.9549069236 | 0.954907 | 8.00e-08 | no | yes |

**Discrepancies by the literal 1e-5 rule (reported for review):** Mr0 (7.34e-05, rounding resolution of the written digits 1.22e-04); Cy0 (4.81e-05, rounding resolution of the written digits 6.08e-05). Each computed value rounds to exactly the digits written in the hand value, so the difference is rounding in the hand calculation, not a model discrepancy. No default or equation was changed.

## Residuals of all 12 state derivatives at the Reference equilibrium

| State | Eq | dx/dt | Sum of abs(terms) | Scaled residual |
|---|---|---|---|---|
| D | E1 | 0.000e+00 | 2.000e+01 | 0.000e+00 |
| G | E2 | 0.000e+00 | 1.000e+02 | 0.000e+00 |
| Ca | E3 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| Nu | E4 | 0.000e+00 | 3.360e+01 | 0.000e+00 |
| Ad | E5 | 0.000e+00 | 2.400e+01 | 0.000e+00 |
| Mr | E6 | -8.470e-22 | 8.229e-06 | 1.029e-16 |
| Cy | E7 | 0.000e+00 | 8.229e-05 | 0.000e+00 |
| U | E8 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| W1 | E9 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| W2 | E10 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| S | E11 | 0.000e+00 | 0.000e+00 | 0.000e+00 |
| R | E12 | 0.000e+00 | 0.000e+00 | 0.000e+00 |

Max scaled residual = **1.029e-16** (target <= 1e-12).
Baseline firing rates: N1 = 0.1999999999999999, N2 = 0.2000000000000000 (specified 0.2).

## Jacobian eigenvalues at the Reference equilibrium

-23.828, -20, -18.466, -12.72, -10, -0.54494, -0.1, -0.055063, -0.027778, -0.02, -0.02, -0.02

Max Re = -0.02; stable = True; stiffness ratio = 1191.

## Validity checks

s_G = 62.5 (>0); a_0 = 16.1999 (>=0); a_Ad0 = 3.6 (>=0); xi = 0.777785 (<=1); theta1 = 0.879907; theta2 = 0.954907.
Violations: none

## P2X7 reach (K_7 and r7 are normalised thresholds, NOT concentrations, NOT calibrated)

| Variant | r7 | a_S | rho_A | Nu_sup | Xi | x7_max | hand Xi | hand x7_max | Mr0 | Cy0 | Baseline |
|---|---|---|---|---|---|---|---|---|---|---|---|
| default a_S=5 | 3 | 5 | 0 | 1.9707 | 0.4379 | 0.1609 | 0.45 | 0.17 | 0.2297 | 0.4595 | non-quiescent |
| default a_S=5 | 30 | 5 | 0 | 2.0159 | 0.0448 | 0.002003 | 0.045 | 0.002 | 0.004064 | 0.008127 | quiescent |
| default a_S=5 | 300 | 5 | 0 | 2.0167 | 0.004481 | 2.008e-05 | 0.0045 | 2e-05 | 4.115e-05 | 8.229e-05 | quiescent |
| default a_S=5 | 3000 | 5 | 0 | 2.0167 | 0.0004481 | 2.008e-07 | - | - | 4.115e-07 | 8.23e-07 | quiescent |
| surge a_S=100 | 30 | 100 | 0 | 9.9325 | 0.2207 | 0.04646 | 0.22 | 0.046 | 0.004064 | 0.008127 | quiescent |
| surge a_S=100 | 300 | 100 | 0 | 9.9333 | 0.02207 | 0.000487 | 0.022 | 0.0005 | 4.115e-05 | 8.229e-05 | quiescent |
| default a_S=5, rho_A on | 3 | 5 | 2 | 2.1374 | 0.475 | 0.1841 | - | - | 0.2297 | 0.4595 | non-quiescent |
| default a_S=5, rho_A on | 30 | 5 | 2 | 2.1825 | 0.0485 | 0.002347 | - | - | 0.004064 | 0.008127 | quiescent |
| default a_S=5, rho_A on | 300 | 5 | 2 | 2.1833 | 0.004852 | 2.354e-05 | - | - | 4.115e-05 | 8.229e-05 | quiescent |
| default a_S=5, rho_A on | 3000 | 5 | 2 | 2.1833 | 0.0004852 | 2.354e-07 | - | - | 4.115e-07 | 8.23e-07 | quiescent |
| surge a_S=100, rho_A on | 30 | 100 | 2 | 10.0992 | 0.2244 | 0.04795 | - | - | 0.004064 | 0.008127 | quiescent |
| surge a_S=100, rho_A on | 300 | 100 | 2 | 10.1000 | 0.02244 | 0.0005035 | - | - | 4.115e-05 | 8.229e-05 | quiescent |

- Under the primary r7 = 300 regime P2X7 activation is bounded far below 1 even for the surge variant (x7_max ~ 5e-4); the surge variant does NOT meaningfully activate P2X7 there.
- r7 = 3 has a **non-quiescent Reference baseline** (Mr0 ~ 0.23, Cy0 ~ 0.46). Its reactive baseline lowers Mp0 and hence a_0, so Nu_sup (1.971) and x7_max (0.161) are slightly below the hand estimates (Nu_sup 2.02, x7_max 0.17), which assumed a quiescent baseline.


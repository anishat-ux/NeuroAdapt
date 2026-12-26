# M_bias magnitude sensitivity (Decision 3)

`M_bias` is an abstract circuit-bias parameter that scales BOTH the tonic cortical drive (`u0 = 1 + mu_g M`) and the cue gain (`c_cue (1 + mu_c M)`). **Every magnitude below is a hypothetical mathematical perturbation. None is an empirically established or clinically calibrated magnitude; none represents an individual patient or a validated bipolar-disorder phenotype.** The Reference is a mathematical reference condition. Config hash `57c5fec3b47f18f3...`. The existing +/-0.5 results are unchanged; +/-0.5 is re-run here as a consistency check.

## 1. Baseline shift (own baseline vs the Reference baseline)

| M | status / class | tonic drive u0 | cue-pulse drive u | baseline N1 | baseline N2 | dG | dNu | dAd | dCa | dMr | dCy | dU | dS | stable eq. / saddles (c10) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -0.5 | ok / quiescent | 0.850 | 1.169 | 0.1000 | 0.0998 | -0.282 | -0.0153 | -0.0135 | +1.61e-45 | -1.25e-06 | -2.5e-06 | +0 | +0 | 2 / 1 |
| -0.25 | ok / quiescent | 0.925 | 1.330 | 0.1417 | 0.1415 | -0.15 | -0.00891 | -0.00789 | +0 | -7.3e-07 | -1.46e-06 | +0 | +0 | 2 / 1 |
| -0.1 | ok / quiescent | 0.970 | 1.431 | 0.1744 | 0.1743 | -0.0621 | -0.00391 | -0.00347 | +0 | -3.21e-07 | -6.43e-07 | +0 | +0 | 2 / 1 |
| +0 | ok / identical_to_reference | 1.000 | 1.500 | 0.2000 | 0.2000 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | +0 | 2 / 1 |
| +0.1 | ok / quiescent | 1.030 | 1.571 | 0.2289 | 0.2290 | +0.0651 | +0.00441 | +0.00392 | +0.0267 | +3.64e-07 | +7.28e-07 | -9.53e-11 | +0 | 2 / 1 |
| +0.25 | ok / quiescent | 1.075 | 1.680 | 0.2787 | 0.2792 | +0.168 | +0.012 | +0.0107 | +0.0686 | +9.95e-07 | +1.99e-06 | -7.12e-10 | +0 | 2 / 1 |
| +0.5 | ok / quiescent | 1.150 | 1.869 | 0.3786 | 0.3799 | +0.355 | +0.0273 | +0.0242 | +0.128 | +2.27e-06 | +4.55e-06 | -3.72e-09 | +0 | 2 / 1 |

(Reference: u0 = 1, cue-pulse drive u = 1.500, N1 = N2 = 0.200. Differences are own baseline minus Reference baseline.)

## 2. Experiment A: cue response, activity and outcome classification

Single-input and repeated-input end classes; mean D1/D2 firing during the pulses (absolute); outcomes of the repeated run; raw difference from c00 (and the 5% label; 1% and 10% in the CSV/JSON) for each outcome. Cells: c10 = altered M_bias, Reference glia; c11 = altered M_bias with the glial preset in its default direction (G1 reduce, G2 increase, G3 reduce, G4 increase; hypothetical perturbations).

| M | cell | single end | repeated end | mean N1 / N2 in pulses | peak N1 | peak N2 | G peak | S_peak | S_AUC | W1 Dmax | W2 Dmax | recovery (h) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -0.5 | c10 | recovered | recovered | 0.644 / 0.119 | 0.776 | 0.136 | 0.602 | 0 | 0 | 0.01434 | 5.353e-05 | 130.7 |
| -0.5 | c11:G1 | recovered | recovered | 0.770 / 0.220 | 0.773 | 0.195 | 0.828 | 0.0004502 | 0.01994 | 0.0171 | 0.0001466 | 134.9 |
| -0.5 | c11:G2 | recovered | recovered | 0.644 / 0.119 | 0.776 | 0.136 | 0.602 | 0 | 0 | 0.01434 | 5.353e-05 | 130.7 |
| -0.5 | c11:G3 | recovered | recovered | 0.650 / 0.121 | 0.778 | 0.138 | 0.606 | 0 | 0 | 0.01447 | 5.407e-05 | 131.1 |
| -0.5 | c11:G4 | recovered | recovered | 0.644 / 0.119 | 0.776 | 0.136 | 0.602 | 0 | 0 | 0.01434 | 5.353e-05 | 130.7 |
| -0.25 | c10 | recovered | recovered | 0.803 / 0.206 | 0.822 | 0.235 | 0.853 | 0 | 0 | 0.01772 | 0.000228 | 137.9 |
| -0.25 | c11:G1 | recovered | recovered | 0.900 / 0.420 | 0.731 | 0.377 | 1.414 | 0.04747 | 1.57 | 0.02341 | 0.0009961 | 230.3 |
| -0.25 | c11:G2 | recovered | recovered | 0.803 / 0.206 | 0.822 | 0.235 | 0.853 | 0 | 0 | 0.01772 | 0.000228 | 137.9 |
| -0.25 | c11:G3 | recovered | recovered | 0.807 / 0.208 | 0.820 | 0.238 | 0.858 | 0 | 0 | 0.01779 | 0.0002304 | 137.8 |
| -0.25 | c11:G4 | recovered | recovered | 0.803 / 0.206 | 0.822 | 0.235 | 0.853 | 0 | 0 | 0.01772 | 0.000228 | 137.9 |
| -0.1 | c10 | recovered | recovered | 0.869 / 0.283 | 0.810 | 0.306 | 1.026 | 5.196e-06 | 0.0001821 | 0.01889 | 0.0004847 | 138.1 |
| -0.1 | c11:G1 | recovered | persistent (S=50.7) | 0.948 / 0.608 | 0.674 | 0.531 | 2.305 | 50.56 | 1.437e+04 | 0.1158 | 0.003294 | censored |
| -0.1 | c11:G2 | recovered | recovered | 0.869 / 0.283 | 0.810 | 0.306 | 1.026 | 5.199e-06 | 0.0001822 | 0.01889 | 0.0004847 | 138.1 |
| -0.1 | c11:G3 | recovered | recovered | 0.873 / 0.287 | 0.806 | 0.309 | 1.032 | 1.646e-05 | 0.0006385 | 0.01891 | 0.0004899 | 137.8 |
| -0.1 | c11:G4 | recovered | recovered | 0.869 / 0.283 | 0.810 | 0.306 | 1.026 | 5.198e-06 | 0.0001821 | 0.01889 | 0.0004847 | 138.1 |
| +0 | c10 | recovered | recovered | 0.903 / 0.347 | 0.791 | 0.356 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 129.6 |
| +0 | c11:G1 | recovered | persistent (S=54) | 0.967 / 0.721 | 0.626 | 0.534 | 2.577 | 53.9 | 1.685e+04 | 0.1158 | 0.004699 | censored |
| +0 | c11:G2 | recovered | recovered | 0.903 / 0.348 | 0.791 | 0.358 | 1.175 | 0.002527 | 0.1018 | 0.01871 | 0.0007404 | 139.1 |
| +0 | c11:G3 | recovered | recovered | 0.906 / 0.352 | 0.787 | 0.359 | 1.175 | 0.0027 | 0.1132 | 0.01881 | 0.0007422 | 126.7 |
| +0 | c11:G4 | recovered | recovered | 0.903 / 0.347 | 0.791 | 0.356 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 129.6 |
| +0.1 | c10 | recovered | recovered | 0.931 / 0.432 | 0.767 | 0.419 | 1.405 | 0.01313 | 0.4878 | 0.01611 | 0.001131 | 151.3 |
| +0.1 | c11:G1 | persistent | persistent (S=57.8) | 0.978 / 0.802 | 0.575 | 0.507 | 2.708 | 57.68 | 1.898e+04 | 0.1142 | 0.005203 | censored |
| +0.1 | c11:G2 | recovered | recovered | 0.932 / 0.437 | 0.767 | 0.429 | 1.461 | 0.0157 | 0.5361 | 0.01577 | 0.001189 | 188.5 |
| +0.1 | c11:G3 | recovered | recovered | 0.933 / 0.438 | 0.762 | 0.423 | 1.422 | 0.01425 | 0.5256 | 0.01589 | 0.001152 | 151.7 |
| +0.1 | c11:G4 | recovered | recovered | 0.931 / 0.432 | 0.767 | 0.419 | 1.405 | 0.01313 | 0.4878 | 0.01611 | 0.001131 | 151.3 |
| +0.25 | c10 | recovered | recovered | 0.961 / 0.587 | 0.720 | 0.514 | 1.923 | 0.05217 | 1.737 | 0.02793 | 0.002051 | 226.2 |
| +0.25 | c11:G1 | persistent | persistent (S=63.4) | 0.988 / 0.884 | 0.493 | 0.450 | 2.894 | 63.31 | 2.18e+04 | 0.1086 | 0.005261 | censored |
| +0.25 | c11:G2 | recovered | recovered | 0.962 / 0.599 | 0.720 | 0.531 | 2.045 | 0.06316 | 1.957 | 0.04057 | 0.002281 | 234.6 |
| +0.25 | c11:G3 | recovered | recovered | 0.962 / 0.594 | 0.714 | 0.516 | 1.947 | 0.05489 | 1.82 | 0.02986 | 0.00209 | 226.0 |
| +0.25 | c11:G4 | recovered | recovered | 0.961 / 0.587 | 0.720 | 0.514 | 1.923 | 0.05217 | 1.737 | 0.02793 | 0.002051 | 226.2 |
| +0.5 | c10 | recovered | persistent (S=52.3) | 0.987 / 0.821 | 0.621 | 0.567 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | censored |
| +0.5 | c11:G1 | no stable low baseline | - | - | - | - | - | - | - | - | - | - |
| +0.5 | c11:G2 | recovered | persistent (S=52.6) | 0.987 / 0.831 | 0.621 | 0.579 | 3.324 | 52.39 | 1.487e+04 | 0.1378 | 0.005501 | censored |
| +0.5 | c11:G3 | recovered | persistent (S=52.7) | 0.987 / 0.827 | 0.614 | 0.566 | 3.142 | 52.44 | 1.443e+04 | 0.1374 | 0.00502 | censored |
| +0.5 | c11:G4 | recovered | persistent (S=52.3) | 0.987 / 0.821 | 0.621 | 0.567 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | censored |

Raw differences from c00 for c10 (repeated run); labels at 5% (1% and 10% in the CSV):

| M | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | rec_overall |
|---|---|---|---|---|---|---|---|---|
| -0.5 | -0.0149 (neutral) | -0.22 (lower) | -0.563 (lower) | -0.00231 (better) | -0.0977 (better) | -0.0046 (better) | -0.000678 (neutral) | +1.16 (neutral) |
| -0.25 | +0.0307 (neutral) | -0.121 (lower) | -0.312 (lower) | -0.00231 (better) | -0.0977 (better) | -0.00121 (better) | -0.000503 (neutral) | +8.3 (worse) |
| -0.1 | +0.0184 (neutral) | -0.0502 (lower) | -0.139 (lower) | -0.00231 (better) | -0.0976 (better) | -4.52e-05 (neutral) | -0.000247 (neutral) | +8.5 (worse) |
| +0 | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) |
| +0.1 | -0.0244 (neutral) | +0.0631 (higher) | +0.24 (higher) | +0.0108 (worse) | +0.39 (worse) | -0.00282 (better) | +0.000399 (neutral) | +21.7 (worse) |
| +0.25 | -0.0712 (lower) | +0.158 (higher) | +0.758 (higher) | +0.0499 (worse) | +1.64 (worse) | +0.009 (worse) | +0.00132 (worse) | +96.6 (worse) |
| +0.5 | -0.17 (lower) | +0.211 (higher) | +1.9 (higher) | +52.1 (worse) | +1.42e+04 (worse) | +0.119 (worse) | +0.00417 (worse) | n/a (worse) |

Stable equilibria / saddles per c11 cell (baseline classes in the CSV): M=-0.5: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=-0.25: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=-0.1: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.1: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.25: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.5: G1 -, G2 2/1, G3 2/1, G4 2/1

## 2. Experiment A-secondary: cue response, activity and outcome classification

Single-input and repeated-input end classes; mean D1/D2 firing during the pulses (absolute); outcomes of the repeated run; raw difference from c00 (and the 5% label; 1% and 10% in the CSV/JSON) for each outcome. Cells: c10 = altered M_bias, Reference glia; c11 = altered M_bias with the glial preset in its default direction (G1 reduce, G2 increase, G3 reduce, G4 increase; hypothetical perturbations).

| M | cell | single end | repeated end | mean N1 / N2 in pulses | peak N1 | peak N2 | G peak | S_peak | S_AUC | W1 Dmax | W2 Dmax | recovery (h) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -0.5 | c10 | recovered | recovered | 0.822 / 0.091 | 0.866 | 0.136 | 0.689 | 0 | 0 | 0.0479 | 5.046e-05 | 143.5 |
| -0.5 | c11:G1 | recovered | recovered | 0.901 / 0.216 | 0.818 | 0.252 | 1.355 | 0.0521 | 1.345 | 0.04176 | 0.0007192 | 171.3 |
| -0.5 | c11:G2 | recovered | recovered | 0.822 / 0.091 | 0.866 | 0.136 | 0.689 | 0 | 0 | 0.0479 | 5.046e-05 | 143.5 |
| -0.5 | c11:G3 | recovered | recovered | 0.826 / 0.092 | 0.865 | 0.138 | 0.695 | 0 | 0 | 0.04802 | 5.097e-05 | 143.2 |
| -0.5 | c11:G4 | recovered | recovered | 0.822 / 0.091 | 0.866 | 0.136 | 0.689 | 0 | 0 | 0.0479 | 5.046e-05 | 143.5 |
| -0.25 | c10 | recovered | recovered | 0.913 / 0.166 | 0.851 | 0.235 | 1.027 | 0 | 0 | 0.05079 | 0.0002228 | 137.9 |
| -0.25 | c11:G1 | recovered | persistent (S=46.4) | 0.964 / 0.489 | 0.740 | 0.502 | 2.501 | 46.22 | 1.272e+04 | 0.1129 | 0.006542 | censored |
| -0.25 | c11:G2 | recovered | recovered | 0.913 / 0.166 | 0.851 | 0.235 | 1.027 | 0 | 0 | 0.05079 | 0.0002228 | 137.9 |
| -0.25 | c11:G3 | recovered | recovered | 0.915 / 0.168 | 0.848 | 0.238 | 1.034 | 0 | 0 | 0.05072 | 0.0002252 | 137.6 |
| -0.25 | c11:G4 | recovered | recovered | 0.913 / 0.166 | 0.851 | 0.235 | 1.027 | 0 | 0 | 0.05079 | 0.0002228 | 137.9 |
| -0.1 | c10 | recovered | recovered | 0.946 / 0.252 | 0.823 | 0.331 | 1.441 | 0.02498 | 0.6253 | 0.04752 | 0.001228 | 156.1 |
| -0.1 | c11:G1 | persistent | persistent (S=50.7) | 0.980 / 0.658 | 0.676 | 0.546 | 3.003 | 50.6 | 1.522e+04 | 0.1158 | 0.01004 | censored |
| -0.1 | c11:G2 | recovered | recovered | 0.947 / 0.257 | 0.824 | 0.341 | 1.502 | 0.03085 | 0.713 | 0.04652 | 0.001365 | 172.8 |
| -0.1 | c11:G3 | recovered | recovered | 0.948 / 0.258 | 0.820 | 0.338 | 1.473 | 0.02872 | 0.7122 | 0.04681 | 0.001306 | 156.7 |
| -0.1 | c11:G4 | recovered | recovered | 0.946 / 0.252 | 0.823 | 0.331 | 1.441 | 0.02498 | 0.6253 | 0.04752 | 0.001228 | 156.1 |
| +0 | c10 | recovered | recovered | 0.964 / 0.364 | 0.799 | 0.449 | 2.060 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 217.7 |
| +0 | c11:G1 | persistent | persistent (S=54) | 0.987 / 0.745 | 0.628 | 0.532 | 3.197 | 53.9 | 1.675e+04 | 0.1158 | 0.01112 | censored |
| +0 | c11:G2 | recovered | recovered | 0.965 / 0.376 | 0.799 | 0.468 | 2.175 | 0.1245 | 2.942 | 0.03879 | 0.003902 | 242.4 |
| +0 | c11:G3 | recovered | recovered | 0.965 / 0.372 | 0.795 | 0.456 | 2.096 | 0.1139 | 2.801 | 0.03915 | 0.003631 | 222.3 |
| +0 | c11:G4 | recovered | recovered | 0.964 / 0.364 | 0.799 | 0.449 | 2.060 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 217.7 |
| +0.1 | c10 | recovered | recovered | 0.976 / 0.494 | 0.771 | 0.543 | 2.637 | 0.213 | 5.617 | 0.05895 | 0.006499 | 233.9 |
| +0.1 | c11:G1 | persistent | persistent (S=57.8) | 0.991 / 0.816 | 0.576 | 0.505 | 3.381 | 57.66 | 1.834e+04 | 0.1142 | 0.01159 | censored |
| +0.1 | c11:G2 | recovered | persistent (S=41.2) | 0.976 / 0.507 | 0.771 | 0.559 | 2.747 | 40.89 | 1.013e+04 | 0.1296 | 0.007082 | censored |
| +0.1 | c11:G3 | recovered | recovered | 0.977 / 0.503 | 0.766 | 0.547 | 2.669 | 0.2205 | 6.333 | 0.06541 | 0.006664 | 237.1 |
| +0.1 | c11:G4 | recovered | recovered | 0.976 / 0.494 | 0.771 | 0.543 | 2.637 | 0.213 | 5.617 | 0.05895 | 0.006499 | 233.9 |
| +0.25 | c10 | recovered | persistent (S=44.6) | 0.987 / 0.676 | 0.721 | 0.613 | 3.465 | 44.38 | 1.214e+04 | 0.1349 | 0.01108 | censored |
| +0.25 | c11:G1 | persistent | persistent (S=63.4) | 0.995 / 0.892 | 0.494 | 0.449 | 3.657 | 63.28 | 2.061e+04 | 0.1086 | 0.01135 | censored |
| +0.25 | c11:G2 | recovered | persistent (S=44.8) | 0.987 / 0.685 | 0.721 | 0.620 | 3.551 | 44.66 | 1.237e+04 | 0.1351 | 0.01154 | censored |
| +0.25 | c11:G3 | recovered | persistent (S=44.8) | 0.987 / 0.683 | 0.715 | 0.612 | 3.492 | 44.62 | 1.224e+04 | 0.1352 | 0.01118 | censored |
| +0.25 | c11:G4 | recovered | persistent (S=44.6) | 0.987 / 0.676 | 0.721 | 0.613 | 3.465 | 44.38 | 1.214e+04 | 0.1349 | 0.01108 | censored |
| +0.5 | c10 | recovered | persistent (S=52.3) | 0.995 / 0.866 | 0.621 | 0.584 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | censored |
| +0.5 | c11:G1 | no stable low baseline | - | - | - | - | - | - | - | - | - | - |
| +0.5 | c11:G2 | recovered | persistent (S=52.6) | 0.995 / 0.868 | 0.621 | 0.585 | 4.347 | 52.44 | 1.591e+04 | 0.1378 | 0.01443 | censored |
| +0.5 | c11:G3 | recovered | persistent (S=52.7) | 0.995 / 0.870 | 0.614 | 0.580 | 4.350 | 52.52 | 1.588e+04 | 0.1374 | 0.01426 | censored |
| +0.5 | c11:G4 | recovered | persistent (S=52.3) | 0.995 / 0.866 | 0.621 | 0.584 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | censored |

Raw differences from c00 for c10 (repeated run); labels at 5% (1% and 10% in the CSV):

| M | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | rec_overall |
|---|---|---|---|---|---|---|---|---|
| -0.5 | +0.0665 (higher) | -0.313 (lower) | -1.37 (lower) | -0.108 (better) | -2.64 (better) | +0.00806 (worse) | -0.00344 (better) | -74.2 (better) |
| -0.25 | +0.0519 (higher) | -0.214 (lower) | -1.03 (lower) | -0.108 (better) | -2.64 (better) | +0.0109 (worse) | -0.00327 (better) | -79.8 (better) |
| -0.1 | +0.0242 (neutral) | -0.117 (lower) | -0.619 (lower) | -0.0827 (better) | -2.02 (better) | +0.00768 (worse) | -0.00226 (better) | -61.6 (better) |
| +0 | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) |
| +0.1 | -0.0284 (neutral) | +0.0945 (higher) | +0.577 (higher) | +0.105 (worse) | +2.98 (worse) | +0.0191 (worse) | +0.00301 (worse) | +16.1 (worse) |
| +0.25 | -0.078 (lower) | +0.164 (higher) | +1.41 (higher) | +44.3 (worse) | +1.21e+04 (worse) | +0.0951 (worse) | +0.00759 (worse) | n/a (worse) |
| +0.5 | -0.178 (lower) | +0.136 (higher) | +2.28 (higher) | +52.1 (worse) | +1.57e+04 (worse) | +0.0978 (worse) | +0.0108 (worse) | n/a (worse) |

Stable equilibria / saddles per c11 cell (baseline classes in the CSV): M=-0.5: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=-0.25: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=-0.1: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.1: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.25: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.5: G1 -, G2 2/1, G3 2/1, G4 2/1

## 2. Experiment B: cue response, activity and outcome classification

Single-input and repeated-input end classes; mean D1/D2 firing during the pulses (absolute); outcomes of the repeated run; raw difference from c00 (and the 5% label; 1% and 10% in the CSV/JSON) for each outcome. Cells: c10 = altered M_bias, Reference glia; c11 = altered M_bias with the glial preset in its default direction (G1 reduce, G2 increase, G3 reduce, G4 increase; hypothetical perturbations).

| M | cell | single end | repeated end | mean N1 / N2 in pulses | peak N1 | peak N2 | G peak | S_peak | S_AUC | W1 Dmax | W2 Dmax | recovery (h) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| -0.5 | c10 | recovered | recovered | 0.904 / 0.077 | 0.883 | 0.136 | 0.699 | 0 | 0 | 0.1059 | 5.435e-05 | 139.3 |
| -0.5 | c11:G1 | recovered | persistent (S=39.3) | 0.958 / 0.297 | 0.824 | 0.434 | 2.259 | 36.72 | 4347 | 0.1003 | 0.00906 | censored |
| -0.5 | c11:G2 | recovered | recovered | 0.904 / 0.077 | 0.883 | 0.136 | 0.699 | 0 | 0 | 0.1059 | 5.435e-05 | 139.3 |
| -0.5 | c11:G3 | recovered | recovered | 0.906 / 0.078 | 0.882 | 0.138 | 0.704 | 0 | 0 | 0.1058 | 5.49e-05 | 139.0 |
| -0.5 | c11:G4 | recovered | recovered | 0.904 / 0.077 | 0.883 | 0.136 | 0.699 | 0 | 0 | 0.1059 | 5.435e-05 | 139.3 |
| -0.25 | c10 | recovered | recovered | 0.956 / 0.147 | 0.855 | 0.236 | 1.052 | 0 | 0 | 0.1042 | 0.0002417 | 132.4 |
| -0.25 | c11:G1 | recovered | persistent (S=46.4) | 0.984 / 0.586 | 0.741 | 0.548 | 2.912 | 45.16 | 7468 | 0.1124 | 0.02155 | censored |
| -0.25 | c11:G2 | recovered | recovered | 0.956 / 0.147 | 0.855 | 0.236 | 1.052 | 0 | 0 | 0.1042 | 0.0002417 | 132.4 |
| -0.25 | c11:G3 | recovered | recovered | 0.957 / 0.149 | 0.852 | 0.238 | 1.059 | 0 | 0 | 0.1038 | 0.0002444 | 131.9 |
| -0.25 | c11:G4 | recovered | recovered | 0.956 / 0.147 | 0.855 | 0.236 | 1.052 | 0 | 0 | 0.1042 | 0.0002417 | 132.4 |
| -0.1 | c10 | recovered | persistent (S=36.1) | 0.978 / 0.348 | 0.825 | 0.524 | 2.691 | 33.34 | 3748 | 0.1176 | 0.01214 | censored |
| -0.1 | c11:G1 | persistent | persistent (S=50.7) | 0.991 / 0.721 | 0.676 | 0.546 | 3.176 | 49.65 | 8813 | 0.1154 | 0.02479 | censored |
| -0.1 | c11:G2 | recovered | persistent (S=36.3) | 0.978 / 0.368 | 0.825 | 0.552 | 2.858 | 33.86 | 3984 | 0.1179 | 0.0139 | censored |
| -0.1 | c11:G3 | recovered | persistent (S=36.3) | 0.979 / 0.360 | 0.821 | 0.537 | 2.765 | 33.64 | 3851 | 0.1185 | 0.01292 | censored |
| -0.1 | c11:G4 | recovered | persistent (S=36.1) | 0.978 / 0.348 | 0.825 | 0.524 | 2.691 | 33.34 | 3748 | 0.1176 | 0.01214 | censored |
| +0 | c10 | recovered | persistent (S=38.5) | 0.986 / 0.521 | 0.800 | 0.632 | 3.426 | 36.76 | 5138 | 0.1239 | 0.02262 | censored |
| +0 | c11:G1 | persistent | persistent (S=54) | 0.994 / 0.794 | 0.628 | 0.530 | 3.358 | 53.01 | 9735 | 0.1154 | 0.02566 | censored |
| +0 | c11:G2 | recovered | persistent (S=38.7) | 0.986 / 0.530 | 0.800 | 0.634 | 3.440 | 37.08 | 5263 | 0.1241 | 0.02321 | censored |
| +0 | c11:G3 | recovered | persistent (S=38.7) | 0.986 / 0.528 | 0.796 | 0.633 | 3.438 | 36.98 | 5190 | 0.1246 | 0.02286 | censored |
| +0 | c11:G4 | recovered | persistent (S=38.5) | 0.986 / 0.521 | 0.800 | 0.632 | 3.426 | 36.76 | 5138 | 0.1239 | 0.02262 | censored |
| +0.1 | c10 | recovered | persistent (S=40.9) | 0.990 / 0.645 | 0.771 | 0.646 | 3.679 | 39.62 | 6275 | 0.129 | 0.02778 | censored |
| +0.1 | c11:G1 | persistent | persistent (S=57.8) | 0.996 / 0.852 | 0.576 | 0.503 | 3.545 | 56.75 | 1.06e+04 | 0.1138 | 0.02556 | censored |
| +0.1 | c11:G2 | recovered | persistent (S=41.2) | 0.990 / 0.651 | 0.771 | 0.646 | 3.683 | 39.93 | 6411 | 0.1292 | 0.02806 | censored |
| +0.1 | c11:G3 | recovered | persistent (S=41.1) | 0.991 / 0.651 | 0.766 | 0.645 | 3.688 | 39.84 | 6334 | 0.1296 | 0.02786 | censored |
| +0.1 | c11:G4 | recovered | persistent (S=40.9) | 0.990 / 0.645 | 0.771 | 0.646 | 3.679 | 39.62 | 6275 | 0.129 | 0.02778 | censored |
| +0.25 | c10 | recovered | persistent (S=44.6) | 0.994 / 0.771 | 0.721 | 0.639 | 4.004 | 43.39 | 7220 | 0.1346 | 0.03096 | censored |
| +0.25 | c11:G1 | persistent | persistent (S=63.4) | 0.998 / 0.914 | 0.494 | 0.449 | 3.839 | 62.35 | 1.187e+04 | 0.1082 | 0.02396 | censored |
| +0.25 | c11:G2 | recovered | persistent (S=44.8) | 0.994 / 0.773 | 0.721 | 0.639 | 4.007 | 43.67 | 7309 | 0.1347 | 0.03107 | censored |
| +0.25 | c11:G3 | recovered | persistent (S=44.8) | 0.995 / 0.775 | 0.715 | 0.636 | 4.013 | 43.62 | 7273 | 0.1349 | 0.03091 | censored |
| +0.25 | c11:G4 | recovered | persistent (S=44.6) | 0.994 / 0.771 | 0.721 | 0.639 | 4.004 | 43.39 | 7220 | 0.1346 | 0.03096 | censored |
| +0.5 | c10 | persistent | persistent (S=52.3) | 0.998 / 0.906 | 0.621 | 0.589 | 4.570 | 51.31 | 9379 | 0.1374 | 0.03155 | censored |
| +0.5 | c11:G1 | no stable low baseline | - | - | - | - | - | - | - | - | - | - |
| +0.5 | c11:G2 | persistent | persistent (S=52.6) | 0.998 / 0.906 | 0.621 | 0.589 | 4.572 | 51.59 | 9462 | 0.1375 | 0.03158 | censored |
| +0.5 | c11:G3 | persistent | persistent (S=52.7) | 0.998 / 0.908 | 0.614 | 0.584 | 4.580 | 51.66 | 9453 | 0.1371 | 0.03133 | censored |
| +0.5 | c11:G4 | persistent | persistent (S=52.3) | 0.998 / 0.906 | 0.621 | 0.589 | 4.570 | 51.31 | 9379 | 0.1374 | 0.03155 | censored |

Raw differences from c00 for c10 (repeated run); labels at 5% (1% and 10% in the CSV):

| M | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | rec_overall |
|---|---|---|---|---|---|---|---|---|
| -0.5 | +0.0832 (higher) | -0.496 (lower) | -2.73 (lower) | -36.8 (better) | -5.14e+03 (better) | -0.018 (better) | -0.0226 (better) | n/a (better) |
| -0.25 | +0.0552 (higher) | -0.397 (lower) | -2.37 (lower) | -36.8 (better) | -5.14e+03 (better) | -0.0197 (better) | -0.0224 (better) | n/a (better) |
| -0.1 | +0.0254 (neutral) | -0.108 (lower) | -0.735 (lower) | -3.41 (better) | -1.39e+03 (better) | -0.00627 (better) | -0.0105 (better) | n/a (both censored) |
| +0 | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | +0 (neutral) | n/a (both censored) |
| +0.1 | -0.0288 (neutral) | +0.0132 (neutral) | +0.253 (higher) | +2.86 (worse) | +1.14e+03 (worse) | +0.00511 (neutral) | +0.00516 (worse) | n/a (both censored) |
| +0.25 | -0.0786 (lower) | +0.00643 (neutral) | +0.578 (higher) | +6.63 (worse) | +2.08e+03 (worse) | +0.0107 (worse) | +0.00834 (worse) | n/a (both censored) |
| +0.5 | -0.178 (lower) | -0.0438 (lower) | +1.14 (higher) | +14.6 (worse) | +4.24e+03 (worse) | +0.0135 (worse) | +0.00894 (worse) | n/a (both censored) |

Stable equilibria / saddles per c11 cell (baseline classes in the CSV): M=-0.5: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=-0.25: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=-0.1: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.1: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.25: G1 2/1, G2 2/1, G3 2/1, G4 2/1; M=+0.5: G1 -, G2 2/1, G3 2/1, G4 2/1

## 3. Critical M_bias (Reference-glia cell c10, repeated input)

End class of c10 on a grid of 41 values of M in [-1, 1], with every class change located by bisection (18 steps). `no_low_baseline` means no low-stress baseline exists at that M.

- **Experiment A:** classes along the grid: recovered, persistent, no_low_baseline. Class changes: M* = +0.3914 (recovered -> persistent); M* = +0.9630 (persistent -> no_low_baseline).
- **Experiment A-secondary:** classes along the grid: recovered, persistent, no_low_baseline. Class changes: M* = +0.1086 (recovered -> persistent); M* = +0.9630 (persistent -> no_low_baseline).
- **Experiment B:** classes along the grid: recovered, persistent, no_low_baseline. Class changes: M* = -0.1407 (recovered -> persistent); M* = +0.9630 (persistent -> no_low_baseline).

## 4. Consistency and limitations

- The re-run +/-0.5 values for c10 under Experiment A match the earlier Experiment A report for the same cell (S_AUC, S_peak, G_peak, W1 Dmax, peak N1; M = +/-0.5; 80 rows compared, relative tolerance 1e-9): **True**. The earlier +/-0.5 results were not modified.
- M = 0 reproduces c00 exactly (identity), by construction.
- The magnitudes are arbitrary mathematical amplitudes; the existence of thresholds in |M| is a property of the exploratory equations. No direction (better or worse) is asserted; labels show raw differences with the neutral band.
- Only the default direction of each glial preset is used for c11. Basin and branch statements come from multi-start searches seeded with recovery paths and the separatrix edge; they are strong evidence, not proof.

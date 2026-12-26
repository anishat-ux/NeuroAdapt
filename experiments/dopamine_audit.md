# Dopamine mechanistic audit (Decision 2)

Exploratory. **No equation, default or protocol was changed.** Counterfactuals are either (i) the existing algebraic relations evaluated at the same state with one term removed, or (ii) the frozen equations re-run with PARAMETER values changed in a copy. The Reference is a mathematical reference condition, not a biologically established typical neural system; nothing here is a biological claim. Config hash `57c5fec3b47f18f3...`; solver Radau rtol 1e-06.

## 1. Cue-driven vs dopamine-driven contributions to neuronal activity (during the pulses)

`I_i = T_tonic + T_cue + T_DA + T_amb` (identity). T_cue = cue increment of cortical release; T_DA = dopamine term (D1: gain `W r beta1 d~`; D2: the divisor effect, negative); T_amb = `zeta (G-1)` ambient glutamate. **T_amb is itself cue-driven**: in these equations `G` is raised only by release `s_G r(t)` and cleared by uptake, so dopamine reaches `G` only slowly through `U` (k_UD) and through the adenosine feedback. Fractions are shares of the time-averaged excess drive over the Reference baseline drive (signed).

### Experiment A

| pool | avg excess drive | tonic/W/A1 change | cue | dopamine | ambient | avg N | N change if DA removed | if cue removed | if ambient removed | if adenosine removed |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 1.065 | +0.006 | +0.378 | +0.410 | +0.206 | 0.904 | -0.1564 | -0.1811 | -0.0545 | +0.0853 |
| D2 | 0.1858 | -0.006 | +2.150 | -2.324 | +1.179 | 0.347 | +0.3938 | -0.2475 | -0.1473 | +0.4113 |

Peak D1 firing 0.9910 at t = 120.099 h; terms there: T_tonic 0.810, T_cue 0.405, T_DA 0.760, T_amb 0.349, I 2.325; N change when removed: -DA -0.1504, -cue -0.0349, -ambient -0.0263, -adenosine +0.0086.

### Experiment A-secondary

| pool | avg excess drive | tonic/W/A1 change | cue | dopamine | ambient | avg N | N change if DA removed | if cue removed | if ambient removed | if adenosine removed |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 1.576 | +0.007 | +0.257 | +0.484 | +0.252 | 0.965 | -0.1134 | -0.0729 | -0.0349 | +0.0314 |
| D2 | 0.2043 | -0.016 | +1.950 | -2.879 | +1.945 | 0.363 | +0.4798 | -0.2567 | -0.2409 | +0.3819 |

Peak D1 firing 0.9993 at t = 96.249 h; terms there: T_tonic 0.817, T_cue 0.408, T_DA 1.118, T_amb 0.618, I 2.961; N change when removed: -DA -0.0586, -cue -0.0030, -ambient -0.0077, -adenosine +0.0007.

### Experiment B

| pool | avg excess drive | tonic/W/A1 change | cue | dopamine | ambient | avg N | N change if DA removed | if cue removed | if ambient removed | if adenosine removed |
|---|---|---|---|---|---|---|---|---|---|---|
| D1 | 2.025 | +0.004 | +0.199 | +0.476 | +0.320 | 0.987 | -0.0631 | -0.0299 | -0.0295 | +0.0120 |
| D2 | 0.3726 | -0.033 | +1.057 | -1.765 | +1.741 | 0.520 | +0.3970 | -0.3070 | -0.4316 | +0.3013 |

Peak D1 firing 0.9999 at t = 120.498 h; terms there: T_tonic 0.791, T_cue 0.395, T_DA 1.172, T_amb 1.028, I 3.386; N change when removed: -DA -0.0147, -cue -0.0005, -ambient -0.0082, -adenosine +0.0001.

(Entries are the change in N when the term is removed, N_without - N_full, at the same state: a negative value means the term raises N. Contributions are not additive because the logistic saturates: D1 firing is near its ceiling in all protocols.)

## 2. Dopamine contributions to plasticity

| protocol | peak s_DA | mean s_DA during pulses | peak eligibility e1 / e2 | integrated potentiation D1 / depression D1 | D1 potentiation share of (potentiation + depression); potentiation is dopamine-gated | integrated potentiation D2 / depression D2 | max abs dW1 / dW2 |
|---|---|---|---|---|---|---|---|
| A | 0.556 | 0.341 | 0.781 / 0.346 | 0.0492 / 0.0120 | 0.803 | 0.0000 / 0.0013 | 0.0189 / 0.0007 |
| A-secondary | 0.646 | 0.480 | 0.789 / 0.439 | 0.1100 / 0.1250 | 0.468 | 0.0000 / 0.0050 | 0.0398 / 0.0035 |
| B | 0.664 | 0.562 | 0.790 / 0.623 | 0.2780 / 0.6830 | 0.289 | 0.0000 / 0.0343 | 0.1239 / 0.0226 |

Eligibility (activity above the cell's own baseline) is produced by the cue-driven release and ambient glutamate; dopamine only gates it (s_DA for D1 potentiation and D2 depression, 1 - s_DA for D1 depression). At `psi2 = 0` D2 potentiation is zero by construction. The D1 'depression without dopamine' arm (lambda1) is weighted by `1 - s_DA`, so dopamine REDUCES D1 depression as well as raising potentiation.

## 3. Other dopamine pathways, and where dopamine does NOT enter

| protocol | E3 dopamine drive (integral) | E3 glutamate drive (integral) | E8 exposure (k_UD) suppression | E8 cytokine suppression | E11 stress from glutamate | from activity | from cytokine | hours G > G_S | G peak | Cy peak | U min |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5.758 | 10.27 | -0.005735 | -0.01868 | 0.01722 | 0.003323 | 0 | 0.233 | 2.165 | 0.010 | 0.993 |
| A-secondary | 9.155 | 361.8 | -0.008445 | -0.6576 | 0.2401 | 0.01671 | 0 | 0.95 | 3.060 | 0.301 | 0.775 |
| B | 19.93 | 1273 | -0.01521 | -3.75 | 29.44 | 0.1145 | 98.26 | 193 | 4.426 | 1.505 | 0.527 |

- Dopamine enters the equations ONLY through: `d~` in the MSN gains (beta1, beta2), the s_DA gate in P1/Q1/P2/Q2, the dopamine term of calcium drive (E3), and `H_D` in uptake suppression (E8, k_UD). It does **not** enter glutamate release or clearance directly (E2), and **not** stress (E11).
- With `rho_A = 0` (default) the calcium state `Ca` feeds nothing else, so the dopamine-to-calcium pathway has no downstream effect at the frozen defaults (verified by the `w_D = 0` ablation below).

## 4. Parameter ablations (copies; equations untouched)

### Experiment A

| ablation | calibration unchanged | end class | first crossing pulse k* | boundary ratio alpha* per post-pulse state | critical n* | G_peak | S_peak | S_AUC | W1 D_max | W2 D_max | peak N1 | peak N2 | hours G > G_S | Cy peak | U min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| frozen Reference | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 0.791 | 0.356 | 0.233 | 0.010 | 0.993 |
| A = 0 (no dopamine, cue only) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.212 | 0.007162 | 0.2938 | 0.003088 | 0 | 0.636 | 0.639 | 0.233 | 0.029 | 0.973 |
| c_cue = 0 (dopamine only, no cue) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 0.004 | 0 | 0 | 0.01036 | 1.93e-10 | 0.460 | 0.001 | 0 | 0.000 | 0.998 |
| beta1 = beta2 = 0 (no dopamine gain on activity) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.217 | 0.007365 | 0.2997 | 0.00961 | 0.00462 | 0.644 | 0.637 | 0.233 | 0.029 | 0.971 |
| kappa1 = 0, lambda2 = 0 (no dopamine-gated plasticity) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.165 | 0.002263 | 0.09628 | 0.002378 | 0 | 0.790 | 0.356 | 0.233 | 0.009 | 0.993 |
| w_D = 0 (no dopamine -> astrocytic calcium) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 0.791 | 0.356 | 0.233 | 0.010 | 0.993 |
| k_UD = 0 (no dopamine -> uptake suppression) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.161 | 0.002225 | 0.09518 | 0.01909 | 0.0007268 | 0.791 | 0.355 | 0.233 | 0.009 | 0.994 |
| beta=0, kappa1=lambda2=0 (no DA on activity or plasticity) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.217 | 0.00729 | 0.2974 | 0.002501 | 0 | 0.637 | 0.640 | 0.233 | 0.029 | 0.971 |
| beta=0, kappa1=lambda2=0, w_D=0, k_UD=0 (all direct DA couplings) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 1.212 | 0.007171 | 0.2941 | 0.002297 | 0 | 0.637 | 0.639 | 0.233 | 0.029 | 0.973 |
| c_cue = 0 and A = 0 (no input) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 0.000 | 0 | 0 | 0 | 0 | 0.000 | 0.000 | 0 | 0.000 | 1.000 |

### Experiment A-secondary

| ablation | calibration unchanged | end class | first crossing pulse k* | boundary ratio alpha* per post-pulse state | critical n* | G_peak | S_peak | S_AUC | W1 D_max | W2 D_max | peak N1 | peak N2 | hours G > G_S | Cy peak | U min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| frozen Reference | True | recovered | - | no flip, no flip, no flip, no flip | 8 | 2.060 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 0.799 | 0.449 | 0.95 | 0.301 | 0.775 |
| A = 0 (no dopamine, cue only) | True | recovered | - | no flip, 2.68, 1.83, 1.37 | 6 | 2.213 | 0.1461 | 3.756 | 0.0475 | 0 | 0.736 | 0.744 | 1 | 0.384 | 0.734 |
| c_cue = 0 (dopamine only, no cue) | True | recovered | - | no flip, no flip, no flip, no flip | none (n<=14) | 0.007 | 0 | 0 | 0.0346 | 1.011e-09 | 0.646 | 0.001 | 0 | 0.000 | 0.996 |
| beta1 = beta2 = 0 (no dopamine gain on activity) | True | recovered | - | no flip, no flip, no flip, 1.35 | 6 | 2.230 | 0.1489 | 3.826 | 0.04006 | 0.01636 | 0.747 | 0.741 | 1 | 0.390 | 0.731 |
| kappa1 = 0, lambda2 = 0 (no dopamine-gated plasticity) | True | recovered | - | no flip, no flip, no flip, no flip | 8 | 2.059 | 0.1075 | 2.637 | 0.03657 | 0 | 0.799 | 0.450 | 0.95 | 0.301 | 0.775 |
| w_D = 0 (no dopamine -> astrocytic calcium) | True | recovered | - | no flip, no flip, no flip, no flip | 8 | 2.060 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 0.799 | 0.449 | 0.95 | 0.301 | 0.775 |
| k_UD = 0 (no dopamine -> uptake suppression) | True | recovered | - | no flip, no flip, no flip, no flip | 8 | 2.043 | 0.1055 | 2.59 | 0.04015 | 0.00343 | 0.799 | 0.446 | 0.95 | 0.296 | 0.779 |
| beta=0, kappa1=lambda2=0 (no DA on activity or plasticity) | True | recovered | - | no flip, no flip, no flip, 1.35 | 6 | 2.228 | 0.1483 | 3.81 | 0.04773 | 0 | 0.738 | 0.745 | 1 | 0.388 | 0.731 |
| beta=0, kappa1=lambda2=0, w_D=0, k_UD=0 (all direct DA couplings) | True | recovered | - | no flip, no flip, no flip, no flip | 6 | 2.214 | 0.1462 | 3.758 | 0.0469 | 0 | 0.737 | 0.744 | 1 | 0.384 | 0.734 |
| c_cue = 0 and A = 0 (no input) | True | recovered | - | no flip, no flip, no flip, no flip | none (n<=14) | 0.000 | 0 | 0 | 0 | 0 | 0.000 | 0.000 | 0 | 0.000 | 1.000 |

### Experiment B

| ablation | calibration unchanged | end class | first crossing pulse k* | boundary ratio alpha* per post-pulse state | critical n* | G_peak | S_peak | S_AUC | W1 D_max | W2 D_max | peak N1 | peak N2 | hours G > G_S | Cy peak | U min |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| frozen Reference | True | persistent | 3 | no flip, 1.28, 0.72, 0.08, 0.02 | 3 | 3.426 | 36.76 | 5138 | 0.1239 | 0.02262 | 0.800 | 0.632 | 193 | 1.505 | 0.527 |
| A = 0 (no dopamine, cue only) | True | persistent | 3 | 2.36, 1.04, 0.61, 0.06, 0.02 | 3 | 3.428 | 36.85 | 5257 | 0.1243 | 0 | 0.776 | 0.785 | 197 | 1.505 | 0.527 |
| c_cue = 0 (dopamine only, no cue) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 0.013 | 0 | 0 | 0.07788 | 5.835e-09 | 0.701 | 0.002 | 0 | 0.000 | 0.992 |
| beta1 = beta2 = 0 (no dopamine gain on activity) | True | persistent | 3 | no flip, 1.02, 0.58, 0.06, 0.02 | 3 | 3.440 | 36.88 | 5295 | 0.1239 | 0.04127 | 0.785 | 0.783 | 198 | 1.505 | 0.527 |
| kappa1 = 0, lambda2 = 0 (no dopamine-gated plasticity) | True | persistent | 3 | no flip, 1.28, 0.72, 0.08, 0.02 | 3 | 3.426 | 36.76 | 5138 | 0.1242 | 0 | 0.800 | 0.639 | 193 | 1.505 | 0.527 |
| w_D = 0 (no dopamine -> astrocytic calcium) | True | persistent | 3 | no flip, 1.28, 0.72, 0.08, 0.02 | 3 | 3.426 | 36.76 | 5138 | 0.1239 | 0.02262 | 0.800 | 0.632 | 193 | 1.505 | 0.527 |
| k_UD = 0 (no dopamine -> uptake suppression) | True | persistent | 3 | no flip, 1.30, 0.73, 0.08, 0.02 | 3 | 3.416 | 36.74 | 5117 | 0.1239 | 0.0224 | 0.800 | 0.632 | 192 | 1.505 | 0.527 |
| beta=0, kappa1=lambda2=0 (no DA on activity or plasticity) | True | persistent | 3 | no flip, 1.02, 0.59, 0.06, 0.02 | 3 | 3.439 | 36.87 | 5288 | 0.1243 | 0 | 0.777 | 0.786 | 198 | 1.505 | 0.527 |
| beta=0, kappa1=lambda2=0, w_D=0, k_UD=0 (all direct DA couplings) | True | persistent | 3 | no flip, 1.04, 0.61, 0.06, 0.02 | 3 | 3.428 | 36.85 | 5258 | 0.1243 | 0 | 0.777 | 0.785 | 197 | 1.505 | 0.527 |
| c_cue = 0 and A = 0 (no input) | True | recovered | - | no flip, no flip, no flip, no flip, no flip | none (n<=14) | 0.000 | 0 | 0 | 0 | 0 | 0.000 | 0.000 | 0 | 0.000 | 1.000 |

`alpha*` < 1 means that post-pulse state is already beyond its basin boundary; 'no flip' means the feasible ray from the baseline never reaches the other basin. Where an ablation has a single stable state there is no boundary.

## 5. Dose-response scans

### pulse amplitude A

| value | A: end / k* / G_peak / S_peak | A-secondary: end / k* / G_peak / S_peak | B: end / k* / G_peak / S_peak |
|---|---|---|---|
| 0 | recovered / - / 1.21 / 0.00716 | recovered / - / 2.21 / 0.146 | persistent / 3 / 3.43 / 36.8 |
| 0.5 | recovered / - / 1.20 / 0.00578 | recovered / - / 2.18 / 0.137 | persistent / 3 / 3.43 / 36.8 |
| 1 | recovered / - / 1.18 / 0.0043 | recovered / - / 2.13 / 0.125 | persistent / 3 / 3.43 / 36.8 |
| 2 | recovered / - / 1.16 / 0.00231 | recovered / - / 2.06 / 0.108 | persistent / 3 / 3.43 / 36.8 |
| 3 | recovered / - / 1.16 / 0.00146 | recovered / - / 2.03 / 0.0996 | persistent / 3 / 3.43 / 36.7 |
| 4 | recovered / - / 1.16 / 0.00147 | recovered / - / 2.03 / 0.0972 | persistent / 3 / 3.43 / 36.7 |
| 5 | recovered / - / 1.16 / 0.00148 | recovered / - / 2.03 / 0.0964 | persistent / 3 / 3.43 / 36.7 |

### cue gain c_cue

| value | A: end / k* / G_peak / S_peak | A-secondary: end / k* / G_peak / S_peak | B: end / k* / G_peak / S_peak |
|---|---|---|---|
| 0 | recovered / - / 0.00 / 0 | recovered / - / 0.01 / 0 | recovered / - / 0.01 / 0 |
| 0.25 | recovered / - / 0.54 / 0 | recovered / - / 0.64 / 0 | recovered / - / 0.65 / 0 |
| 0.5 | recovered / - / 1.16 / 0.00231 | recovered / - / 2.06 / 0.108 | persistent / 3 / 3.43 / 36.8 |
| 0.75 | recovered / - / 2.31 / 0.0611 | persistent / 3 / 4.06 / 38.3 | persistent / 1 / 4.62 / 37.5 |
| 1 | recovered / - / 3.50 / 0.165 | persistent / 2 / 5.46 / 38.4 | persistent / 1 / 5.78 / 37.8 |
| 1.5 | persistent / 3 / 5.75 / 38.4 | persistent / 1 / 7.69 / 38.4 | persistent / 1 / 8.12 / 37.9 |
| 2 | persistent / 2 / 7.33 / 38.4 | persistent / 1 / 9.91 / 38.4 | persistent / 1 / 10.49 / 38 |

### Cue-exposure product c_cue x tau_p (Experiment B base: n 5, A 2, T_int 24 h; only tau_p and c_cue vary)

| c_cue \ tau_p | 0.1 h | 0.25 h | 0.5 h | 1 h |
|---|---|---|---|---|
| 0.25 | product 0.025: recovered (k*=-) | product 0.0625: recovered (k*=-) | product 0.125: recovered (k*=-) | product 0.25: recovered (k*=-) |
| 0.5 | product 0.05: recovered (k*=-) | product 0.125: recovered (k*=-) | product 0.25: persistent (k*=3) | product 0.5: persistent (k*=2) |
| 1 | product 0.1: recovered (k*=-) | product 0.25: persistent (k*=2) | product 0.5: persistent (k*=1) | product 1: persistent (k*=1) |
| 2 | product 0.2: persistent (k*=2) | product 0.5: persistent (k*=1) | product 1: persistent (k*=1) | product 2: persistent (k*=1) |

If the end class depended on the product alone, entries with equal product would agree; dopamine's own time course (tau_D, tau_p) also changes with tau_p, so the product is only an approximate organiser.

## 6. Relative contribution to the transition into the persistent state (Experiment B and A-secondary)

- **B** (frozen Reference: persistent): ablations that change the end class: c_cue = 0 (dopamine only, no cue) -> recovered, c_cue = 0 and A = 0 (no input) -> recovered.
- **A-secondary** (frozen Reference: recovered): ablations that change the end class: **none**.

- **A:** removing dopamine (A = 0) changes G_peak 1.165 -> 1.212 and S_peak 0.002313 -> 0.007162 (end class recovered -> recovered; critical n* none -> none); removing the cue (c_cue = 0) changes G_peak to 0.004 and S_peak to 0 (end class recovered).
- **A-secondary:** removing dopamine (A = 0) changes G_peak 2.060 -> 2.213 and S_peak 0.1077 -> 0.1461 (end class recovered -> recovered; critical n* 8 -> 6); removing the cue (c_cue = 0) changes G_peak to 0.007 and S_peak to 0 (end class recovered).
- **B:** removing dopamine (A = 0) changes G_peak 3.426 -> 3.428 and S_peak 36.76 -> 36.85 (end class persistent -> persistent; critical n* 3 -> 3); removing the cue (c_cue = 0) changes G_peak to 0.013 and S_peak to 0 (end class recovered).

### 6b. How does dopamine change the build-up? (per-pulse verification, A = 2 vs A = 0, otherwise identical)

An earlier hypothesis (dopamine raises firing -> more adenosine -> A1 lowers release) was CHECKED and is **not** supported by these numbers; the verified route is below.

**A-secondary**

| A | pulse | G peak | U at onset | S at onset | mean A1 occupancy | mean release drive r | mean Nbar | stress integral: glutamate | stress integral: activity |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 2.4384 | 1.0000 | 0 | 0.6730 | 1.1971 | 0.630 | 0.0279 | 0.0018 |
| 2 | 2 | 2.5859 | 0.9590 | 0.00284 | 0.6734 | 1.1970 | 0.647 | 0.0415 | 0.00296 |
| 2 | 3 | 2.8121 | 0.8987 | 0.00478 | 0.6741 | 1.1966 | 0.674 | 0.0651 | 0.00491 |
| 2 | 4 | 3.0598 | 0.8360 | 0.00812 | 0.6750 | 1.1963 | 0.705 | 0.0943 | 0.00728 |
| 0 | 1 | 2.4279 | 1.0000 | 0 | 0.6753 | 1.1961 | 0.808 | 0.0273 | 0.015 |
| 0 | 2 | 2.6308 | 0.9440 | 0.00411 | 0.6757 | 1.1959 | 0.833 | 0.0464 | 0.0169 |
| 0 | 3 | 2.9223 | 0.8678 | 0.00706 | 0.6766 | 1.1955 | 0.864 | 0.078 | 0.0194 |
| 0 | 4 | 3.2134 | 0.7962 | 0.0121 | 0.6775 | 1.1951 | 0.889 | 0.115 | 0.0217 |

**B (first 3 pulses)**

| A | pulse | G peak | U at onset | S at onset | mean A1 occupancy | mean release drive r | mean Nbar | stress integral: glutamate | stress integral: activity |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 2.4769 | 1.0000 | 0 | 0.6765 | 1.1956 | 0.629 | 0.0855 | 0.00342 |
| 2 | 2 | 2.8826 | 0.8957 | 0.0092 | 0.6782 | 1.1948 | 0.678 | 0.175 | 0.0104 |
| 2 | 3 | 3.4433 | 0.7628 | 0.0246 | 0.6810 | 1.1935 | 0.753 | 0.315 | 0.022 |
| 0 | 1 | 2.4546 | 1.0000 | 0 | 0.6808 | 1.1936 | 0.838 | 0.0826 | 0.0344 |
| 0 | 2 | 2.9424 | 0.8756 | 0.0125 | 0.6825 | 1.1929 | 0.891 | 0.191 | 0.0425 |
| 0 | 3 | 3.5499 | 0.7346 | 0.0351 | 0.6849 | 1.1918 | 0.933 | 0.379 | 0.0502 |

- **A-secondary:** with dopamine vs without, pulse 1 (identical start): G peak +0.0105, mean A1 occupancy -0.0022, mean Nbar -0.179, activity-driven stress integral x0.12; at the last pulse: U at onset +0.0397, G peak -0.1536.
- **B (first 3 pulses):** with dopamine vs without, pulse 1 (identical start): G peak +0.0224, mean A1 occupancy -0.0043, mean Nbar -0.209, activity-driven stress integral x0.10; at the last pulse: U at onset +0.0282, G peak -0.1065.

**Reading, conditional on these numbers:** the transition is carried by cue-driven release -> ambient glutamate (G above G_S) -> stress -> reactivity -> cytokine -> lower uptake. Dopamine does not drive it. Within pulse 1 dopamine changes G only slightly (and, here, in the direction of a slightly higher peak, because the dopamine-lowered firing produces a little less adenosine). Over the pulse sequence, dopamine's D2-divisor effect LOWERS mean activity Nbar, which shrinks the activity-driven stress term `sigma_N [Nbar - N_S]+`; less stress means slower loss of uptake U and lower later glutamate peaks. Removing dopamine therefore raises S_peak and G_peak and lowers the critical pulse count in A-secondary. The net effect of dopamine is thus protective through lower mean activity in the frozen mathematical Reference; it is not an adenosine effect. This is a property of the equations, not a biological claim.

## 7. Adequacy assessment and structural limitations (no change made)

- **What the equations do:** dopamine (as `d~`) scales D1 gain, divides D2 drive, gates plasticity, drives astrocytic calcium, and suppresses uptake slowly. The transition into the persistent state runs through glutamate (E2) -> stress (E11) -> reactivity/cytokine (E6, E7) -> uptake (E8).
- **Limitation 1:** nothing couples dopamine to glutamate release or clearance directly, and nothing couples dopamine to stress except slowly through `U` (k_UD) and through firing (`sigma_N` term, which is small here). So pulse amplitude `A` can matter only weakly for the transition. This is a property of the frozen mathematical Reference, not a biological finding.
- **Limitation 2:** the cue (`c_cue`) is a separate input that co-occurs with each pulse; it is the dominant controller of glutamate. 'Dopamine-related input' and 'cue' are therefore partially confounded in the protocol parameters (tau_p scales both).
- **Limitation 3:** with `rho_A = 0` the dopamine-to-astrocytic-calcium pathway is a dead end (Ca feeds nothing).
- **Limitation 4:** D1 firing is near saturation during pulses (logistic ceiling), so contributions to N are not additive and dopamine's gain effect on N1 is partly hidden.
- **Options for a FUTURE, separately approved change (none implemented):** (a) a dopamine term on glutamate release (for example presynaptic D2 inhibition of cortico-striatal release; literature status unverified); (b) a dopamine- or activity-dependent metabolic term in stress; (c) separating the cue from the dopamine pulse in the protocol; (d) switching `rho_A` on (existing switch, contested mechanism) so that dopamine-evoked calcium has a downstream effect; (e) lowering circuit saturation (`kappa_N`) to make dopamine gain visible. Each changes the mathematical Reference and must be compared against the frozen one.

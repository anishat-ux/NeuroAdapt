# Sensitivity analysis and structural variants

EXPLORATORY and NOT validated. Frozen defaults are the reproducibility reference (config hash `57c5fec3b47f18f3...`). Results are emergent properties of exploratory parameters; they say nothing about human neural systems, and the glial presets are hypothetical perturbations, not bipolar-disorder profiles.

- Protocols: **Experiment B** = n=5, A=2, T_int=24 h, tau_p=0.5 h, T_rec=168 h; **Experiment A** = n=5, A=2, T_int=24 h, tau_p=0.1 h, T_rec=336 h; **Experiment A2** = n=4, A=2, T_int=24 h, tau_p=0.25 h, T_rec=336 h
- Solver: Radau rtol 1e-06, atol 1e-08 (convergence study).
- Neutral bands 1%, 5%, 10% always shown with raw differences. No outcome is combined into a score.

## A. Local one-at-a-time screening around the frozen Reference

134 perturbations: valid_quiescent: 134.

Frozen Reference: Experiment B: persistent; Experiment A: recovered; Experiment A2: recovered.

**Experiment B: perturbations that CHANGE the Reference outcome class** (frozen Reference = persistent): 2

| parameter | multiplier | value | end class |
|---|---|---|---|
| G_S | x1.25 | 2.5 | recovered |
| c_cue | x0.8 | 0.4 | recovered |

**Experiment A: perturbations that CHANGE the Reference outcome class** (frozen Reference = recovered): 0

**Experiment A2: perturbations that CHANGE the Reference outcome class** (frozen Reference = recovered): 2

| parameter | multiplier | value | end class |
|---|---|---|---|
| G_S | x0.8 | 1.6 | persistent |
| c_cue | x1.25 | 0.625 | persistent |

**Largest local effects on Reference outcomes under Experiment A** (relative change of the outcome for x0.8 / x1.25; recovery-time rows only when uncensored in both):

| Outcome | parameter (mult) | frozen value | perturbed value | relative change |
|---|---|---|---|---|
| S_AUC | G_S (x0.8) | 0.09774 | 1.199 | +11.3 |
| S_AUC | c_cue (x1.25) | 0.09774 | 0.8217 | +7.41 |
| S_AUC | V_G (x1.25) | 0.09774 | 0.3551 | +2.63 |
| S_AUC | N_S (x0.8) | 0.09774 | 0.3054 | +2.12 |
| S_AUC | K_G (x0.8) | 0.09774 | 0.2536 | +1.59 |
| W1_D_max | W_max (x1.25) | 0.01894 | 0.02946 | +0.556 |
| W1_D_max | W_max (x0.8) | 0.01894 | 0.01053 | -0.444 |
| W1_D_max | kappa1 (x1.25) | 0.01894 | 0.0241 | +0.273 |
| W1_D_max | G_S (x0.8) | 0.01894 | 0.0146 | -0.229 |
| W1_D_max | kappa1 (x0.8) | 0.01894 | 0.01478 | -0.219 |
| peak_N1_max | kappa_N (x0.8) | 0.7911 | 0.7703 | -0.0263 |
| peak_N1_max | c_cue (x0.8) | 0.7911 | 0.7795 | -0.0146 |
| peak_N1_max | beta1 (x0.8) | 0.7911 | 0.7837 | -0.00942 |
| peak_N1_max | kappa_N (x1.25) | 0.7911 | 0.7981 | +0.00881 |
| peak_N1_max | c_cue (x1.25) | 0.7911 | 0.7974 | +0.00793 |
| rec_overall | G_S (x0.8) | 129.6 | 203.7 | +0.572 |
| rec_overall | c_cue (x1.25) | 129.6 | 172.7 | +0.333 |
| rec_overall | inv_tau_W1 (x0.8) | 129.6 | 162.4 | +0.254 |
| rec_overall | W_max (x0.8) | 129.6 | 106.9 | -0.175 |
| rec_overall | inv_tau_W1 (x1.25) | 129.6 | 107.1 | -0.173 |

## B. Latin-hypercube sample of the registered ranges

900 draws: valid_quiescent: 212, rejected_calibration: 514, valid_non_quiescent: 174; rejection reasons: {'xi': 191, 'C_S': 411}. Only **valid quiescent** draws (212) are analysed; the rest are reported, not hidden. (The registered ranges are broad; 'rejected_calibration' = a validity condition such as xi <= 1 or C_S >= Cy0 fails.)

### B1. Reference outcome class across the valid sample

| Protocol | recovered | persistent | unsettled |
|---|---|---|---|
| Experiment B | 54 (25%) | 158 (75%) | 0 |
| Experiment A | 71 (33%) | 141 (67%) | 0 |
| Experiment A2 | 60 (28%) | 152 (72%) | 0 |

### B2. PRCC of parameters vs Reference outcomes (rank-based, valid quiescent draws)

- Experiment B, **persistent (0/1)**: psi2 (+0.36), inv_tau_W2 (-0.30), c_cue (+0.29), eta2 (+0.29), kappa_N (+0.25), zeta (+0.22)
- Experiment B, **S_AUC**: c_cue (+0.61), N_S (-0.41), sigma_N (+0.28), q_M (+0.27), zeta (+0.26), k_MS (+0.25)
- Experiment B, **W1_D_max**: eta1 (+0.68), K_P (-0.43), kappa1 (+0.37), inv_tau_W1 (-0.36), zeta (+0.33), c_cue (+0.30)
- Experiment B, **peak_N1_max**: c_cue (+0.84), kappa_N (+0.72), beta1 (+0.65), zeta (+0.53), k_G (-0.33), eps_pre (-0.22)
- Experiment A, **persistent (0/1)**: psi2 (+0.41), kappa_N (+0.41), eta2 (+0.36), inv_tau_W2 (-0.33), c_cue (+0.26), W_max (+0.26)
- Experiment A, **S_AUC**: c_cue (+0.62), N_S (-0.52), G_S (-0.31), k_UC (+0.28), kappa0 (-0.25), sigma_N (+0.25)
- Experiment A, **W1_D_max**: eta1 (+0.57), c_cue (+0.42), zeta (+0.38), K_P (-0.38), kappa1 (+0.30), k_UC (+0.29)
- Experiment A, **peak_N1_max**: c_cue (+0.88), kappa_N (+0.78), beta1 (+0.66), zeta (+0.56), tau_D (-0.47), eps_pre (-0.30)
- Experiment A2, **persistent (0/1)**: psi2 (+0.32), kappa_N (+0.31), eta2 (+0.31), inv_tau_W2 (-0.31), c_cue (+0.27), zeta (+0.25)
- Experiment A2, **S_AUC**: c_cue (+0.61), N_S (-0.45), zeta (+0.27), sigma_N (+0.26), sigma_G (+0.24), k_MS (+0.23)
- Experiment A2, **W1_D_max**: eta1 (+0.66), K_P (-0.44), c_cue (+0.42), zeta (+0.39), kappa1 (+0.32), k_UC (+0.28)
- Experiment A2, **peak_N1_max**: c_cue (+0.87), kappa_N (+0.75), beta1 (+0.67), zeta (+0.58), eps_pre (-0.28), tau_D (-0.24)

(n = 212 valid draws; PRCC measures monotone association controlling for the other parameters, not causation, and the estimates are noisy at this sample size.)

### B3. 2x2 contrasts across the valid sample (M_bias +0.5; glial presets in their default direction)

Counts of each label for alt-vs-Reference-cell differences in the REPEATED-input run, at the 5% neutral band (1% and 10% in the CSV). `higher/lower` have no better/worse convention; `worse/better` apply only to outcomes with one (stress, synaptic deviation, recovery time). `no stable baseline` = the altered cell has no low-stress baseline.

#### Experiment B, G1 (reduce), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 19 | 0 | 0 | 111 | 1 | 81 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 6 | 0 | 0 | 80 | 1 | 125 |
| W1_D_max | glia | 33 | 0 | 0 | 30 | 68 | 81 |
| W1_D_max | M_bias | 57 | 0 | 0 | 41 | 68 | 46 |
| W1_D_max | both | 10 | 0 | 0 | 24 | 53 | 125 |
| W2_D_max | glia | 59 | 0 | 0 | 35 | 37 | 81 |
| W2_D_max | M_bias | 99 | 0 | 0 | 41 | 26 | 46 |
| W2_D_max | both | 32 | 0 | 0 | 30 | 25 | 125 |
| peak_N1_max | glia | 25 | 2 | 104 | 0 | 0 | 81 |
| peak_N1_max | M_bias | 44 | 7 | 115 | 0 | 0 | 46 |
| peak_N1_max | both | 5 | 4 | 78 | 0 | 0 | 125 |
| rec_overall | glia | 1 | 0 | 0 | 6 | 3 | 202 |
| rec_overall | M_bias | 3 | 0 | 0 | 5 | 2 | 202 |
| rec_overall | both | 1 | 0 | 0 | 6 | 2 | 203 |

#### Experiment B, G2 (increase), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 149 | 0 | 0 | 42 | 0 | 21 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 19 | 0 | 0 | 128 | 0 | 65 |
| W1_D_max | glia | 170 | 0 | 0 | 11 | 10 | 21 |
| W1_D_max | M_bias | 57 | 0 | 0 | 41 | 68 | 46 |
| W1_D_max | both | 43 | 0 | 0 | 40 | 64 | 65 |
| W2_D_max | glia | 166 | 0 | 0 | 15 | 10 | 21 |
| W2_D_max | M_bias | 99 | 0 | 0 | 41 | 26 | 46 |
| W2_D_max | both | 85 | 0 | 0 | 38 | 24 | 65 |
| peak_N1_max | glia | 174 | 0 | 17 | 0 | 0 | 21 |
| peak_N1_max | M_bias | 44 | 7 | 115 | 0 | 0 | 46 |
| peak_N1_max | both | 34 | 7 | 106 | 0 | 0 | 65 |
| rec_overall | glia | 6 | 0 | 0 | 4 | 2 | 200 |
| rec_overall | M_bias | 3 | 0 | 0 | 5 | 2 | 202 |
| rec_overall | both | 2 | 0 | 0 | 6 | 2 | 202 |

#### Experiment B, G3 (reduce), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 195 | 0 | 0 | 17 | 0 | 0 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 24 | 0 | 0 | 139 | 0 | 49 |
| W1_D_max | glia | 205 | 0 | 0 | 5 | 2 | 0 |
| W1_D_max | M_bias | 57 | 0 | 0 | 41 | 68 | 46 |
| W1_D_max | both | 51 | 0 | 0 | 44 | 68 | 49 |
| W2_D_max | glia | 201 | 0 | 0 | 11 | 0 | 0 |
| W2_D_max | M_bias | 99 | 0 | 0 | 41 | 26 | 46 |
| W2_D_max | both | 93 | 0 | 0 | 43 | 27 | 49 |
| peak_N1_max | glia | 209 | 0 | 3 | 0 | 0 | 0 |
| peak_N1_max | M_bias | 44 | 7 | 115 | 0 | 0 | 46 |
| peak_N1_max | both | 41 | 7 | 115 | 0 | 0 | 49 |
| rec_overall | glia | 9 | 0 | 0 | 1 | 1 | 201 |
| rec_overall | M_bias | 3 | 0 | 0 | 5 | 2 | 202 |
| rec_overall | both | 3 | 0 | 0 | 5 | 2 | 202 |

#### Experiment B, G4 (increase), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 205 | 0 | 0 | 0 | 7 | 0 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 27 | 0 | 0 | 138 | 0 | 47 |
| W1_D_max | glia | 209 | 0 | 0 | 0 | 3 | 0 |
| W1_D_max | M_bias | 57 | 0 | 0 | 41 | 68 | 46 |
| W1_D_max | both | 57 | 0 | 0 | 41 | 67 | 47 |
| W2_D_max | glia | 208 | 0 | 0 | 0 | 4 | 0 |
| W2_D_max | M_bias | 99 | 0 | 0 | 41 | 26 | 46 |
| W2_D_max | both | 99 | 0 | 0 | 41 | 25 | 47 |
| peak_N1_max | glia | 212 | 0 | 0 | 0 | 0 | 0 |
| peak_N1_max | M_bias | 44 | 7 | 115 | 0 | 0 | 46 |
| peak_N1_max | both | 44 | 7 | 114 | 0 | 0 | 47 |
| rec_overall | glia | 9 | 0 | 0 | 1 | 0 | 202 |
| rec_overall | M_bias | 3 | 0 | 0 | 5 | 2 | 202 |
| rec_overall | both | 4 | 0 | 0 | 4 | 2 | 202 |

#### Experiment A, G1 (reduce), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 20 | 0 | 0 | 110 | 1 | 81 |
| S_AUC | M_bias | 28 | 0 | 0 | 138 | 0 | 46 |
| S_AUC | both | 8 | 0 | 0 | 78 | 1 | 125 |
| W1_D_max | glia | 45 | 0 | 0 | 41 | 45 | 81 |
| W1_D_max | M_bias | 68 | 0 | 0 | 61 | 37 | 46 |
| W1_D_max | both | 20 | 0 | 0 | 29 | 38 | 125 |
| W2_D_max | glia | 67 | 0 | 0 | 36 | 28 | 81 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 42 | 0 | 0 | 28 | 17 | 125 |
| peak_N1_max | glia | 22 | 8 | 101 | 0 | 0 | 81 |
| peak_N1_max | M_bias | 43 | 14 | 109 | 0 | 0 | 46 |
| peak_N1_max | both | 6 | 8 | 73 | 0 | 0 | 125 |
| rec_overall | glia | 7 | 0 | 0 | 20 | 11 | 174 |
| rec_overall | M_bias | 15 | 0 | 0 | 18 | 8 | 171 |
| rec_overall | both | 5 | 0 | 0 | 17 | 9 | 181 |

#### Experiment A, G2 (increase), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 148 | 0 | 0 | 43 | 0 | 21 |
| S_AUC | M_bias | 28 | 0 | 0 | 138 | 0 | 46 |
| S_AUC | both | 20 | 0 | 0 | 127 | 0 | 65 |
| W1_D_max | glia | 156 | 0 | 0 | 21 | 14 | 21 |
| W1_D_max | M_bias | 68 | 0 | 0 | 61 | 37 | 46 |
| W1_D_max | both | 46 | 0 | 0 | 61 | 40 | 65 |
| W2_D_max | glia | 165 | 0 | 0 | 21 | 5 | 21 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 86 | 0 | 0 | 39 | 22 | 65 |
| peak_N1_max | glia | 174 | 1 | 16 | 0 | 0 | 21 |
| peak_N1_max | M_bias | 43 | 14 | 109 | 0 | 0 | 46 |
| peak_N1_max | both | 33 | 14 | 100 | 0 | 0 | 65 |
| rec_overall | glia | 24 | 0 | 0 | 12 | 4 | 172 |
| rec_overall | M_bias | 15 | 0 | 0 | 18 | 8 | 171 |
| rec_overall | both | 9 | 0 | 0 | 19 | 7 | 177 |

#### Experiment A, G3 (reduce), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 188 | 0 | 0 | 24 | 0 | 0 |
| S_AUC | M_bias | 28 | 0 | 0 | 138 | 0 | 46 |
| S_AUC | both | 25 | 0 | 0 | 138 | 0 | 49 |
| W1_D_max | glia | 206 | 0 | 0 | 4 | 2 | 0 |
| W1_D_max | M_bias | 68 | 0 | 0 | 61 | 37 | 46 |
| W1_D_max | both | 64 | 0 | 0 | 60 | 39 | 49 |
| W2_D_max | glia | 205 | 0 | 0 | 7 | 0 | 0 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 99 | 0 | 0 | 41 | 23 | 49 |
| peak_N1_max | glia | 209 | 0 | 3 | 0 | 0 | 0 |
| peak_N1_max | M_bias | 43 | 14 | 109 | 0 | 0 | 46 |
| peak_N1_max | both | 42 | 14 | 107 | 0 | 0 | 49 |
| rec_overall | glia | 39 | 0 | 0 | 3 | 0 | 170 |
| rec_overall | M_bias | 15 | 0 | 0 | 18 | 8 | 171 |
| rec_overall | both | 14 | 0 | 0 | 18 | 9 | 171 |

#### Experiment A, G4 (increase), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 211 | 0 | 0 | 0 | 1 | 0 |
| S_AUC | M_bias | 28 | 0 | 0 | 138 | 0 | 46 |
| S_AUC | both | 28 | 0 | 0 | 137 | 0 | 47 |
| W1_D_max | glia | 209 | 0 | 0 | 0 | 3 | 0 |
| W1_D_max | M_bias | 68 | 0 | 0 | 61 | 37 | 46 |
| W1_D_max | both | 68 | 0 | 0 | 59 | 38 | 47 |
| W2_D_max | glia | 211 | 0 | 0 | 0 | 1 | 0 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 102 | 0 | 0 | 41 | 22 | 47 |
| peak_N1_max | glia | 212 | 0 | 0 | 0 | 0 | 0 |
| peak_N1_max | M_bias | 43 | 14 | 109 | 0 | 0 | 46 |
| peak_N1_max | both | 43 | 14 | 108 | 0 | 0 | 47 |
| rec_overall | glia | 42 | 0 | 0 | 0 | 0 | 170 |
| rec_overall | M_bias | 15 | 0 | 0 | 18 | 8 | 171 |
| rec_overall | both | 15 | 0 | 0 | 18 | 8 | 171 |

#### Experiment A2, G1 (reduce), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 22 | 0 | 0 | 108 | 1 | 81 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 7 | 0 | 0 | 79 | 1 | 125 |
| W1_D_max | glia | 35 | 0 | 0 | 35 | 61 | 81 |
| W1_D_max | M_bias | 59 | 0 | 0 | 53 | 54 | 46 |
| W1_D_max | both | 11 | 0 | 0 | 25 | 51 | 125 |
| W2_D_max | glia | 67 | 0 | 0 | 32 | 32 | 81 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 40 | 0 | 0 | 25 | 22 | 125 |
| peak_N1_max | glia | 24 | 5 | 102 | 0 | 0 | 81 |
| peak_N1_max | M_bias | 43 | 10 | 113 | 0 | 0 | 46 |
| peak_N1_max | both | 5 | 5 | 77 | 0 | 0 | 125 |
| rec_overall | glia | 5 | 0 | 0 | 16 | 5 | 186 |
| rec_overall | M_bias | 7 | 0 | 0 | 14 | 6 | 185 |
| rec_overall | both | 1 | 0 | 0 | 17 | 6 | 188 |

#### Experiment A2, G2 (increase), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 150 | 0 | 0 | 41 | 0 | 21 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 20 | 0 | 0 | 127 | 0 | 65 |
| W1_D_max | glia | 165 | 0 | 0 | 17 | 9 | 21 |
| W1_D_max | M_bias | 59 | 0 | 0 | 53 | 54 | 46 |
| W1_D_max | both | 41 | 0 | 0 | 52 | 54 | 65 |
| W2_D_max | glia | 169 | 0 | 0 | 16 | 6 | 21 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 84 | 0 | 0 | 41 | 22 | 65 |
| peak_N1_max | glia | 175 | 0 | 16 | 0 | 0 | 21 |
| peak_N1_max | M_bias | 43 | 10 | 113 | 0 | 0 | 46 |
| peak_N1_max | both | 38 | 7 | 102 | 0 | 0 | 65 |
| rec_overall | glia | 18 | 0 | 0 | 9 | 1 | 184 |
| rec_overall | M_bias | 7 | 0 | 0 | 14 | 6 | 185 |
| rec_overall | both | 3 | 0 | 0 | 16 | 6 | 187 |

#### Experiment A2, G3 (reduce), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 194 | 0 | 0 | 18 | 0 | 0 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 25 | 0 | 0 | 138 | 0 | 49 |
| W1_D_max | glia | 205 | 0 | 0 | 5 | 2 | 0 |
| W1_D_max | M_bias | 59 | 0 | 0 | 53 | 54 | 46 |
| W1_D_max | both | 54 | 0 | 0 | 53 | 56 | 49 |
| W2_D_max | glia | 203 | 0 | 0 | 9 | 0 | 0 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 98 | 0 | 0 | 41 | 24 | 49 |
| peak_N1_max | glia | 209 | 0 | 3 | 0 | 0 | 0 |
| peak_N1_max | M_bias | 43 | 10 | 113 | 0 | 0 | 46 |
| peak_N1_max | both | 41 | 9 | 113 | 0 | 0 | 49 |
| rec_overall | glia | 26 | 0 | 0 | 3 | 0 | 183 |
| rec_overall | M_bias | 7 | 0 | 0 | 14 | 6 | 185 |
| rec_overall | both | 7 | 0 | 0 | 14 | 6 | 185 |

#### Experiment A2, G4 (increase), M_alt = +0.5

| Outcome | contrast | neutral | higher | lower | worse | better | no baseline / censored |
|---|---|---|---|---|---|---|---|
| S_AUC | glia | 210 | 0 | 0 | 0 | 2 | 0 |
| S_AUC | M_bias | 27 | 0 | 0 | 139 | 0 | 46 |
| S_AUC | both | 27 | 0 | 0 | 138 | 0 | 47 |
| W1_D_max | glia | 209 | 0 | 0 | 0 | 3 | 0 |
| W1_D_max | M_bias | 59 | 0 | 0 | 53 | 54 | 46 |
| W1_D_max | both | 62 | 0 | 0 | 50 | 53 | 47 |
| W2_D_max | glia | 209 | 0 | 0 | 0 | 3 | 0 |
| W2_D_max | M_bias | 102 | 0 | 0 | 41 | 23 | 46 |
| W2_D_max | both | 102 | 0 | 0 | 41 | 22 | 47 |
| peak_N1_max | glia | 212 | 0 | 0 | 0 | 0 | 0 |
| peak_N1_max | M_bias | 43 | 10 | 113 | 0 | 0 | 46 |
| peak_N1_max | both | 43 | 10 | 112 | 0 | 0 | 47 |
| rec_overall | glia | 29 | 0 | 0 | 0 | 0 | 183 |
| rec_overall | M_bias | 7 | 0 | 0 | 14 | 6 | 185 |
| rec_overall | both | 6 | 0 | 0 | 14 | 7 | 185 |

The altered cell can be higher, lower, equal, better or worse depending on the sampled parameters; no direction is built in. Counts are properties of the sampled box, not probabilities for any real population.

## C. Structural variants (2x2 under each experiment; one named change at a time)

### frozen Reference

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### r7 = 3 (non-quiescent reference baseline)

Reference baseline: NON-QUIESCENT (Mr0 = 0.23).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: NO BASELINE | c11:G2: NO BASELINE | c01:G3: NO BASELINE | c11:G3: NO BASELINE | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: NO BASELINE | c11:G2: NO BASELINE | c01:G3: NO BASELINE | c11:G3: NO BASELINE | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: NO BASELINE | c11:G2: NO BASELINE | c01:G3: NO BASELINE | c11:G3: NO BASELINE | c01:G4: persistent | c11:G4: persistent

### r7 = 30

Reference baseline: quiescent (Mr0 = 0.00406).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### r7 = 3000

Reference baseline: quiescent (Mr0 = 4.12e-07).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### surge a_S = 100, r7 = 300

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### surge a_S = 100, r7 = 30

Reference baseline: quiescent (Mr0 = 0.00406).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### rho_A on (2)

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### psi2 on (0.1)

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### rho_A and psi2 on

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### persistent plasticity (1/tau_W = 0)

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: unsettled | c10: unsettled | c01:G1: unsettled | c11:G1: NO BASELINE | c01:G2: unsettled | c11:G2: unsettled | c01:G3: unsettled | c11:G3: unsettled | c01:G4: unsettled | c11:G4: unsettled
- Experiment A end class per cell: c00: recovered | c10: unsettled | c01:G1: unsettled | c11:G1: NO BASELINE | c01:G2: unsettled | c11:G2: unsettled | c01:G3: unsettled | c11:G3: unsettled | c01:G4: recovered | c11:G4: unsettled
- Experiment A2 end class per cell: c00: unsettled | c10: unsettled | c01:G1: unsettled | c11:G1: NO BASELINE | c01:G2: unsettled | c11:G2: unsettled | c01:G3: unsettled | c11:G3: unsettled | c01:G4: unsettled | c11:G4: unsettled

### L1 k_Cy = 0

Reference baseline: quiescent (Mr0 = 2.47e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### L2 k_Cy = k_MS = 0

Reference baseline: quiescent (Mr0 = 2.47e-05).

- Experiment B end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: recovered | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: recovered | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A2 end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: recovered | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered

### L4 k_Ru = 0

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### L5 nu = 0

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: persistent | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: persistent | c11:G2: persistent | c01:G3: persistent | c11:G3: persistent | c01:G4: persistent | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### k_UC = 0

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent
- Experiment A end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A2 end class per cell: c00: recovered | c10: persistent | c01:G1: persistent | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: persistent | c01:G3: recovered | c11:G3: persistent | c01:G4: recovered | c11:G4: persistent

### sigma_G = 0

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A2 end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: NO BASELINE | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered

### k_MS = 0

Reference baseline: quiescent (Mr0 = 4.11e-05).

- Experiment B end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: recovered | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: recovered | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered
- Experiment A2 end class per cell: c00: recovered | c10: recovered | c01:G1: recovered | c11:G1: recovered | c01:G2: recovered | c11:G2: recovered | c01:G3: recovered | c11:G3: recovered | c01:G4: recovered | c11:G4: recovered

## Not completed, and why

- **Morris screening and Sobol indices were not run.** About 74% of draws from the registered ranges violate a validity condition or have a non-quiescent baseline (see section B), so one-at-a-time steps rarely have two valid endpoints and variance decomposition needs independent inputs. Local one-at-a-time screening and LHS+PRCC on the valid subset replace them. Running Sobol would require re-parameterising the constrained parameters (for example defining `C_S` and `f_conv` relative to their maximum admissible values); that is a modelling decision for review.
- PRCC and label counts are descriptive for the sampled box, not probabilities for any population.

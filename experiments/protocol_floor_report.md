# Protocol recovery, confirmation interval and outcome-floor report (Decision 1)

Exploratory; the Reference is a **mathematical reference condition**, not a biologically established typical neural system. Protocol values are unchanged: Experiment A is provisionally accepted by the user; A-secondary is retained; B is preserved. No protocol was or will be changed on the basis of altered-condition outcomes.

- Config hash `57c5fec3b47f18f3bc6e0df3dd7b0d261dfa1d9d6d1c0390f0b1c6c65e5cdaf6`
- Confirmation interval `T_conf` = 24 h; recovery tolerance `|x - b_x| <= max(f * s_x, floor_x)` with f = 0.05 (also 0.01, 0.05, 0.1), `s_x` = the peak excursion of x in the run (state-specific), floors G 0.001, S 0.001, U 0.001, W1 0.001, W2 0.001, Mr 0.0001, Cy 0.0001.
- Outcome floors: peak_N 0.001, peak_G 0.001, S_peak 0.001, S_AUC 0.01, D_W 0.001, residual 0.001, recovery_time 0.5. Neutral-band rule: neutral if `|Delta| <= max(f_band * |Y_ref|, floor)`, f_band in 1%, 5%, 10%.
- A run is censored for recovery if it cannot be confirmed within `T_rec - T_conf`.

## Solver rtol 1e-06 (atol 1e-08)

### Experiment A: n=5, A=2, T_int=24 h, tau_p=0.1 h, T_rec=336 h

- **End class:** recovered; overall recovery: **uncensored**, 129.6 h, limiting variable W1; censoring limit T_rec - T_conf = 312 h.

| variable | recovery time (h) | s_x | tolerance | status |
|---|---|---|---|---|
| G | 0.2 | 1.165 | 0.05825 |  |
| S | 8.5 | 0.002313 | 0.001 |  |
| U | 107.3 | 0.007493 | 0.001 |  |
| W1 | 129.6 | 0.01894 | 0.001 |  |
| W2 | 0.0 | 0.0007313 | 0.001 | unperturbed |
| Mr | 76.9 | 0.004822 | 0.0002411 |  |
| Cy | 79.3 | 0.009522 | 0.0004761 |  |

| outcome | Reference value | floor | value / floor | smallest altered |Delta| outside neutral band (1% / 5% / 10%) |
|---|---|---|---|---|
| peak N1 (max over pulses) | 0.7911 | 0.001 | 791 | 0.00791 / 0.0396 / 0.0791 |
| peak N2 | 0.3559 | 0.001 | 356 | 0.00356 / 0.0178 / 0.0356 |
| G_peak | 1.165 | 0.001 | 1.16e+03 | 0.0116 / 0.0582 / 0.116 |
| S_peak | 0.002313 | 0.001 | 2.31 | 0.001 / 0.001 / 0.001 |
| S_AUC | 0.09774 | 0.01 | 9.77 | 0.01 / 0.01 / 0.01 |
| W1 D_max | 0.01894 | 0.001 | 18.9 | 0.001 / 0.001 / 0.00189 |
| W2 D_max | 0.0007313 | 0.001 | 0.731 | 0.001 / 0.001 / 0.001 |
| |U - b_U| at end | 1.744e-06 | 0.001 | 0.00174 | 0.001 / 0.001 / 0.001 |
| |S - b_S| at end | 4.531e-17 | 0.001 | 4.53e-14 | 0.001 / 0.001 / 0.001 |

- Boundary margin per post-pulse state: alpha_max = 2.53, 2.53, 2.52, 2.52, 2.52; alpha* = no flip, no flip, no flip, no flip, no flip -> margin >= 2.52 (lower bound).

### Experiment A-secondary: n=4, A=2, T_int=24 h, tau_p=0.25 h, T_rec=336 h

- **End class:** recovered; overall recovery: **uncensored**, 217.7 h, limiting variable W1; censoring limit T_rec - T_conf = 312 h.

| variable | recovery time (h) | s_x | tolerance | status |
|---|---|---|---|---|
| G | 103.8 | 2.06 | 0.103 |  |
| S | 33.7 | 0.1077 | 0.005384 |  |
| U | 162.3 | 0.2248 | 0.01124 |  |
| W1 | 217.7 | 0.03985 | 0.001992 |  |
| W2 | 62.9 | 0.00349 | 0.001 |  |
| Mr | 78.5 | 0.1526 | 0.007631 |  |
| Cy | 80.9 | 0.3009 | 0.01504 |  |

| outcome | Reference value | floor | value / floor | smallest altered |Delta| outside neutral band (1% / 5% / 10%) |
|---|---|---|---|---|
| peak N1 (max over pulses) | 0.7993 | 0.001 | 799 | 0.00799 / 0.04 / 0.0799 |
| peak N2 | 0.4486 | 0.001 | 449 | 0.00449 / 0.0224 / 0.0449 |
| G_peak | 2.06 | 0.001 | 2.06e+03 | 0.0206 / 0.103 / 0.206 |
| S_peak | 0.1077 | 0.001 | 108 | 0.00108 / 0.00538 / 0.0108 |
| S_AUC | 2.64 | 0.01 | 264 | 0.0264 / 0.132 / 0.264 |
| W1 D_max | 0.03985 | 0.001 | 39.8 | 0.001 / 0.00199 / 0.00398 |
| W2 D_max | 0.00349 | 0.001 | 3.49 | 0.001 / 0.001 / 0.001 |
| |U - b_U| at end | 9.027e-05 | 0.001 | 0.0903 | 0.001 / 0.001 / 0.001 |
| |S - b_S| at end | 6.793e-16 | 0.001 | 6.79e-13 | 0.001 / 0.001 / 0.001 |

- Boundary margin per post-pulse state: alpha_max = 1.68, 1.65, 1.60, 1.57; alpha* = no flip, no flip, no flip, no flip -> margin >= 1.57 (lower bound).

### Experiment B: n=5, A=2, T_int=24 h, tau_p=0.5 h, T_rec=168 h

- **End class:** persistent (S = 38.47); overall recovery: **censored**; censoring limit T_rec - T_conf = 144 h.

| variable | recovery time (h) | s_x | tolerance | status |
|---|---|---|---|---|
| G | censored | 3.426 | 0.1713 |  |
| S | censored | 36.76 | 1.838 |  |
| U | censored | 0.473 | 0.02365 |  |
| W1 | censored | 0.1239 | 0.006194 |  |
| W2 | censored | 0.02262 | 0.001131 |  |
| Mr | censored | 0.7525 | 0.03762 |  |
| Cy | censored | 1.505 | 0.07525 |  |

| outcome | Reference value | floor | value / floor | smallest altered |Delta| outside neutral band (1% / 5% / 10%) |
|---|---|---|---|---|
| peak N1 (max over pulses) | 0.7999 | 0.001 | 800 | 0.008 / 0.04 / 0.08 |
| peak N2 | 0.6324 | 0.001 | 632 | 0.00632 / 0.0316 / 0.0632 |
| G_peak | 3.426 | 0.001 | 3.43e+03 | 0.0343 / 0.171 / 0.343 |
| S_peak | 36.76 | 0.001 | 3.68e+04 | 0.368 / 1.84 / 3.68 |
| S_AUC | 5138 | 0.01 | 5.14e+05 | 51.4 / 257 / 514 |
| W1 D_max | 0.1239 | 0.001 | 124 | 0.00124 / 0.00619 / 0.0124 |
| W2 D_max | 0.02262 | 0.001 | 22.6 | 0.001 / 0.00113 / 0.00226 |
| |U - b_U| at end | 0.473 | 0.001 | 473 | 0.00473 / 0.0236 / 0.0473 |
| |S - b_S| at end | 36.76 | 0.001 | 3.68e+04 | 0.368 / 1.84 / 3.68 |

- Boundary margin per post-pulse state: alpha_max = 1.59, 1.52, 1.46, 1.41, 1.04; alpha* = no flip, 1.276, 0.717, 0.082, 0.024 (alpha* < 1 = beyond the boundary).

- Experiment B output hash (solver rtol 1e-8, atol 1e-10) is checked below.

## Solver rtol 1e-08 (atol 1e-10)

### Experiment A: n=5, A=2, T_int=24 h, tau_p=0.1 h, T_rec=336 h

- **End class:** recovered; overall recovery: **uncensored**, 129.6 h, limiting variable W1; censoring limit T_rec - T_conf = 312 h.

| variable | recovery time (h) | s_x | tolerance | status |
|---|---|---|---|---|
| G | 0.2 | 1.165 | 0.05825 |  |
| S | 8.5 | 0.002313 | 0.001 |  |
| U | 107.3 | 0.007493 | 0.001 |  |
| W1 | 129.6 | 0.01894 | 0.001 |  |
| W2 | 0.0 | 0.0007313 | 0.001 | unperturbed |
| Mr | 76.9 | 0.004822 | 0.0002411 |  |
| Cy | 79.3 | 0.009522 | 0.0004761 |  |

### Experiment A-secondary: n=4, A=2, T_int=24 h, tau_p=0.25 h, T_rec=336 h

- **End class:** recovered; overall recovery: **uncensored**, 217.7 h, limiting variable W1; censoring limit T_rec - T_conf = 312 h.

| variable | recovery time (h) | s_x | tolerance | status |
|---|---|---|---|---|
| G | 103.8 | 2.06 | 0.103 |  |
| S | 33.7 | 0.1077 | 0.005384 |  |
| U | 162.3 | 0.2248 | 0.01124 |  |
| W1 | 217.7 | 0.03985 | 0.001992 |  |
| W2 | 62.9 | 0.00349 | 0.001 |  |
| Mr | 78.5 | 0.1526 | 0.007631 |  |
| Cy | 80.9 | 0.3009 | 0.01504 |  |

### Experiment B: n=5, A=2, T_int=24 h, tau_p=0.5 h, T_rec=168 h

- **End class:** persistent (S = 38.47); overall recovery: **censored**; censoring limit T_rec - T_conf = 144 h.

| variable | recovery time (h) | s_x | tolerance | status |
|---|---|---|---|---|
| G | censored | 3.426 | 0.1713 |  |
| S | censored | 36.76 | 1.838 |  |
| U | censored | 0.473 | 0.02365 |  |
| W1 | censored | 0.1239 | 0.006194 |  |
| W2 | censored | 0.02262 | 0.001131 |  |
| Mr | censored | 0.7525 | 0.03762 |  |
| Cy | censored | 1.505 | 0.07525 |  |

## Preserved Experiment B record

Recomputed exact hash `d6c80b17e58d9d08...`, rounded `b22df7c663b49ddc`; record: `d6c80b17e58d9d08...`, `b22df7c663b49ddc`. **Unchanged: True.**

## FLAG: Experiment A's Reference peak stress response is small

- Experiment A: S_peak = 0.002313 (2.3x the 0.001 floor); S_AUC = 0.09774 (9.8x its floor). Neutral band at 5% is the floor itself (0.05 x 0.002313 = 0.00012 < 0.001), so **any altered S_peak difference smaller than 0.001 is called neutral**; stress contrasts will often lie inside the floor.
- Experiment A-secondary: S_peak = 0.1077 (108x floor); Experiment B: S_peak = 36.76 (36758x floor, persistent state).
- Interpretation: Experiment A discriminates glutamate, firing, and synaptic outcomes better than stress outcomes; use A-secondary for stress-related contrasts. This is reported, not corrected; A is not changed.

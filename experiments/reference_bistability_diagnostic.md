# Diagnostic: second stable no-input equilibrium at the primary Reference defaults

EXPLORATORY and NOT a validation claim. Read-only: no equation or default was changed.
Reproduce with `python scripts/diagnose_reference_bistability.py`.

## 1. Number of pulses (A=2, tau_p=0.5 h, T_int=24 h, recovery 1000 h)

| n | S at end | Mr | U | G | R | max distance to baseline | recovered? |
|---|---|---|---|---|---|---|---|
| 1 | 9.992e-32 | 4.115e-05 | 1 | 1 | 1 | 2.5e-10 | yes |
| 2 | -3.697e-31 | 4.115e-05 | 1 | 1 | 1 | 6.15e-10 | yes |
| 3 | 38.47 | 0.7527 | 0.527 | 2.324 | 0.1703 | 38.5 | **NO** |
| 4 | 38.47 | 0.7527 | 0.527 | 2.324 | 0.1703 | 38.5 | **NO** |
| 5 | 38.47 | 0.7527 | 0.527 | 2.324 | 0.1703 | 38.5 | **NO** |
| 8 | 38.47 | 0.7527 | 0.527 | 2.324 | 0.1703 | 38.5 | **NO** |
| 14 | 38.47 | 0.7527 | 0.527 | 2.324 | 0.1703 | 38.5 | **NO** |

## 2. The persistent state is a second stable no-input equilibrium

- Root of the no-input RHS found from the n=5 end state: max |f| = 3.55e-15.
- State: D=1, G=2.3243, Ca=0.28396, Nu=1.4374, Ad=1.2002, Mr=0.75273, Cy=1.5055, U=0.52698, W1=0.87559, W2=1, S=38.475, R=0.17026
- Jacobian max Re(eigenvalue) = -0.01646; stable = True.
- No-input run for 3000 h from that state ends at S = 38.475 (distance from the stressed equilibrium 7.11e-15): it does not return to baseline.
- Baseline (reference) equilibrium is also stable (max Re = -0.02). Two stable equilibria coexist.

## 3. Couplings required to sustain it (one removed at a time, defaults otherwise)

| Removed | S at end | distance to baseline | persistent? |
|---|---|---|---|
| none (defaults) | 38.47 | 38.5 | yes |
| k_UC = 0 (cytokine lowers uptake) | -5.952e-29 | 6.44e-10 | no |
| k_MS = 0 (stress drives reactivity) | -5.557e-29 | 6.27e-10 | no |
| sigma_G = 0 (glutamate-driven stress) | -1.237e-29 | 1.02e-10 | no |
| k_Ru = 0 (reserve use) | 6.303 | 6.3 | yes |
| k_UD = 0 | 38.47 | 38.5 | yes |
| a_S = 0 (stress nucleotide efflux) | 39.71 | 39.7 | yes |
| sigma_N = 0 | 38.47 | 38.5 | yes |

Loop identified: cytokine -> lower uptake U -> higher ambient G (above threshold G_S) -> stress S -> reactivity Mr -> cytokine, with reserve R depleted by S slowing repair. Note this is the positive-feedback loop through several variables that the specification said could be multistable (Mr-Cy alone and S-R alone are provably monostable).

## 4. How close to the boundary are the defaults? (one parameter at a time, n=5, 600 h recovery)

`ok` = returns to baseline (distance < 1e-3); `PERSIST` = ends in the stressed state. Scaled Reference parameters are re-anchored by calibration.

| Parameter (default) | x0.5 | x0.7 | x1.4 | x2 |
|---|---|---|---|---|
| V_G (60) | ok | PERSIST | PERSIST | PERSIST |
| K_G (0.5) | PERSIST | PERSIST | PERSIST | ok |
| k_G (10) | PERSIST | PERSIST | PERSIST | ok |
| eps_pre (0.3) | PERSIST | PERSIST | PERSIST | PERSIST |
| k_UC (0.05) | PERSIST | PERSIST | PERSIST | PERSIST |
| k_UD (0.01) | PERSIST | PERSIST | PERSIST | PERSIST |
| tau_U (36) | PERSIST | PERSIST | PERSIST | PERSIST |
| G_S (2) | PERSIST | PERSIST | ok | ok |
| sigma_G (0.5) | PERSIST | PERSIST | PERSIST | PERSIST |
| sigma_N (0.3) | PERSIST | PERSIST | PERSIST | PERSIST |
| sigma_C (0.5) | PERSIST | PERSIST | PERSIST | PERSIST |
| k_MS (0.3) | ok | PERSIST | PERSIST | PERSIST |
| k_off (0.1) | PERSIST | PERSIST | PERSIST | ok |
| k_Cy (0.02) | PERSIST | PERSIST | PERSIST | PERSIST |
| kappa0 (0.1) | PERSIST | PERSIST | PERSIST | PERSIST |
| k_Rg (0.02) | PERSIST | PERSIST | PERSIST | PERSIST |
| k_Ru (0.1) | PERSIST | PERSIST | PERSIST | PERSIST |
| c_cue (0.5) | ok | ok | PERSIST | PERSIST |
| K_c (1) | PERSIST | PERSIST | PERSIST | PERSIST |
| q_M (1) | ok | PERSIST | PERSIST | PERSIST |
| k_C (0.5) | PERSIST | PERSIST | PERSIST | ok |

Protocol variants at default parameters:

| Variant | Result |
|---|---|
| A=1 | PERSIST |
| A=1.5 | PERSIST |
| A=3 | PERSIST |
| tau_p=0.25 | ok |
| tau_p=1 | PERSIST |
| T_int=12 | PERSIST |
| T_int=48 | PERSIST |
| T_int=72 | ok |

## What this means (facts only; the decision is the user's)

- At the primary exploratory defaults the Reference (typical) condition itself does not recover after n >= 3 identical pulses. The altered-vs-reference comparison would therefore mostly compare two systems that both cross into the stressed state, or the timing of crossing, and recovery-time outcomes would be right-censored for both.
- The default sits near the boundary of the recoverable region along many parameter axes, and the outcome is threshold-like (n = 2 recovers, n = 3 does not).
- This follows from the specified equations and defaults. No implementation error was found: the RHS-vs-terms, residual, Jacobian, and solver-consistency tests all pass.

# Multiple-equilibrium and stability analysis (frozen Reference defaults)

EXPLORATORY and NOT validated. The behaviour below is an emergent result of exploratory model parameters; it is **not** evidence that typical human neural systems undergo the same transition. No parameter was changed. The frozen configuration is the reproducibility reference.

- Config `configs/reference.yaml`, hash `57c5fec3b47f18f3bc6e0df3dd7b0d261dfa1d9d6d1c0390f0b1c6c65e5cdaf6`
- No-input vector field: eps = 0; plasticity eligibility reference N_base = (0.200000, 0.200000) (the Reference baseline firing rates).
- Solver for trajectories: Radau, rtol 1e-08, atol 1e-10 (production; convergence is studied separately). Fate integrations use terminal events at scaled distance 1e-3 from an attractor, Radau rtol 1e-8, atol 1e-10, horizon 3000 h.
- Root solvers: scipy `hybr` and `lm`, tol 1e-13, then a `hybr` polish at tol 1e-15. Acceptance: Newton state error <= 1e-9 and max|f| <= 1e-8 and inside the feasible (invariant) region.

## 1. Independent multi-start equilibrium searches

Latin-hypercube starts in the sampling box (G in [0.2,6], Nu/Ad in [0.2,6], S in [0,80], Mr in [0,1], ... ), 2000 starts per seed, three independent seeds, each also seeded with the baseline.

Each search is additionally seeded with the baseline and 120 states along the post-pulse recovery paths (n = 2, 3, 4), because saddles are rarely hit by random starts.

| Seed | starts | converged | stable low | saddles | stable high | other |
|---|---|---|---|---|---|---|
| 0 | 2121 | 2120 | 1 | 1 | 1 | 0 |
| 1 | 2121 | 2120 | 1 | 1 | 1 | 0 |
| 2 | 2121 | 2120 | 1 | 1 | 1 | 0 |

Same set of equilibria in all three seeds: **True**.

### Equilibria (seed 0)

| Label | Class | hits | S | G | Mr | U | W1 | R | Newton state err | max abs residual | term-scaled residual | max Re(eig) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| low-stress (Reference baseline) | stable node | 107 | 0 | 1 | 4.115e-05 | 1 | 1 | 1 | 3.4e-12 | 7.1e-15 | 1.0e+00 | -0.02 |
| separating saddle | saddle (index 1) | 22 | 0.10444 | 1.9873 | 0.2605 | 0.6254 | 0.9032 | 0.679 | 1.8e-16 | 3.6e-15 | 1.4e-15 | 0.2376 |
| high-stress (persistent state) | stable focus | 1991 | 38.475 | 2.3243 | 0.7527 | 0.527 | 0.8756 | 0.1703 | 2.4e-16 | 3.6e-15 | 1.2e-16 | -0.01646 |

### All Jacobian eigenvalues (real part; complex pairs marked)

- **low-stress (Reference baseline)** (stable node): -23.828, -20, -18.466, -12.72, -10, -0.54494, -0.1, -0.055063, -0.027778, -0.02, -0.02, -0.02
- **separating saddle** (saddle (index 1)): -20, -19.241, -12.366-2.26i, -12.366+2.26i, -10, -0.47018-0.325i, -0.47018+0.325i, -0.044414, -0.032029, -0.029771, -0.02, 0.23756
- **high-stress (persistent state)** (stable focus): -20, -17.862, -11.81-2.09i, -11.81+2.09i, -10, -0.50721, -0.39733, -0.11788, -0.092243, -0.033097, -0.02, -0.016463

The term-scaled residual divides the residual by the sum of the absolute values of each equation's terms; it is reported as a diagnostic only. It reads ~1 when every term of an equation is ~1e-26 (root-solver noise at the lower bound S = 0, Ca = 0) and is NOT used for acceptance; the Newton state error and the absolute residual are. Values below 1e-9 in magnitude at a lower bound (e.g. S = -9.5e-26) are solver noise and are shown as 0 in tables.

### Full state at each equilibrium

| State | low-stress (Reference baseline) | separating saddle | high-stress (persistent state) |
|---|---|---|---|
| D | 1 | 1 | 1 |
| G | 1 | 1.9873 | 2.32429 |
| Ca | 0 | 0.247142 | 0.283958 |
| Nu | 1 | 1.09156 | 1.4374 |
| Ad | 1 | 1.03552 | 1.20017 |
| Mr | 4.1147e-05 | 0.260476 | 0.752734 |
| Cy | 8.2294e-05 | 0.520951 | 1.50547 |
| U | 1 | 0.625433 | 0.526983 |
| W1 | 1 | 0.903151 | 0.875586 |
| W2 | 1 | 1 | 1 |
| S | 0 | 0.104439 | 38.4748 |
| R | 1 | 0.678973 | 0.170261 |

## 2. The separating saddle (index and manifold tests)

- Saddle: S = 0.10444, G = 1.9873, Mr = 0.2605, U = 0.6254; saddle (index 1); unstable eigenvalue = 0.23756 (real).
- Perturbed by +/- 1e-5 along the unstable eigenvector the two sides end in: + -> **high**, - -> **low** (connects two attractors: **True**).
- Edge tracking on the straight line baseline -> high-stress state: fate flips at alpha = 0.0080203 (bisection width 1.7e-18); the edge trajectory passes within scaled distance 0.0288 of the saddle(s).

## 3. Basins of attraction

**Box sampling** (300 Latin-hypercube states over the whole feasible box; NOT a physical prior): high: 300 (100.0%). 95% CI high: [98.7%, 100.0%].

The baseline basin is small relative to the whole feasible box, so box fractions alone say little about the neighbourhood of the baseline. Two baseline-centred descriptions follow.

**Random perturbations of the baseline** (random directions on all states except D, magnitude in units of documented state scales, clipped to the feasible region):

| radius | n | recovered to baseline | fraction |
|---|---|---|---|
| 0.02 | 40 | 40 | 1.000 |
| 0.05 | 40 | 40 | 1.000 |
| 0.1 | 40 | 40 | 1.000 |
| 0.2 | 40 | 40 | 1.000 |
| 0.4 | 40 | 39 | 0.975 |
| 0.8 | 40 | 30 | 0.750 |

**Single-state displacement thresholds** (smallest displacement of ONE state from baseline whose fate is the high-stress state; other states at baseline; fast states relax before they can matter, so most axes show no flip):

| State | direction | threshold displacement | note |
|---|---|---|---|
| G | + | 11.06 |  |
| G | - | - | no flip up to the feasible limit |
| Ca | + | - | no flip up to the feasible limit |
| Ca | - | - | no room at the bound |
| Nu | + | - | no flip up to the feasible limit |
| Nu | - | - | no flip up to the feasible limit |
| Ad | + | - | no flip up to the feasible limit |
| Ad | - | - | no flip up to the feasible limit |
| Mr | + | 0.4132 |  |
| Mr | - | - | no flip up to the feasible limit |
| Cy | + | 1.242 |  |
| Cy | - | - | no flip up to the feasible limit |
| U | + | - | no flip up to the feasible limit |
| U | - | 0.4459 |  |
| W1 | + | - | no flip up to the feasible limit |
| W1 | - | - | no flip up to the feasible limit |
| W2 | + | - | no flip up to the feasible limit |
| W2 | - | - | no flip up to the feasible limit |
| S | + | 0.3123 |  |
| S | - | - | no room at the bound |
| R | + | - | no room at the bound |
| R | - | - | no flip up to the feasible limit |

## 4. Is the transition after three pulses a basin transition or a numerical artifact?

State at the end of each pulse and just before the next pulse (A=2, tau_p=0.5 h, T_int=24 h), the fate of that state when the input stops, and its distance to the basin boundary along the baseline-to-state ray (alpha* > 1: inside the baseline basin, deviation could be scaled up by alpha* before the boundary; alpha* < 1: already inside the high-stress basin).

| pulse k | state | fate | alpha* | S | G | U | Mr |
|---|---|---|---|---|---|---|---|
| 1 | end of pulse | low | none within feasible ray | 0.08476 | 2.477 | 0.9976 | 0.0045 |
| 1 | before next pulse | low | 3.524 | 0.009203 | 1.202 | 0.8957 | 0.0789 |
| 2 | end of pulse | low | 1.276 | 0.1812 | 2.883 | 0.8929 | 0.08584 |
| 2 | before next pulse | low | 1.637 | 0.02462 | 1.539 | 0.7628 | 0.1597 |
| 3 | end of pulse | high | 0.7166 | 0.326 | 3.443 | 0.7622 | 0.1695 |
| 3 | before next pulse | high | 0.09689 | 2.844 | 1.981 | 0.6178 | 0.6697 |
| 4 | end of pulse | high | 0.08182 | 3.435 | 4.074 | 0.6185 | 0.6751 |
| 4 | before next pulse | high | 0.02563 | 11.74 | 2.27 | 0.5407 | 0.741 |
| 5 | end of pulse | high | 0.02428 | 12.41 | 4.426 | 0.5452 | 0.7414 |

**Numerical-artifact checks** on the n = 3 protocol (long recovery). The same persistent end state must be reached under every solver, tolerance and step control:

| Method | rtol | atol | extra | end S | end U | max abs diff vs Radau 1e-12 | fate of end state |
|---|---|---|---|---|---|---|---|
| Radau | 0.0001 | 1e-06 |  | 38.4746 | 0.526983 | 6.06e-05 | high |
| Radau | 1e-06 | 1e-08 |  | 38.4747 | 0.526983 | 3.50e-07 | high |
| Radau | 1e-08 | 1e-10 | production | 38.4747 | 0.526983 | 4.81e-09 | high |
| Radau | 1e-10 | 1e-12 |  | 38.4747 | 0.526983 | 2.44e-11 | high |
| Radau | 1e-12 | 1e-14 | reference | 38.4747 | 0.526983 | 0.00e+00 | high |
| LSODA | 1e-08 | 1e-10 |  | 38.4747 | 0.526983 | 2.79e-07 | high |
| LSODA | 1e-10 | 1e-12 |  | 38.4747 | 0.526983 | 5.47e-09 | high |
| BDF | 1e-09 | 1e-11 |  | 38.4747 | 0.526983 | 5.07e-08 | high |
| DOP853 | 1e-09 | 1e-11 | explicit | 38.4747 | 0.526983 | 4.66e-10 | high |
| Radau (extra breakpoints, 27 segments) | 1e-10 | 1e-12 | split segments | 38.4747 | 0.526983 | 2.72e-11 | high |

All methods/tolerances give the same fate (**high-stress**): the transition after three pulses is **a genuine basin transition, not a numerical integration artifact** (post-pulse-3 state lies at alpha* < 1 along its ray, i.e. beyond the boundary; n = 1 and 2 post-pulse states lie inside the baseline basin).

## 5. Is the persistent state stable when initialised directly (no prior stimulation)?

- Started exactly at the high-stress equilibrium with NO input for 5000 h: maximum scaled drift = 1.91e-16 (it stays).
- 30 random +/-5% perturbations of that state: 30/30 return to the high-stress equilibrium.
- Resetting only S to 0 and R to 1 (other states left at the high-stress values): fate = **high**.
- Resetting only Mr and Cy to baseline: fate = **high**.
- Resetting only U to 1: fate = **high**.

## 6. Which couplings sustain it? Structural variants (named; frozen defaults untouched)

Each variant sets the listed parameters to 0 on top of the frozen Reference, recalibrates the derived constants (identical to the frozen ones when the variant does not touch the calibration), and repeats the multi-start search and the pulse-count test. `low` means the end state returns to the lowest-stress stable equilibrium; `sK` labels the K-th stable equilibrium by increasing S.

| Variant | recalibration identical | stable eq. | saddles | stable S values | bistable (>=2 stable) | pulse-count outcome |
|---|---|---|---|---|---|---|
| S0 frozen Reference | True | 2 | 1 | [0.0, 38.47] | True | n=1:low n=2:low n=3:s1 n=4:s1 n=5:s1 n=8:s1 n=14:s1 |
| k_UC = 0 | True | 2 | 1 | [0.0, 28.95] | True | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| k_MS = 0 | True | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| sigma_G = 0 | True | 2 | 1 | [0.0, 28.95] | True | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| k_UC = 0, k_MS = 0 | True | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| k_UC = 0, sigma_G = 0 | True | 2 | 1 | [0.0, 28.95] | True | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| k_MS = 0, sigma_G = 0 | True | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| k_UC = k_MS = sigma_G = 0 | True | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| L1 k_Cy = 0 (cytokine->reactivity off) | False | 2 | 1 | [0.0, 37.93] | True | n=1:low n=2:low n=3:s1 n=4:s1 n=5:s1 n=8:s1 n=14:s1 |
| L2 k_Cy = 0, k_MS = 0 | False | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| L3 k_Cy = k_MS = a_S = 0 | False | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |
| L4 k_Ru = 0 (reserve not used) | True | 2 | 1 | [0.0, 6.303] | True | n=1:low n=2:low n=3:s1 n=4:s1 n=5:s1 n=8:s1 n=14:s1 |
| L5 nu = 0 (sensing independent of reactivity) | False | 2 | 1 | [0.0, 38.17] | True | n=1:low n=2:low n=3:s1 n=4:s1 n=5:s1 n=8:s1 n=14:s1 |
| L6 k_Cy = k_MS = a_S = k_Ru = nu = 0 | False | 1 | 0 | [0.0] | False | n=1:low n=2:low n=3:low n=4:low n=5:low n=8:low n=14:low |

Whether the cytokine-feedback loop alone matters: compare the rows `L1` (k_Cy = 0) with the frozen Reference. (The Mr-Cy subsystem alone is provably monostable for any constant external drive, and the S-R subsystem alone is monostable for a fixed input; any multistability arises from loops through other variables.)

## 7. Existence of the two branches along the tonic-drive parameter M_bias and the uptake parameter V_G

Natural-parameter continuation of each branch with the Reference calibration held fixed (derived constants unchanged). The low branch is solved as a condition baseline (own eligibility reference); the high branch is followed with the eligibility reference of the nearest valid low branch. Fold = where a branch ceases to exist (bracketed by bisection). A parameter interval where both branches exist is the **bistable (hysteresis) interval**.

- **M_bias** in [-1, 1]: low-stress branch exists for M in [-1, 0.963] (fold at upper end) (no lower fold down to -1); high-stress branch exists over the scanned M in [-1, 1] (whole interval).

**V_G (uptake maximum), at several tonic drives M_bias** (V_G hard range 20-100):

| M_bias | low branch exists for V_G in | fold (low branch lost) | high branch exists for V_G in |
|---|---|---|---|
| -1.0 | [20, 100] | none down to 20 | [20, 100] |
| -0.5 | [30, 100] | V_G ~ 28.040 | [20, 100] |
| +0.0 | [40, 100] | V_G ~ 37.324 | [20, 100] |
| +0.5 | [50, 100] | V_G ~ 46.584 | [20, 100] |
| +1.0 | [65, 100] | V_G ~ 61.322 | [20, 100] |

## 8. What the evidence supports

- **Bistability of the frozen Reference no-input system is supported**: the three independent searches found the same 3 equilibria (2 stable, 1 saddle(s)); the saddle's unstable manifold leads to each stable state; all residuals are at floating-point level. Completeness of the search is supported by the multi-start counts but is not a proof that no further equilibria exist.
- Numerical-artifact check: all solvers/tolerances agree = **True**.
- Statements about basin SIZE depend on the sampling distribution; baseline-centred descriptions are given instead of a single global fraction.
- Variant results (section 6) separate the **existence** of a second equilibrium from whether the stated pulse protocol **reaches** its basin; do not read the pulse-count column as an existence test.
- Everything above is an emergent property of exploratory parameters.

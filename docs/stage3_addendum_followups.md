# Stage 3 addendum: follow-up analyses (Decisions 1-5)

Scope: Stage 1-3 only. Equations, calibration and defaults are frozen (`docs/frozen_source_hashes.txt`; config hash
`57c5fec3b47f18f3...`). Every result below is a property of an exploratory mathematical model. The Reference is a
mathematical reference condition, not a biologically established typical neural system. All 27 evidence entries remain
`recalled_unverified`.

## Task 1. Experiment A, provisionally accepted (Decision 1)

Script `scripts/report_protocol_floors.py` -> `experiments/protocol_floor_report.md/.csv`.

| protocol | Reference end class | recovery (h) | limiting variable | S_peak (floor 1e-3) | S_AUC (floor 0.01) |
|---|---|---|---|---|---|
| A (n5, A2, T_int 24, tau_p 0.1, T_rec 336) | recovered | 129.6 | W1 | 0.002313 (2.3x) | 0.09774 (9.8x) |
| A-secondary (n4, tau_p 0.25, T_rec 336) | recovered | 217.7 | - | 0.1077 (108x) | - |
| B (n5, tau_p 0.5, T_rec 168) | persistent | censored | - | 36.76 | - |

- Confirmation interval T_conf = 24 h, so a recovery is censored after T_rec - T_conf (312 h for A and A-secondary, 144 h for B).
- Outcome floors: an outcome below its floor (S_peak 1e-3, S_AUC 0.01) is treated as zero when differences are labelled.
- **Flag:** Experiment A's peak stress response in the Reference is small, only 2.3 times the S_peak floor. Relative differences in
  S_peak/S_AUC under A are therefore sensitive to the floor. A-secondary has a larger peak stress response (108 times the floor).
- Feasible-ray margins are alpha_max >= 2.52 for A and >= 1.57 for A-secondary, with no class flip. Both protocols are unchanged, and
  the hashes of Experiment B and of `Reference_five_pulse_persistent_state.json` are unchanged.

## Task 2. Dopamine and cue mechanistic audit (Decision 2)

Module `audit.py`, script `scripts/run_dopamine_audit.py` -> `experiments/dopamine_audit.md` plus 4 CSVs. Ablations use parameter
copies; the calibration is shown to be invariant.

- In Experiment B, the excess D1 drive splits into about 48% dopamine gain, 32% ambient glutamate (itself cue-driven) and 20% direct cue.
- Only `c_cue = 0` changes B to recovered. `A = 0` (no dopamine) leaves B persistent and raises S_peak/G_peak under A and A-secondary.
  Under A-secondary, `A = 0` lowers the critical n from 8 to 6. `w_D = 0` is identical to the Reference because the Ca state is a dead
  end at `rho_A = 0` (solver-level difference 1.4e-9).
- Dose-response: larger dopamine amplitude only lowers G_peak/S_peak, and the effect saturates near A = 3. Cue gain dominates, and
  cue x tau_p is not a sufficient summary variable.
- **Corrected mechanism.** My first hypothesis (dopamine -> firing -> adenosine -> A1 -> lower release) was checked numerically and
  rejected. The verified route runs through the D2 divisor: lower mean N-bar, a smaller activity stress term (about x0.12), slower U
  loss, and lower later G peaks. In the frozen Reference, dopamine is therefore net protective. This is a model property, not a
  biological claim.
- Adequacy: dopamine does not enter glutamate release or clearance, or stress, directly. Ca is a dead end at rho_A = 0, and D1 firing
  is near saturation. Possible revisions are listed in `dopamine_audit.md` section 7; none is implemented, and changing the equations
  needs separate approval.

## Task 3. M_bias magnitude sensitivity (Decision 3)

Module `mbias.py`, script `scripts/run_mbias_magnitude.py` -> `experiments/mbias_magnitude_report.md`, `_baseline.csv`,
`_outcomes.csv`, `_full.json`. M is in {-0.5, -0.25, -0.1, 0, +0.1, +0.25, +0.5}. These magnitudes are **hypothetical
mathematical perturbations**. They are not empirical or clinically calibrated, and they are not patients or a validated BD phenotype.

- Baseline: all c10 baselines are quiescent with 2 stable equilibria and 1 saddle. Baseline N1 ranges from 0.100 (M = -0.5) to 0.379
  (M = +0.5); the Reference value is 0.200. The tonic drive u0 ranges from 0.85 to 1.15, and the cue-pulse drive from 1.17 to 1.87.
- Cue response (Experiment A, c10): mean D1/D2 firing during pulses rises with M, from 0.644/0.119 at M = -0.5 to 0.903/0.347 at
  M = 0. Peak N1 is non-monotone: it is 0.776 at M = -0.5, reaches its maximum of 0.822 at M = -0.25, and falls to 0.621 at M = +0.5,
  because D1 is near saturation and adapting.
- End class of c10 (Reference glia) under the repeated protocol, located by bisection on [-1, 1]:
  - Experiment A changes from recovered to persistent at **M\* = +0.391**.
  - A-secondary changes at **M\* = +0.109**.
  - B changes at **M\* = -0.141**, consistent with the Reference itself being persistent under B.
  - Above M = +0.963, no low-stress baseline exists under any protocol.
- c11 (glial presets in their default directions): G1 (reduce) is the only preset that changes classes at small |M|. Under A it is
  persistent at M = -0.1 and at M = 0, and at M = +0.5 it has no stable low baseline (as in the earlier report). G2-G4 stay close to c10.
- The existing +/-0.5 results are unchanged. The re-run matches them exactly (80 rows compared, relative tolerance 1e-9).
  *Tooling correction:* the first version of this check reported False because it expected 3 rows, but the earlier CSV repeats each
  c10 row once per preset/direction. The values themselves were identical. The check now compares all rows for both signs.

## Task 4. Sobol in the transformed admissible space (Decision 4, conditional)

Module `sobol.py`, script `scripts/run_sobol.py` -> `experiments/sobol_report.md`, `sobol_feasibility.json`, `sobol_mc_draws.csv`.

- Transformation: `f_conv = 0.2 + u_f (f_max - 0.2)` with `f_max = min(0.9, k_E(1+eps_M Mp0)/k_Ad)`, and
  `C_S = C_lo + u_C (2 - C_lo)` with `C_lo = max(0.1, Cy0)`. Over the valid draws, xi <= 1 and C_S >= Cy0 hold (max xi = 0.99997).
- 10,000 plain MC draws (seed 20261224, D = 71): valid_quiescent 29.8%, valid_non_quiescent 39.2%, rejected_empty_interval_C_S 27.1%
  (Cy0 > 2, median Cy0 4.2), rejected_empty_interval_f 4.0%. There were no other rejections. **Invalid: 31.0%.** An earlier exploratory
  check with a different seed gave 29.7%.
- The C_S rejections are driven mainly by k_C (Spearman -0.51), q_M (+0.34), k_off (-0.25) and k_Cy (+0.19). The f rejections are
  driven by k_Ad (+0.28) and k_E (-0.27).
- Marginals over valid draws are no longer uniform on the registered ranges: the median f_conv is 0.46 (uniform median 0.55) and the
  median C_S is 1.33 (uniform median 1.05).
- Induced dependence (null band |rho| < 0.024): f_conv with k_Ad -0.26, k_E +0.21, eps_M +0.07, s_M +0.07; C_S with q_M +0.15,
  k_off -0.13, k_C -0.11, K_c -0.09, k_Cy +0.08, r7 -0.06.
- Saltelli designs (mapped only, with no ODE evaluation): N = 64 has 32.7% invalid rows and 18 of 64 complete blocks; N = 32 has 34.1%
  invalid rows and 7 of 32 complete blocks.
- **Decision under the pre-specified rule: the Sobol run was NOT performed.** The invalid fraction is above 2%, so imputation is not
  permitted. No draws were dropped, re-sampled or imputed, and no indices are reported. The remaining invalidity comes from the
  calibrated baseline (Cy0 > 2), not from C_S or f_conv, so the authorized transformation cannot remove it.
- Interpretation text: any future indices from this design measure sensitivity within the transformed admissible space, not across the
  original registered ranges.
- Tests cover: constraints on 2,000 draws, empty-interval labels, counts that add up, seeded determinism, the >2% rule, and SALib
  reproducing Ishigami.

## Decisions needed (not acted on)

1. Sobol: (a) further reparameterization of the parameters that set Cy0 (k_C, q_M, k_off, k_Cy); (b) a valid-region-only analysis
   with an estimator that handles dependent inputs (Shapley effects or a given-data method); or (c) keep LHS+PRCC as the global screen.
2. Dopamine coupling: whether any revision in `dopamine_audit.md` section 7 should be specified (this would change the equations).
3. Experiment A: whether its small Reference stress response (2.3 times the floor) is acceptable as the primary protocol, or
   whether A-secondary should be the headline, decided without reference to altered-condition outcomes.

# Stage 3 review package

**EXPLORATORY and NOT validated.** Every parameter default is an exploratory placeholder. The
behaviour reported here is an emergent result of those parameters. It is **not** evidence that
typical human neural systems, or bipolar disorder, behave this way. No literature text has been
reviewed. The Streamlit app and deployment have not been started.

The frozen configuration `configs/reference.yaml` (hash
`57c5fec3b47f18f3bc6e0df3dd7b0d261dfa1d9d6d1c0390f0b1c6c65e5cdaf6`) is the reproducibility reference.

## 1. Status

| Item | Status |
|---|---|
| Engine (12 equations, algebra, calibration, solver, outcomes) | done, 148 tests pass |
| Two-equilibria characterization (saddle, basins, eigenvalues, variants, branches) | done |
| Protocol transition map and Experiment A/B definition | done |
| Experiments A and B | done |
| Solver convergence | done |
| Sensitivity | local one-at-a-time and LHS+PRCC done; **Morris and Sobol not run** (section 9) |
| Evidence registry | scaffold only; 27 rows, all `recalled_unverified` |
| Streamlit / Plotly / JS canvas, deployment | **not started** |

## 2. Project tree

```
neuroadapt/
  README.md  pyproject.toml  requirements.txt
  configs/reference.yaml
  docs/            decisions_log.md  environment.md  equations_to_code.md  parameter_registry.csv
                   protocol_selection_rule.md  stage3_review_report.md
  evidence/        README.md  schema.md  registry.csv
  experiments/     (generated; reproducible by the scripts)
  scripts/         run_reference_report  run_equilibria_analysis  run_protocol_scan  run_experiments
                   run_convergence  run_sensitivity  reproducibility_hashes  gen_equations_to_code
                   diagnose_reference_bistability
  src/neuroadapt_model/   registry params config_io state algebra equations baseline protocol simulate
                          scenarios outcomes equilibria stability experiment convergence sensitivity evidence
  tests/           10 test files, 148 tests
```
Source is about 3,300 lines. The original `Bipolar Research/`, `Consensus/` and PDFs are untouched (section 13).

## 3. Equations-to-code mapping
`docs/equations_to_code.md` (34 rows, live line numbers; regenerate with `scripts/gen_equations_to_code.py`).
Equations E1-E12 are in `src/neuroadapt_model/equations.py`; algebraic relations in `algebra.py`;
the closed-form Reference calibration in `baseline.py::calibrate_reference` and `mr_cy_equilibrium`.
`rhs_terms` exposes every term, and a test checks that the sum of terms equals `rhs`.

## 4. Parameter registry
`docs/parameter_registry.csv`: 80 parameters (6 protocol, 74 model) with unit, default, sampling and hard range,
scale, mechanism tier, value class, evidence ids. **Every value class is X (exploratory) except the derived
constants (D) and a few constrained ones (C).** 59 parameters are linked to at least one *unverified* evidence
row; 21 have none (for example `T_rec`, `k_T`, `k_E`, `q_M`, `W_max`). No value is empirically supported.

## 5. Reference equilibrium (`experiments/reference_report.md`)
- All 12 derivatives vanish at the Reference (max term-scaled residual 1.0e-16; absolute 0 to 1e-15).
- `N1_0 = N2_0 = 0.2` to 2e-16. Eigenvalues: all negative (max Re -0.02; stiffness ratio 1191).
- **Hand values:** `Mr0` and `Cy0` differ from the hand values by 7.3e-5 and 4.8e-5 relative, above the literal 1e-5 rule.
  The computed values (4.1147e-5, 8.2294e-5) round exactly to the four digits written in the hand values, so this is
  hand-value rounding. All other hand values agree within 1.5e-7. No default was changed.
- **P2X7 reach:** default `a_S`: `Nu_sup = 2.02`; `r7 = 300` gives `Xi = 0.0045`, `x7_max = 2e-5`. Surge `a_S = 100` at
  `r7 = 300`: `Xi = 0.022`, `x7_max = 5e-4` (**not** a meaningful activation). `r7 = 30` with surge: `x7_max = 0.046`.
  `r7 = 3` has a **non-quiescent Reference baseline** (`Mr0 = 0.23`, `Cy0 = 0.46`); its `Nu_sup` and `x7_max` (1.971, 0.161)
  are slightly below my hand estimates (2.02, 0.17), which assumed a quiescent baseline.
- Correction A: `Lambda < k_off + a` is described as a small-Mr low-reactivity criterion, not an existence condition.

## 6. Multiple equilibria and stability (`experiments/multiple_equilibria_report.md`)
Three independent seeds (2,121 starts each, including baseline and recovery-path seeds) found the same three
equilibria; solver `hybr`/`lm`, accept Newton state error <= 1e-9 and max |f| <= 1e-8 inside the feasible region.

| | Low-stress | Saddle | High-stress |
|---|---|---|---|
| S / G / Mr / U | 0 / 1 / 4.1e-5 / 1 | 0.104 / 1.987 / 0.26 / 0.625 | 38.47 / 2.324 / 0.753 / 0.527 |
| Class | stable node | **saddle, index 1** | stable focus |
| Eigenvalues (max Re) | -0.02 | **+0.2376** (real) | -0.0165 (complex pair -11.8 +/- 2.1i) |

- The saddle's unstable manifold, perturbed +/-1e-5, ends in **high** and **low** respectively; the separatrix edge
  trajectory on the baseline-to-high line passes within scaled distance 0.029 of the saddle.
- **The transition after three pulses is a basin transition, not an integration artifact:** same fate for Radau (rtol 1e-4 to
  1e-12), LSODA, BDF, DOP853 and split segments. Post-pulse states: n = 1 inside the baseline basin (no flip within the
  feasible ray, alpha_max 1.59), n = 2 inside with boundary ratio alpha* = 1.28, n = 3 already beyond (alpha* = 0.72).
- **Persistent state initialised directly** (no stimulation): stationary for 5000 h (drift 1.9e-16); 30/30 random +/-5%
  perturbations return to it; resetting only S and R, only Mr and Cy, or only U to baseline does **not** restore the baseline.
- **Basins:** 300/300 box samples (the whole feasible box; not a physical prior) end in the high-stress state, so the baseline
  basin is small relative to that box. Around the baseline, random perturbations recover 100% up to radius 0.2, 97.5% at 0.4,
  75% at 0.8. Single-state thresholds: S +0.31, Mr +0.41, Cy +1.24, U -0.446 (U reduced by 45%), G +11.1.
- **Which couplings matter (variants; frozen defaults untouched).** Only `k_MS = 0` (stress drives reactivity) removes the second
  stable equilibrium. `k_UC = 0` and `sigma_G = 0` **keep** a second stable state (S = 28.95) that the 3- and 5-pulse protocols no
  longer reach. `k_Cy = 0` (cytokine feedback off) keeps bistability (S = 37.9). `(k_Cy, k_MS) = 0`, `(k_UC, k_MS, sigma_G) = 0` and
  `L3`/`L6` are monostable. *This corrects my earlier statement* that removing any one of `k_UC`, `k_MS`, `sigma_G` removes the
  persistent state: that described the pulse-protocol outcome, not the equilibrium structure.
- **Branch existence (hysteresis in parameters).** The low-stress branch exists for `M_bias` in [-1, 0.963]; the high-stress branch
  exists across the whole scanned range, so the two coexist over [-1, 0.963]. Along `V_G` the low branch is lost below about 37.3
  at `M = 0` (28.0 at -0.5, 46.6 at +0.5, 61.3 at +1, none down to 20 at -1).

## 7. Protocol transition map (`experiments/protocol_transition_map.md`, `.png`, `protocol_scan.csv`)
Reference only, parameters frozen, recovery horizon 600 h. Key facts:
- **Pulse amplitude `A` barely changes the outcome**: at `tau_p = 0.5 h`, `T_int = 24 h`, every n >= 3 is persistent for every `A`
  from 0.25 to 5 (the boundary ratio at the third pulse only moves 0.62 to 0.75). The controlling axes are pulse count, duration
  and interval. This is a structural property of the model, not a bug: the cue-driven cortical drive during each pulse does the
  work, while the dopamine amplitude mainly acts on plasticity gain and astrocytic calcium.
- Duration: `tau_p >= 1 h` is persistent from pulse 2 (`tau_p >= 2 h` from pulse 1); `tau_p <= 0.1 h` recovers for all n up to 14;
  `tau_p = 0.25 h` recovers for n up to 6 and is persistent for n >= 8 (first crossing at pulse 7; n = 7 was not run).
- Interval: `T_int = 72 h` recovers n = 3 to 6 but persists from pulse 8; `T_int = 3 h` with n = 3 recovers (non-monotone).

## 8. Experiments A and B (`experiments/experiments_AB_report.md`, `experimentB_thresholds.csv`)
**Rule written before any altered cell was run** (`docs/protocol_selection_rule.md`, two amendments, both made from Reference-only results).
- **Experiment B** (unchanged five-pulse protocol): the Reference ends persistent. Preserved as
  `experiments/Reference_five_pulse_persistent_state.json` (output hash `d6c80b17e58d9d08...`, identical to my first run).
- **Experiment A** (nominated by the rule): n = 5, A = 2, T_int = 24 h, `tau_p = 0.1 h`, `T_rec = 336 h`. Reference recovers in 129.6 h;
  every post-pulse feasible ray reaches alpha >= 2.5 with no flip; no neighbouring protocol fails (up to 27 combinations of A, T_int and tau_p within +/-20-25%; combinations outside the permitted ranges were skipped). **Limitation:** the Reference stress
  response is small (`S_peak = 0.0023`, 2.3x the outcome floor).
- **Experiment A (secondary, declared before altered runs):** n = 4, `tau_p = 0.25 h` (`S_peak = 0.108`, feasible ray >= 1.57, no flip).
- `T_rec = 336 h` rather than the frozen 168 h because 168 h cannot confirm recovery even after one pulse (see decisions log).

Results over 16 preset/direction/M_alt combinations (identical for both A protocols at the level of end class):

| Cell | recovered | persistent | no stable baseline |
|---|---|---|---|
| c00 (Reference) | 16 | 0 | 0 |
| c10 (M_bias altered, +/-0.5) | 8 | **8** | 0 |
| c01 (glia altered, default and opposite directions) | 14 | **2** | 0 |
| c11 (both) | 9 | 6 | **1** |

Every single-input run recovers (except 2 in the secondary protocol). The 8 persistent c10 cells are all `M_bias = +0.5`; every
`M_bias = -0.5` cell recovers. The 2 persistent c01 cells are G1 reduced uptake. **The directions are mixed:** G1 *increase* with
`M_bias = +0.5` makes c11 recover while `M_bias = +0.5` alone does not (a non-additive interaction); G2, G3, G4 leave the end class
unchanged. Raw differences and 1/5/10% labels per outcome are in the report. Outcomes are never combined.

**Experiment B thresholds** (critical pulse count `n*`, pulse duration, interval, amplitude; every cell with a baseline has 2 stable
equilibria and 1 saddle):

| Cell | `n*` | note |
|---|---|---|
| c00 Reference | 3 | persistent at `T_int <= 48 h`, `tau_p >= 0.5 h` |
| `M_bias = +0.5` | **1** | a single pulse suffices |
| `M_bias = -0.5` | never (n <= 14) | |
| G1 reduce | **1** | |
| G1 increase | never | |
| G2, G3, G4 (either direction) | 3 | unchanged on the grid; G2 increase persists at `T_int = 72 h` too |
| G1 reduce + `M_bias = +0.5` | no stable low baseline | the low branch is lost |

Hysteresis here is state dependence: once persistent, removing the input does not restore the baseline (sections 6).

## 9. Solver convergence (`experiments/convergence_report.md`)
Six cases (Reference n = 1, 2, n = 3 short pulses, Experiment B, an M_bias condition, a G3 condition). Acceptance: every outcome error <=
1e-3 relative (10% of the smallest neutral band) and censoring status agrees. **Result:** even `rtol = 1e-4` passes in all six (max error
1.5e-4); `rtol = 1e-6` has errors <= 3.8e-6 and was used for experiments and sensitivity; `rtol = 1e-8` is the default for reports.
Radau, LSODA, BDF and DOP853 agree. Stiffness ratio 1191 (baseline) and 1215 (high-stress): mild. No universal 1e-6 threshold was used.

## 10. Sensitivity (`experiments/sensitivity_report.md`)
- **Local one-at-a-time (134 perturbations of x0.8 and x1.25, all valid):** Experiment A: no change of the Reference class.
  Experiment A2: `G_S` x0.8 and `c_cue` x1.25 make it persistent. Experiment B: `G_S` x1.25 and `c_cue` x0.8 make it recover. Largest local effects are on `S_AUC`
  (`G_S`, `c_cue`, `V_G`, `N_S`, `K_G`) and on recovery time.
- **Latin hypercube (900 draws):** 212 valid quiescent, 174 valid non-quiescent, 514 rejected (`C_S < Cy0`: 411, `xi > 1`: 191). Among the
  212: persistent under Experiment B 75%, A 67%, A2 72%. PRCC top associations with persistence: `psi2`, `kappa_N`, `eta2`, `inv_tau_W2`, `c_cue`.
  2x2 contrasts (M_bias +0.5; G1-G4 default directions) give mixed labels, e.g. for G1 reduce in Experiment B the D1 deviation is *better* in 68 and *worse* in 30 draws.
- **Structural variants:** r7 in {3, 30, 3000}, surge `a_S`, `rho_A` on, `psi2` on, loop removals and persistent plasticity are in section C.
  `k_MS = 0` and `(k_Cy, k_MS) = 0` make every cell recover. The persistent-plasticity labels read "unsettled": with `1/tau_W = 0` a displaced W
  never returns, so "recovered" cannot hold by construction.
- **Not completed:** Morris and Sobol. About 74% of draws from the registered ranges are invalid or non-quiescent, so one-at-a-time steps rarely
  have two valid endpoints and variance decomposition needs independent inputs. Sobol would require re-parameterising `C_S` and `f_conv` relative
  to their admissible maxima, which is a modelling decision for your review.

## 11. Reproducibility (`experiments/reproducibility_hashes.md`)
Config hash above. Output hashes (Radau rtol 1e-8): five-pulse `d6c80b17e58d9d08...` (rounded `b22df7c663b49ddc`), single pulse `d9dff0e6d199ad6d`,
two-pulse `7a2792336c6ee2af`, Experiment A `7048f7c5ff9d0c87`, A secondary `03e87f640e07781d`. Every run repeats bit-for-bit on the same machine;
exact hashes need the same numpy/scipy versions (2.5.5 / 1.18.1), the rounded hash is the portable check used by the tests.

## 12. Tests: 148 passed, 0 failed
| Class | Count | What |
|---|---|---|
| invariant | 89 | residuals, bounds, identity, reproducibility, calibration, outcomes logic, solver consistency, classification regressions |
| directional | 13 | local sign checks of individual couplings (fixed state / open loop) |
| emergent | 6 | records of frozen-Reference behaviour (two stable states, saddle, basin transition, five-pulse persistence) |
| unmarked | 40 | config/registry, evidence schema, sampling, convergence logic |

## 13. Failures, discrepancies and corrections (all reported, none hidden)
1. Hand `Mr0`/`Cy0` vs computed: 7.3e-5 / 4.8e-5 (hand-value rounding). No change.
2. The first acceptance rule for solved baselines divided noise by noise and rejected valid baselines (term-scaled residual 1.0 at ~1e-44). Replaced by the Newton
   state error; the Reference residual test was **not** loosened.
3. Edge-tracking "minimum |f|" converged onto the baseline's final approach; replaced by the saddle-manifold test and verification of the multi-start saddle.
4. `classify_end` mislabeled a fully recovered run "persistent" when it started inside the tolerance band. Fixed with regression tests. Earlier equilibria and protocol-scan results
   used `fate`, whose final check already handled this case, so they are unchanged.
5. A search with 60 starts missed saddles for some cells; the per-cell search is now seeded with recovery-path and separatrix-edge states and finds exactly one saddle per bistable cell.
6. My earlier statement about `k_UC`, `k_MS`, `sigma_G` is corrected in section 6.
7. A hysteresis sentence in an early draft claimed a combined reset restores the Reference; combined resets were not tested, and the text was corrected.
8. The evidence validator caught two invalid parameter symbols in my seed rows; the rows were fixed.

## 14. Unresolved mathematical and scientific limitations
- **All values are exploratory; no literature was reviewed.** Mechanism tiers and citations are from memory (`recalled_unverified`).
- **The frozen Reference sits close to a basin boundary** and ends in a persistent high-stress state after three identical pulses at `tau_p = 0.5 h`. Whether this resembles anything biological is unknown. It depends on exploratory thresholds (`G_S`, `N_S`, `C_S`), the
  stress and reserve latent indices, and the stress-to-reactivity coupling `k_MS`.
- **The dopamine amplitude `A` barely controls the transition**; the cue-driven cortical drive and the pulse duration do. If the dopamine input should be the controlling variable, the coupling needs review.
- **`M_bias = +/-0.5` is arbitrary and shifts the baseline;** it dominates many contrasts (8 of 16 c10 cells persistent). It is an abstract parameter, not a measured feature.
- **Experiment A's primary protocol has a weak stress response** (`S_peak = 0.0023`); the secondary protocol is provided for that reason.
- **P2X7 is inert in the primary regime** (`x7_max ~ 2e-5`); normalized thresholds are not concentrations; `r7 = 3` has a non-quiescent baseline.
- **Model structure:** one node; D1/D2 pools lumped; ATP and ADP pooled; astrocytic calcium to nucleotide release and D2 potentiation without dopamine are contested and OFF; complement remodelling and cell death are not modelled; rate-based eligibility replaces calcium; a single reserve and stress index.
- **Numerical modelling choices:** the smooth positive part `x^2/(x + 0.01)` blurs thresholds by up to 0.01; recovery floors, neutral bands, tolerances and `T_conf` are provisional.
- **Persistent-plasticity variant** (`1/tau_W = 0`) has a non-unique no-input equilibrium (one-sided for D1, two-sided for D2 with `psi2 = 0`); its labels are not comparable to the primary configuration.
- **Search completeness** (multi-start, 6,000+ starts) is supported but not proved; basin fractions depend on the sampling distribution; branch continuation covers only `M_bias` and `V_G`.
- **Sensitivity** is local and sampled; PRCC is descriptive and noisy; Morris and Sobol are not run.
- **Time is in model hours**, not a real exposure schedule.

## 15. Untouched research files
A snapshot of all 246 existing files outside `neuroadapt/` (path, size, modification time) taken before any work is identical to a fresh listing after all runs.
Nothing under `Bipolar Research/`, `Consensus/` or the two PDFs was opened for writing. The 51 GB H5AD was never loaded; the transcriptomic data are not imported anywhere in the code.

## 16. Decisions I need from you
1. Accept the nominated Experiment A and the declared secondary protocol, or specify another? (The rule is not relaxed after the fact.)
2. Is it acceptable that the dopamine amplitude barely controls the transition, or should the input coupling be reviewed?
3. Which `M_bias` magnitude should the 2x2 use (currently +/-0.5)?
4. May I re-parameterise `C_S` and `f_conv` relative to their admissible maxima to enable Sobol?
5. Please provide the literature as text so I can verify the evidence registry (Stage 5) before any parameter range is called literature-informed.

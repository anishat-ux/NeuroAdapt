# Threshold and identifiability analysis of the current NeuroAdapt model

Scope: research only. The engine, equations, Reference configuration, primary profiles, parameter values, slider bounds and UI were not changed. No disorder-specific value was assigned. Nothing was committed.

Tags used below:
- **[Observed]** a result read directly from model runs.
- **[Numerical]** an interpretation of those runs in terms of the mathematics or the numerics.
- **[Unsupported]** a biological reading that the analysis does not support. These are listed so that nobody reads them into the results.

Protocol: the locked primary protocol A-secondary (4 pulses, amplitude 2.0, 24 h apart, 0.25 h long; simulated to 432.25 h). All thresholds are thresholds **of the current mathematical model**, at this protocol. They are not disease thresholds.

---

## 1. Baseline (Part 1)

[Observed] Frozen Reference, A-secondary: peak stress S 0.10768; peak glutamate G 2.0598; recovery time 217.73 h; end state `recovered`; exact trajectory hash `03e87f640e07781d…`, equal to the recorded Experiment_A_secondary hash. Two identical runs give the same hash. The analysis helper (`tia_common.py`) reproduces the app's hashes in 6 conditions. Full values: `baseline.json`.

**Criteria (exact).**
- *Recovery time*: per variable, tolerance max(0.05 × peak excursion, floor), held for 24 h, over G, S, U, W1, W2, Mr, Cy. If no such window exists in the 336 h recovery window, the time is censored.
- *Fate* (`equilibria.classify_end`, fixed): continue the run to 4000 h; `recovered` if it settles within scaled distance 1e-3 of the condition's own resting baseline, `persistent` if it settles on another stable equilibrium.
- *Combined label used here*: `recovered`; `recovered (slow)` (fate recovered, recovery time censored); `persistent`; `unsettled`; `invalid` (no stable low-stress resting baseline exists, so the protocol cannot be defined).

**Numerical tolerance.** [Observed] The label is `recovered` under every solver variant (Radau 1e-6/1e-8 and 1e-10/1e-12, BDF, LSODA, DOP853) and every fate variant (band 1e-2/1e-3/1e-4, horizon 2000/8000 h, tighter or BDF integrator). Solver-only differences in outputs are at most about 6e-5 relative. The output grid matters more: S_peak changes by 3.3e-3 relative between a 0.05 h and a 0.02 h grid (W2_Dmax 1e-3, W1_Dmax 3.4e-4). Hence the 1% cut-off below sits above all numerical noise.

## 2. One-parameter sensitivity (Part 2)

Files: `one_parameter_sensitivity.csv` (385 runs, 14 invalid), `one_parameter_summary.csv`.

Design: multipliers 0.5, 0.8, 0.9, 0.95, 1.05, 1.1, 1.2, 1.5 of the Reference value (all inside the slider bounds), plus a 17-point scan across each full range (log-spaced for log-scale parameters). Outputs: peak dopamine excursion, N1/N2, W1/W2, Ca, G, Mr, Cy, S, S AUC, repair reserve R, recovery time and class. Invalid runs are kept and labelled.

**Convention (a choice, not a finding).** Effect = |change| / max(|Reference value|, output floor). Negligible < 1%; moderate 1% to < 25%; substantial ≥ 25% or any qualitative change (label change or invalid).

| Parameter | ±20% | ±50% | Class changes over the full range |
|---|---|---|---|
| V_G | substantial (label flips) | substantial | yes |
| K_G | substantial | substantial | yes |
| k_Ad | substantial | substantial | yes |
| k_off | substantial | substantial | yes |
| k_E | moderate | substantial | no |
| eta1, eta2, kappa1, lambda2 | moderate | substantial | no |
| phi_Ca | moderate | substantial | no |
| tau_Ca, a_N, s_M, k_Cy | moderate | moderate | k_Cy: yes (high values) |
| r7 | negligible | negligible | yes (low values) |
| k_X7 | negligible | negligible | no |

[Observed] Full-range class ranges:
- V_G: invalid 20–35, persistent 40–55, recovered 57–100.
- K_G: recovered 0.2–0.65, persistent 0.75–2.
- k_Ad: recovered up to 18.06, persistent from 21.39.
- r7: invalid at 3, persistent 4.6–7.1, recovered from 10.96.
- k_Cy: recovered up to 0.0375, persistent 0.05–0.1, invalid from 0.1125.
- k_off: invalid at 0.02, persistent 0.0245–0.0547, recovered from 0.0669.
- The other ten parameters stay `recovered` over their whole range.
- V_G, K_G, k_Ad and k_off have non-monotonic recovery time.

**Correction to the earlier evidence audit.** The audit called phi_Ca, tau_Ca, eta1, eta2, kappa1 and lambda2 "inert". That was true only for stress, glutamate and recovery. [Observed] They change their own outputs directly: phi_Ca and tau_Ca change the Ca peak; eta1/kappa1 change W1 deviations; eta2/lambda2 change W2 deviations. phi_Ca and lambda2 are exactly flat on S, G, recovery time, W1, Mr and N1. Only r7 and k_X7 are negligible on every output near the Reference. The word "inert" should not be used for the first six.

[Numerical] Six parameters (V_G, K_G, k_Ad, r7, k_Cy, k_off) have a qualitative boundary somewhere in their range. The rest only scale outputs.

## 3. Thresholds in V_G and K_G (Part 3)

Files: `threshold_scan.csv`, `threshold_boundaries.csv`. Boundaries found by bisection to 1e-10 relative width after a coarse scan.

**Transition locations (A-secondary).**

| Parameter | Boundary | Low side → high side | Distance from Reference |
|---|---|---|---|
| V_G | 37.3243 | invalid → persistent | −38% |
| V_G | 55.2649 | persistent → recovered | −7.9% |
| K_G | 0.74672 | recovered → persistent | +49% |

Other parameters that cross a boundary: k_Ad 20.649 (recovered → persistent), r7 3.00589 and 10.1302, k_Cy 0.04744 and 0.1000015, k_off 0.0200081 and 0.066854.

**Abrupt or gradual?** [Observed] Abrupt. On the two sides of the V_G boundary the peak stress is 0.2209 and about 39 (at δ = 1e-9 relative distance; 41–46 further out), and the resting G is the same on both sides (1.1482). The K_G boundary behaves the same way (0.2166 vs about 38 to 42). Across the whole approach from 10% to 1e-9 the jump does not shrink; it is a discontinuity in the outcome, not a steep slope.

**Slowing near the boundary.** [Observed] On the recovered side the recovery time grows by about 16–18 h per decade of distance (V_G: 234.7 h at 3% to 304 h at 1e-7; at 1e-8 and closer it exceeds the 336 h window, label `recovered (slow)`). The time to reach the fate band also rises steadily (about 19 h per decade). [Numerical] This is the behaviour expected when a stable state is about to disappear in a fold (saddle-node) bifurcation, and the logarithmic growth is consistent with it. The analysis does not prove the bifurcation type.

**Dependence on numerics.** [Observed] The V_G boundary moves by at most 1.7e-7 relative across five solvers and tolerances (55.26490–55.26492), and by < 1e-12 across fate band, horizon, fate integrator and baseline tolerance variants. The K_G boundary moves by at most 1.2e-6 relative. The thresholds are numerically sharp; the dependence on the model's own choices (protocol, other parameters) is far larger than the dependence on numerics.

**Dependence on protocol (context only, not primary).**

| Protocol | Reference fate | V_G persistent/recovered boundary | K_G recovered/persistent boundary |
|---|---|---|---|
| A-secondary | recovered | 55.26 | 0.747 |
| A | recovered | 47.78 | 1.176 |
| B | persistent | 66.27 | 0.2534 |

[Observed] The boundary location is protocol-dependent. Under protocol B the Reference itself is on the persistent side.

[Numerical] "Persistent" means that the ODE system has another stable equilibrium that the trajectory settles on after the protocol. [Unsupported] Nothing here says what that state would correspond to in a brain, and no value should be read as a vulnerability level.

## 4. Parameter interactions (Part 4)

File: `parameter_interactions.csv`. Selection (to avoid a large grid):
- A: V_G × K_G boundary traced at 13 K_G values (20..100 V_G scan step 4, then bisection).
- B: V_G boundary shift under 13 partner parameters at multipliers 0.5, 0.8, 1.25, 1.5, 2.0 (r7, k_X7, phi_Ca and others serve as controls).
- C: 3 × 3 factorial for 16 pairs that are directly connected in an equation (the connection is recorded in the `link` column). For V_G and K_G pairs the steps are ±4% and ±10% so the cells stay on one side of the boundary.
Interaction labels are computed per output against additive and multiplicative predictions.

**V_G × K_G.** [Observed] The boundary is close to a straight line: V* = 45.37 + 19.69·K_G (R² = 0.99991, largest residual 0.16 in V_G). It runs from V* = 49.39 at K_G = 0.2 to 84.92 at K_G = 2. [Numerical] The two parameters act mostly through one combination, with a small departure from linearity. They are not independent: a K_G change can be offset by a V_G change (see section 5).

**V_G with partners (boundary shift, relative).**

| Partner | ×0.5 | ×2.0 |
|---|---|---|
| k_Ad | −8.6% | +11.1% |
| k_off | +12.7% | −10.7% |
| k_Cy | −2.4% | +6.1% |
| k_E | +2.8% | −1.9% |
| a_N | +0.5% | −0.9% |
| s_M | +0.9% | (not run, ×1.5: −0.6%) |
| r7 | +0.015% | −0.004% |
| k_X7, eta1, eta2, kappa1, lambda2, phi_Ca | all < 0.01% | |

[Observed] The V_G boundary moves substantially only with k_Ad, k_off and k_Cy. The plasticity parameters and the Ca parameters shift it by less than 0.01%. This is expected from the equations if those parameters lie downstream of stress, but the shift measurement is what supports it here.

**Factorial pairs.** [Observed] Across outputs, most cells are additive or have one acting parameter:
- additive for most outputs: V_G×k_E, V_G×k_Cy, V_G×s_M, a_N×k_E, s_M×k_E, k_E×k_Ad;
- interacting or multiplicative in many cells: V_G×k_Ad, V_G×k_off, k_Cy×k_off;
- eta1×kappa1, eta2×lambda2 and phi_Ca×tau_Ca: below 1% in nearly every cell, because they do not touch the outputs that move;
- k_X7×k_Cy: only k_Cy acts.
Per-cell values are in the CSV; the pair-level counts depend on the 1% limit and the additive/multiplicative tolerance, which are conventions.

## 5. Identifiability (Part 5)

File: `identifiability_results.csv` (column `kind`). Method: local central-difference sensitivities (±2%, Radau 1e-10/1e-12) of the 12 states sampled every 0.25 h, normalized per state by the Reference excursion; singular value decomposition; per-parameter "unique information" (the part of a parameter's sensitivity column that no combination of the other columns reproduces); a nonlinear compensation search for the most collinear pairs.

**Meaning.** This is numerical identifiability inside this model with noiseless outputs, assessed locally at the Reference. It is not biological identifiability. Real measurements are noisy, partial and slow, and real brains contain parameters and processes that this model does not.

**Rank.** [Observed] The 16 parameters give a sensitivity matrix whose normalized singular values drop to 2.2e-3 (14th), 1.4e-5 (15th) and 1.8e-10 (16th). Effective rank is 10 / 13 / 14 / 14 at relative cut-offs 1e-1 / 1e-2 / 1e-3 / 1e-4. [Numerical] At most 14 independent parameter combinations are visible from the 12 states, so 2 directions are not identifiable even without noise. The cut-offs are arbitrary resolution choices.

**Structurally indistinguishable pairs.**
- eta2 and lambda2: the null direction is (eta2, lambda2) = (−0.707, +0.707) in log-space. Changing eta2 by ×1.25 and lambda2 by ÷1.25 gives a trajectory distance of exactly 0 from the Reference. [Observed] Only their product matters while psi2 = 0 in the A-secondary protocol (E10). Unique information is 6e-10, which is zero to rounding.
- r7 and k_X7: cosine −0.999999, singular value 1.4e-5 relative. Both have a tiny effect (log-sensitivity norms 0.06 and 0.03 against 10–600 for the strong parameters), so they are nearly unobservable at the Reference, and not exactly degenerate. [Numerical] Compensation search reduces their difference to about 1e-9, which is below any realistic measurement resolution.

**Hard to distinguish (approximate).**
- k_E and s_M: cosine 0.99997, third-weakest direction (relative singular value 2.2e-3). Compensation removes 99% of the trajectory difference (s_M ×0.565 offsets k_E ×0.8; s_M ×1.47 offsets k_E ×1.2). Informing variables are the same (Nu, Ad).
- k_Cy and k_off: cosine −0.9989. Compensation removes 95–96% for ±20% (k_off ×1.06 offsets k_Cy ×0.8).
- V_G and K_G: cosine −0.994. Raising V_G by 20% is offset by lowering K_G to ×0.51, which removes 91.5% of the trajectory distance. Lowering V_G by 20% (the persistent side) is offset to 88% only at the edge of the search range (K_G ×2). Their sensitivities are large (norm 403 and 78), so an incomplete offset reflects nonlinearity, not a weak signal.
- a_N with k_Ad: cosine −0.79, moderate overlap, separable (unique information 0.16 and 0.14).

**Distinguishable.** [Observed] phi_Ca, tau_Ca (unique information 0.94 and 0.99), eta1 and kappa1 (0.64 and 0.68) are separable from the rest. phi_Ca and tau_Ca act only through Ca; eta1 and kappa1 act only through W1, and are only moderately collinear with each other (cosine 0.41). [Numerical] That is because each of these has a state variable (Ca, W1) to itself, not because it is large.

**Which outputs inform which parameter** (share of sensitivity, top variables):
- phi_Ca, tau_Ca: Ca (100%).
- eta1, kappa1: W1 (about 95%).
- eta2, lambda2: W2 (99%).
- k_Ad: Ad (79%).
- k_E, s_M: Nu (57%), Ad (34%).
- a_N: Ad (46%), Nu (33%).
- V_G, K_G, k_Cy, k_off, r7, k_X7: spread over W1, R, U, Cy, Mr (no variable above 21%).

**Are there enough independent outputs?** [Observed] No, in this model. At the 1e-2 cut-off the rank is 13 with all 12 variables. The rank counts for single variables and the greedy ordering are in the CSV (`single_variable_rank`, `greedy_variable_set`). The rank-14 figure for D alone at the 1e-2 cut-off, higher than the all-variable rank, comes from per-column renormalization in the subset test, so subset ranks are not directly comparable with the full-matrix rank and are reported as a rough guide only. The scalar outcome table (16 outputs) has rank 6 / 8 / 10 / 11 at the four cut-offs, which is below 16 for every cut-off. Three parameters affect at most one scalar output (phi_Ca → Ca peak, eta2 → W2_Dmax, lambda2 → W2_Dmax), and r7 and k_X7 affect none above 1%. [Numerical] The reported outcomes cannot separate the 16 parameters. Reading the full time courses helps (rank 14), but two directions stay unidentifiable.

[Unsupported] Real-brain identifiability. Whether any parameter could be estimated from imaging, microdialysis or behavior is outside this analysis.

## 6. Limits of this analysis

- One protocol (A-secondary) for all primary results. Protocols A and B were used for boundary context only.
- Local (Reference-centred) identifiability. The structure can differ at other points, especially near a boundary.
- The 1% and 25% cut-offs, the 5% step grid, the singular value cut-offs and the interaction tolerances are conventions I chose and stated. A different choice changes counts, not the direct observations.
- "Persistent" and "invalid" describe the ODE system's equilibria. They are not claims about a physiological state.
- Parameter bounds are the app's slider bounds. No bound was tested for biological plausibility.
- The 12-state sampling for identifiability omits the algebraic outputs (for example N1, N2) except through the scalar table.
- `tia_common.py` was edited once after Parts 1–3 ran (the `want_states` block moved before the `light` return so Part 5 could use it). This only affects calls with `want_states=True`; Parts 1–3 do not use it.

## 7. Things the analysis does not support

- A biological meaning for any parameter value, boundary or class.
- Any link between "persistent" and a psychiatric or neurological condition.
- Any statement that a particular parameter is inert, safe, or protective.
- Any claim about the identifiability of the parameters from experimental data.

## 8. Files and reproduction

All files are in `research/threshold_identifiability/`.

| File | Content |
|---|---|
| `tia_common.py` | helpers; calls the frozen engine; defines no equations |
| `01_baseline.py` → `baseline.json` | Part 1 |
| `02_one_parameter.py` → `one_parameter_sensitivity.csv`, `one_parameter_summary.csv` | Part 2 |
| `03_threshold.py` → `threshold_scan.csv`, `threshold_boundaries.csv` | Part 3 |
| `04_interactions.py` → `parameter_interactions.csv` | Part 4 |
| `05_identifiability.py` → `identifiability_results.csv` | Part 5 |

Run from this folder with the project's `.venv/bin/python`, in order 01 to 05. Use `< /dev/null` when starting in the background (the worker pool otherwise fails). Run time is about 3 to 10 minutes per script on 6 workers.

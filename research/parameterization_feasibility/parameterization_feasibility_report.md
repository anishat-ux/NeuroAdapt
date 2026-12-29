# NeuroAdapt parameterization feasibility assessment

**Status: research and assessment only.** No engine equation, Reference configuration, profile value, slider bound, experiment-store code, graph code or Results page was changed. All new work is in `research/parameterization_feasibility/`. Nothing was committed or pushed.

Companion files in this folder:
`parameterization_matrix.csv` (17 rows, 23 columns), `disorder_profile_assessment.md`, `slider_range_assessment.md`, `five_experiment_workflow_audit.md`, `sources_and_evidence_gaps.md`. Supporting scripts and data: `mbias_scan.py/.csv`, `slider_grid_classes.py/.csv`, `build_matrix.py`.

---

## 1. Bottom line

1. **No adjustable parameter is "potentially parameterizable" today.** A numerical disorder-specific value needs direct evidence for the quantity the parameter represents, plus a defensible conversion into this model's normalized units. Neither exists for any of the 16 model parameters or for `M_bias`. This restates the evidence audit's result and the later analyses did not change it.
2. **Two parameters have a direction-level candidate**, both weak: `V_G` (reduced astrocytic uptake capacity, MDD only; contested in schizophrenia) and `s_M` (reduced microglial sensing, one bipolar high-inflammation subgroup). Neither supports a magnitude.
3. **Strong effect in the simulation is not evidence about biology.** The parameters with the largest effect (`V_G`, `K_G`, `k_Ad`, `k_off`, `M_bias`) are the ones with no measured counterpart, and each has a class boundary inside its slider range.
4. **Separate disorder-specific values cannot currently be justified.** Several parameter pairs cannot be told apart even in the model alone (`eta2`/`lambda2` exactly; `V_G`/`K_G`, `k_E`/`s_M`, `k_Cy`/`k_off` approximately; `r7`/`k_X7` locally).
5. **The five-experiment workflow works as built**, and I re-ran it end to end in temporary directories (section 4). It exists only on this machine: the GitHub repository does not contain it yet.
6. **It is acceptable for the four disorder-inspired profiles to remain equal to the Reference** until evidence justifies differences.

---

## 2. Stage 1: what the repository and code actually contain

### 2.1 The GitHub repository versus the local working tree

I fetched `github.com/anishat-ux/NeuroAdapt` and its API. `main` is at commit `5afae24` ("feat: add scientific display-name aliases"), which is also the local `HEAD`. Requests for `app/core/profiles.py`, `profiles/` and `research/` on GitHub return HTTP 404.

| Item | On GitHub `main` | In the local working tree |
|---|---|---|
| Engine, `configs/reference.yaml`, `evidence/`, `experiments/`, `docs/`, display-name aliases, Streamlit app up to `5afae24` | Yes | Yes (identical; no tracked frozen file differs) |
| `profiles/` (five profile files, README) | **No** | Yes, untracked |
| `app/core/profiles.py`, `experiment_store.py`, `comparison.py` | **No** | Yes, untracked |
| `app/ui/results_views.py`, `app/views/saved_experiments.py` | **No** | Yes, untracked |
| Modified `app/streamlit_app.py`, `app/ui/plots.py`, `.gitignore` | Old versions | Yes, uncommitted |
| `tests/test_profiles.py`, `test_experiment_store.py`, `test_comparison.py` | **No** | Yes, untracked |
| `research/` (evidence audit, threshold and identifiability analysis, this assessment) | **No** | Yes, untracked |

**Discrepancy 1.** Anything described in earlier reports as the five-profile workflow, saved experiments or the comparison page exists only in the uncommitted local tree. A fresh clone of GitHub does not have it.

**Discrepancy 2.** The README, on GitHub and locally, still says "Stages 1-3 ... No Streamlit app, no Plotly ... exist yet". The app exists and has for several stages. The README is stale.

### 2.2 The Reference

- **Source of truth:** `configs/reference.yaml`, loaded by the engine. Config hash `57c5fec3b47f18f3…`. The app refuses to run a batch if the loaded hash differs from `FROZEN_CONFIG_HASH`.
- **`profiles/primary/reference.json` holds no parameter values.** They are read from the YAML at load time, and loading fails on a hash mismatch.
- **Unchanged baseline:** the frozen-file check (83 files under `src configs experiments evidence docs`) gave no difference against the recorded hashes. `git status` shows no modified file in those directories. The Reference reproduces trajectory hash `03e87f640e07781d…` on the primary protocol, equal to the recorded Experiment_A_secondary hash.
- **The Reference cannot be saved over through the app** (`save_primary` raised "the Reference profile is locked" in my test).

**How to describe the Reference.** The intended meaning is a *normal/baseline brain model*, operationally the existing Reference configuration. That is a modelling convention. It is not a clinically verified normal brain. The repository supports that framing: the README states that every default is an exploratory placeholder, "no row [of the evidence registry] is empirically supported", and the profiles README says the Reference is "a mathematical reference condition, not a clinically verified normal human brain".

Two facts limit what "baseline" can mean here:
- On the primary protocol (A-secondary) the Reference recovers (stress peak 0.108, recovery 217.7 h). On the file-default protocol (Experiment B, five pulses) the same Reference ends in a persistent high-stress state (README: `Reference_five_pulse_persistent_state`). The model has two stable no-input states, and which one the Reference ends in depends on the protocol. "Baseline" therefore describes the starting configuration, not a protocol-independent healthy outcome.
- The Reference value of `V_G` is 7.9% away from its class boundary and that of `k_off` is 33% away (section 3.3), so the Reference sits close to two transitions.

### 2.3 The five profiles

Read from `profiles/primary/*.json` and through `app/core/profiles.py`:

| Profile | Kind | Editable in app | Values differing from Reference | `M_bias` |
|---|---|---|---|---|
| Reference | reference | no (locked) | 0 | 0 |
| BD-inspired | primary | yes | 0 | 0 |
| MDD-inspired | primary | yes | 0 | 0 |
| Schizophrenia-inspired | primary | yes | 0 | 0 |
| ADHD-inspired | primary | yes | 0 | 0 |

All five saved experiments I generated share trajectory hash `03e87f640e07781d…`. The four disorder-inspired files store `parameterized: false`, hypothetical, and not clinically validated. MDD and schizophrenia carry a recorded candidate direction (`V_G` reduce, `applied: false`, `magnitude: null`), BD and ADHD carry none.

**Discrepancy 3.** Those two candidate-direction records still carry the supplied review's ratings ("strong" for MDD, "moderate" for schizophrenia). The evidence audit (section 11) proposed lowering them (MDD to "direction only, weak to moderate at marker level"; schizophrenia to "contested") and the proposal was never applied, as it said. The profile metadata is therefore more favourable than the audited evidence.

### 2.4 Adjustable parameters and slider bounds

Exactly 16 model parameters plus `M_bias` are adjustable (`engine_bridge.ADJUSTABLE_MODEL_PARAMS`, enforced by an assertion in `controls.py`). The slider bounds are the engine registry's `sample_range`, identical to `hard_range`. Each slider is a discrete `select_slider` with 41 to 44 positions (log-spaced for log-scale parameters) that always includes the Reference value. `M_bias` runs from −1.00 to +1.00 in steps of 0.05. Full table in `slider_range_assessment.md` and the matrix.

The registry labels every Reference value class "X" (exploratory placeholder). Bounds are described as sampling and validation windows. They are not literature ranges.

### 2.5 Execution, storage, display and comparison

| Function | Where | Behavior verified |
|---|---|---|
| Run one experiment | `experiment_store.run_experiment(profile, protocol)` | Snapshots the profile and protocol, calls `engine_bridge.run`, writes the result |
| Run all five | `run_all_primary()` | Runs each primary profile from its saved file, sequentially, one shared batch id |
| Storage | `results/experiments/<id>/experiment.json` + `timeseries.csv`, read-only, never overwritten, git-ignored | Series hash checked on load |
| What is stored | Profile snapshot (all values), protocol, config hash, solver, trajectory hashes, outcomes, recovery analysis, end state, warnings, full time series of 12 states and algebraic outputs | |
| Individual graphs | `results_views.individual_view`: eight panels (dopamine, D1, D2, W1/W2, Ca and glutamate, microglia and cytokines, stress and reserve, recovery trajectories) | Drawn from stored series |
| Comparison | `comparison.build_set`, `results_views.primary_comparison_view` and `exploratory_comparison_view`: metric table with differences from the Reference, overlaid panels, CSV and ZIP export | Verified in a fresh process |

**Graphs are stored as data, not as images.** The saved series are enough to redraw every graph exactly, and the export includes the CSV, but no PNG or figure file is written. If "persistent storage of graphs" means image files, that part is not implemented.

The comparison page and the single-run view are in one page named "Saved Experiments & Comparison" (profile editing, run buttons, saved results, comparison). The older "Results & Visualizations" page is the original Explore-mode output and does not read saved experiments.

---

## 3. Stage 2 and 3: feasibility matrix and what the analyses imply

The full matrix (23 columns for each parameter) is `parameterization_matrix.csv`. Summary:

| Parameter (slider label) | Evidence for a direction | Effect in the model (A-secondary) | Identifiability | Recommendation |
|---|---|---|---|---|
| `V_G` (mxG) | MDD weak, schizophrenia contested | Class change at −7.9% | Coupled to `K_G` | **Direction-only candidate** |
| `K_G` (Gu_hS) | None | Class change at +49% | Coupled to `V_G` | Keep at Reference |
| `phi_Ca` | None in humans | Own output only (Ca peak) | Yes | Investigate further |
| `tau_Ca` | None | Own output only | Yes | Investigate further |
| `a_N` | None | Moderate | Partly | Keep at Reference |
| `k_E` | None | Moderate | Not apart from `s_M` | Keep at Reference |
| `k_Ad` | None (animal only, indirect) | Class change at +72% | Moderately | Investigate further |
| `r7` | None (normalized ratio) | Negligible near Reference | Not apart from `k_X7` | Keep at Reference |
| `s_M` | Bipolar subgroup, very weak | Moderate | Not apart from `k_E` | **Direction-only candidate** |
| `k_X7` | None | Negligible near Reference | Not apart from `r7` | Keep at Reference |
| `k_Cy` | MDD cytokine level up, contradicted postmortem | Class change at +137% | Not apart from `k_off` | Investigate further |
| `k_off` | None | Class change at −33% | Not apart from `k_Cy` | Keep at Reference |
| `eta1` | Bipolar, qualitative | W1 and recovery time only | Yes | Investigate further |
| `kappa1` | Bipolar, qualitative | W1 and recovery time only | Yes | Investigate further |
| `eta2` | None | W2 only | Product only | Exploratory only |
| `lambda2` | None | W2 only | Product only | Exploratory only |
| `M_bias` | Theory only; record rates it "challenged" | Class change at about +0.11 | Not assessed | Keep at Reference (Custom Brain: exploratory) |

Counts: Potentially parameterizable 0; Direction-only candidate 2; Investigate further 6; Keep at Reference 7 (including `M_bias`); Exploratory only 2.

### 3.1 How the existing findings change what can be assigned

Sources: `research/threshold_identifiability/*` and `final_validation_report.md`, re-checked by the validation step (all six analysis CSVs reproduce cell for cell).

- **`V_G` and `K_G` thresholds.** The persistent/recovered boundary is at `V_G` = 55.2649 (−7.9%) and `K_G` = 0.74672 (+49%), abrupt (peak stress about 0.22 versus about 38–46 within a relative gap of 1e-9) and stable across eight solver settings (relative spread at most 1.75e-7 for `V_G`, 1.2e-6 for `K_G`). These are thresholds of this mathematical model on this protocol, not disease thresholds. **Consequence:** any literature-derived change of tens of percent in `V_G` would land on one side of the boundary or the other, and which side would be set by an unproven expression-to-uptake conversion. A persistent outcome for an MDD- or schizophrenia-inspired profile would be a modelling artefact that is easy to mistake for a finding.
- **`V_G`/`K_G` interaction.** The boundary follows `V*` ≈ 45.4 + 19.7·`K_G` over `K_G` 0.2–2.0 (27 out-of-sample points, maximum error 0.145; a quadratic fit is better, so the line is approximate). The two parameters act mostly through one combination. **Consequence:** a `V_G` value cannot be read independently of `K_G`, and no study supplies `K_G`.
- **`eta2`/`lambda2` exact degeneracy.** Equation E10 with `psi2` off contains only the product `eta2·lambda2`. **Consequence:** these cannot be given separate values. At most one combination could ever be assigned, and only if D2-plasticity evidence existed (none does).
- **`r7`/`k_X7` local near-degeneracy.** At `r7` = 300 the P2X7-type activation is far below its threshold, so only `k_X7/r7²` matters to first order. The parameters are not structurally degenerate (the pairing breaks where `r7` is small), and both are almost invisible near the Reference.
- **Structural versus practical identifiability.** Structural: eta2/lambda2 (exact). Practical: with idealized independent noise at 1% of each state's excursion, 13 combinations have a standard error below 0.1 in ln p, but `r7` and `k_X7` stay essentially unconstrained (standard errors about 0.3 and 0.16 in ln p). Low sensitivity at Reference is a separate property (`r7`, `k_X7`, and `tau_Ca` to a degree). Real data would be noisier, sparser and affected by model error, so the numerical results say nothing about what could be estimated from experiments.
- **Parameters that affect their own output but not stress or recovery.** `phi_Ca` and `tau_Ca` change only the calcium trace; `eta2` and `lambda2` change only W2 deviation; `eta1` and `kappa1` change W1 deviations and recovery time. The earlier audit called several of these "inert". That was true only for stress, glutamate and recovery, and it has been corrected. These parameters can be varied without changing the headline outcomes, but a visible change in a W1 or calcium trace does not give the parameter a biological value.
- **14 locally visible combinations.** The count is the number of singular values of the 20,760 × 16 sensitivity matrix above a relative cutoff (stable from 1.4e-5 to 2.2e-3). It equals 16 minus two first-order null directions (`eta2`/`lambda2` and `r7`/`k_X7`). It counts directions in parameter space at the Reference, not parameters that could be estimated individually. The weakest of the 14 is about 450 times less visible than the strongest, and several of the 14 are nearly collinear pairs (`V_G`/`K_G`, `k_E`/`s_M`, `k_Cy`/`k_off`).
- **A strong graph effect is not a known biological value.** `V_G`, `K_G`, `k_Ad`, `k_off` and `M_bias` change the plots most and are measured by nothing in the supplied literature.

### 3.2 What the evidence base itself can and cannot carry

- Sources: two Consensus-generated PDFs. Of 65 DOIs, 64 resolve to the paper the review printed; one (Zhao 2017) could not be verified. **Abstracts were read for 57 of them; no paper was read in full** (one preprint's text was searched for specific claims). DOI verification confirms that the citation exists and matches a title. It does not verify that the review's description of the finding is correct, and it is not a check of any paper's results.
- All numbers quoted in the matrix (for example "13 of 26 studies decreased" or "SMD 0.37") are the values the audit recorded from abstracts and review text, not values I re-derived.
- Findings concern frontolimbic cortex, thalamus, CSF or midbrain. The model node is nucleus accumbens/striatum. No document supplies a striatal glial measurement for the four disorders.
- Findings concern diagnostic groups that are heterogeneous. Recent syntheses cited by the audit report that microglial changes track subgroups and symptom dimensions better than diagnoses.

### 3.3 Class boundaries inside the slider ranges

| Parameter | Boundary values (one parameter moved, A-secondary) | Distance from Reference |
|---|---|---|
| `V_G` | 37.3243 (invalid below), 55.2649 (persistent below) | −38%, −7.9% |
| `K_G` | 0.74672 (persistent above) | +49% |
| `k_Ad` | 20.649 (persistent above) | +72% |
| `k_off` | 0.0200081 (invalid below), 0.066854 (persistent below) | −80%, −33% |
| `k_Cy` | 0.04744 (persistent above), 0.1000015 (invalid above) | +137%, +400% |
| `r7` | 3.00589 (invalid below), 10.1302 (persistent below) | −99%, −96.6% |
| `M_bias` | between +0.10 and +0.15 (persistent above), +1.00 invalid | about +0.11 |

---

## 4. Stage 6: is the five-experiment workflow met?

Short answer: **yes, as built, on this machine.** Details in `five_experiment_workflow_audit.md`. Verified by an end-to-end run in a temporary profiles copy and temporary results directory:

1. Five independent runs (one call each) saved five experiments, each with its own folder and id.
2. A new Python process listed all six experiments (after an additional BD rerun), found no problems, selected the five latest primary runs, built a comparison and produced 115 comparison rows and graph data.
3. Editing the BD profile changed only `bd_inspired.json` (previous version kept in `history/`). The Reference file and the other three profile files were untouched.
4. All five saved experiments were byte-identical (`experiment.json` and `timeseries.csv`) after the BD edit. The saved BD snapshot kept its original value (`tau_Ca` 0.05) while the profile now held 0.06. The edit was a test fixture in a temporary directory, not a proposed value.
5. A rerun of BD created a new experiment with a new id, and different reproducibility hash from the original.
6. The real `profiles/` directory was unchanged, and no `results/` directory was created in the repository.

Gaps are listed in section 6.

---

## 5. Recommendations

**For the primary profiles:** keep all four disorder-inspired profiles at the Reference values. Do not apply the two direction-level candidates as numbers. Lower the two stored candidate-direction ratings as the evidence audit proposed (needs your approval).

**For future modelling, in this order:**
1. Decide whether the project needs profiles that differ at all. Equal profiles are scientifically acceptable and are the only position the evidence supports.
2. If differences are wanted, define them as **exploratory ablation sets** (Custom Brain profiles, interval-valued, labelled as exploratory assumptions) and not as primary disorder presets.
3. Vary `V_G` and `K_G` together, and report the side of the boundary each run lands on.
4. Treat `eta2`/`lambda2`, `k_E`/`s_M`, `k_Cy`/`k_off` and `r7`/`k_X7` as single combined effects.
5. Targeted, verified literature work (full text) in this priority: functional glutamate-uptake kinetics (striatal), adenosine clearance kinetics, the expression-to-uptake bridge, subgroup-resolved microglial data. See `sources_and_evidence_gaps.md`.

**Housekeeping that needs your decision (nothing was done):**
- Commit the local work to GitHub (user decision).
- Update the stale README status line.
- Lower the two candidate-direction ratings in `mdd_inspired.json` and `scz_inspired.json`.
- Decide whether profile editing should warn when a slider crosses a class boundary (a future feature; not in this stage).

---

## 6. Remaining implementation gaps

1. The five-profile workflow, saved experiments and Results comparison are uncommitted and not on GitHub.
2. Graphs are stored as data, not image files.
3. The four disorder-inspired profiles equal the Reference, so the Results page currently shows identical curves, as the page notes explain. The workflow is functional but not yet informative about any condition.
4. No real experiments have been saved yet (`results/` does not exist). I verified persistence in temporary directories and through the existing test suite, not in the default store.
5. Sliders give no warning when a slider crosses a boundary or enters a region with no stable resting state. An invalid combination fails at run time with an error message. A persistent or recovered-slow result is labelled after the run.
6. `M_bias` has no entry in the parameter registry and was not part of the identifiability analysis.
7. The README is out of date.
8. Profile metadata ratings are not yet lowered (Discrepancy 3).

## 7. Verification performed

- Frozen-file hash check (83 files): no difference.
- Reference configuration hash equals the frozen hash (`57c5fec3b47f18f3…`).
- Five-experiment workflow run end to end (section 4).
- `M_bias` slider scan on the primary protocol (41 values; `mbias_scan.csv`).
- Class counts per slider (`slider_grid_classes.csv`).
- Full test suite: 911 passed (8 min 45 s), run after all analysis scripts; the suite exercises profiles, the experiment store and comparison.
- Profile files and research files were hashed before and after; the existing research files and profile JSON were not altered.

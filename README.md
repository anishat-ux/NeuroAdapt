# NeuroAdapt v1: mathematical engine and validation framework

Status: **Stages 1-3 (mathematical engine, validation, review package).** No Streamlit app, no
Plotly, no JavaScript canvas, and no deployment exist yet (Stage 4 needs separate approval).

## What this is

A population-level coupled ODE model (12 states) of one nucleus-accumbens/striatum node with
D1-type and D2-type medium spiny neuron pools, astrocytic calcium, extracellular nucleotides
(ATP/ADP pooled), adenosine, microglial sensing and inflammatory reactivity, cytokine,
astrocytic glutamate uptake, synaptic strength, stress, and reserve. Python (NumPy, SciPy).

It supports a science-fair project on the question: *does altered neuron-glia communication
contribute to increased neural vulnerability to repeated reward-circuit input compared with a
typical neural system?*

## Safety and scientific-honesty statements

- **Not validated.** Every parameter default and range is an *exploratory placeholder* unless a
  row in `evidence/registry.csv` says it is empirically supported. No row does. Nothing here
  claims the model or its mechanisms are biologically validated.
- **Frozen defaults.** The parameter defaults in `configs/reference.yaml` are frozen. They were
  not tuned to obtain any outcome. Alternative configurations must be separately named and
  compared against the frozen one.
- **No diagnosis, no individual prediction, no causal claim.** The simulator does not diagnose
  bipolar disorder, does not predict any person's behaviour, and does not show that bipolar
  disorder causes substance-use vulnerability.
- **Emergent behaviour is not biology.** At the frozen defaults the Reference condition has two
  stable no-input states and, after three or more identical pulses, ends in the high-stress
  one (`Reference_five_pulse_persistent_state`). This is an emergent result of exploratory
  parameters and is not evidence that typical human neural systems undergo the same transition.
- **Generic input only.** Dopamine-related input is an abstract mathematical pulse train
  (amplitude, duration, interval, count, recovery). There are no drug names, doses, or
  substance-use presets.
- **Outcome-neutral.** The altered scenario can produce neutral, mixed, better, or worse
  outcomes. No parameter is tuned toward a predetermined result.
- **Scenarios G1-G5 are hypothetical parameter perturbations**, not established
  bipolar-disorder profiles. `M_bias` is an abstract circuit-bias parameter, not a measured
  bipolar-disorder feature.
- **Transcriptomics stays separate.** This code never imports or reads transcriptomic data, and
  transcriptomic fold changes are never used as parameter multipliers. The human datasets do not
  measure repeated exposure and do not establish a causal vulnerability mechanism.
- **Literature.** No literature text has been reviewed yet. Citations in the evidence registry are
  `recalled_unverified` until verified against supplied sources.

## Layout

```
neuroadapt/
  configs/reference.yaml            frozen Reference configuration (exploratory placeholders)
  docs/                             decisions_log, equations_to_code, parameter_registry.csv,
                                    protocol_selection_rule, environment, stage3_review_report
  evidence/                         separate evidence registry (all rows recalled_unverified)
  experiments/                      generated reports, CSV/JSON, hashes (reproducible by scripts)
  scripts/                          run_* analyses and generators
  src/neuroadapt_model/             registry, params, config_io, algebra, equations, baseline,
                                    protocol, simulate, scenarios, outcomes, equilibria,
                                    stability, experiment, convergence, sensitivity, evidence
  tests/                            pytest (markers: invariant, directional, emergent, slow)
```

## Running

```
.venv/bin/python -m pytest                              # all tests
.venv/bin/python scripts/run_reference_report.py        # Reference equilibrium report
.venv/bin/python scripts/run_equilibria_analysis.py     # equilibria, saddle, basins, variants
.venv/bin/python scripts/run_protocol_scan.py           # Reference-only protocol map + Experiment A rule
.venv/bin/python scripts/run_experiments.py             # Experiments A and B
.venv/bin/python scripts/run_convergence.py             # solver convergence
.venv/bin/python scripts/run_sensitivity.py --workers 7 # sensitivity + structural variants
.venv/bin/python scripts/reproducibility_hashes.py      # reproducibility record
.venv/bin/python scripts/report_protocol_floors.py     # follow-up Task 1: protocol floors / recovery
.venv/bin/python scripts/run_dopamine_audit.py --workers 8   # follow-up Task 2: dopamine/cue audit
.venv/bin/python scripts/run_mbias_magnitude.py --workers 8  # follow-up Task 3: M_bias magnitudes
.venv/bin/python scripts/run_sobol.py --workers 8            # follow-up Task 4: transformed-space Sobol feasibility
```

Test markers separate **invariant** (mathematical; a failure is a code or maths error),
**directional** (local sign checks of individual couplings) and **emergent** (records of
frozen-Reference behaviour; not biological claims).

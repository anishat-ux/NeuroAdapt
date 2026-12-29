# Experimental profiles

Profiles are the parameter configurations used by the five-condition experiment workflow
(page **Saved Experiments & Comparison**). They are loaded and validated by `app/core/profiles.py`.
A profile holds model parameters only; it never contains equations, and every run goes through the
existing frozen engine (`app/core/engine_bridge.py` → `src/neuroadapt_model/`).

This file is the decisions record for profiles. `docs/decisions_log.md` is part of the frozen,
hash-checked tree and is deliberately not edited.

## What the profiles are, and are not

- **Reference** is the fixed baseline configuration of the model: the frozen defaults in
  `configs/reference.yaml`. It is a mathematical reference condition, **not** a clinically verified
  normal human brain.
- **BD-, MDD-, schizophrenia- and ADHD-inspired profiles** are hypothetical, exploratory
  configurations. They are **not** representations of diagnosed individuals, are **not** clinically
  validated, and are **not** brain models of these conditions.
- **Custom Brain** profiles are researcher-defined exploratory configurations. They are not
  associated with any psychiatric diagnosis (the app refuses diagnosis words in their names).

## Current status: the four disorder-inspired profiles are not yet parameterized

Every parameter value in the four disorder-inspired profiles equals the Reference value
(decision of the researcher, Checkpoint 2). The initial five-condition comparison will therefore
produce trajectories identical to the Reference. **Identical outputs do not establish biological
equivalence**; they only reflect that no parameter has yet been changed.

Numerical values will be investigated separately (further literature review and parameter
sensitivity analysis). Nothing in this repository has been tuned to produce a particular outcome.

## Evidence-informed candidate directions (recorded, NOT applied)

Source: `_NeuroAdapt_Scientific_Literature_Review_and_Evi.pdf`, a Consensus-generated review
supplied by the researcher (kept locally, not committed). The review states that it had no access
to the NeuroAdapt code and that exact parameter assignment is not supported. The papers it cites
were **not independently retrieved or verified**; they are recorded as "cited in the supplied
review" only.

| Profile | Candidate | Review's evidence rating | Kind of evidence | Applied |
|---|---|---|---|---|
| MDD-inspired | possible reduction in `V_G` (astrocytic glutamate uptake capacity) | strong but indirect | human postmortem marker expression (EAAT1, EAAT2, glutamine synthetase) and MRS | no |
| Schizophrenia-inspired | possible reduction in `V_G` | moderate | human postmortem, layer-specific anterior cingulate | no |
| BD-inspired | no supported parameter change identified | mixed | — | — |
| ADHD-inspired | no supported parameter change identified | insufficient | — | — |

A **direction** is distinguished from a **magnitude**: no source supplies a numerical magnitude for
any model parameter, so any number would be an assumption and must be labelled as one.

Limitations recorded with each candidate:

- Marker expression and bulk MRS metabolite levels are indirect readouts; they do not map one-to-one
  onto an uptake rate (the review itself says Glx "does not equal extracellular glutamate clearance").
- The findings are mainly from frontolimbic / anterior cingulate cortex; the model is a
  corticostriatal reward circuit.
- Diagnoses are not unitary biological profiles; diagnosis-averaged parameters can mislead.

### Mechanisms in the review that are deliberately NOT mapped

| Review topic | Why it is not mapped |
|---|---|
| Dopamine / reward differences (MDD blunting, BD mania, schizophrenia misallocation) | The only dopamine-related inputs are the stimulation amplitude `A` (held identical across the primary comparison) and `M_bias` (kept separate from diagnoses). The dopamine parameters `tau_D`, `beta1`, `beta2` are frozen. |
| Microglial activation (TSPO PET, CSF cytokines) | Rated weak as a uniform claim; postmortem findings mixed or non-inflammatory. `k_X7`, `k_Cy`, `k_off`, `s_M` stay at the Reference. |
| MRS Glx levels | Bulk metabolite, not extracellular glutamate or clearance. |
| Astrocytic calcium, nucleotide sensing, recovery kinetics | The review reports few or no direct human functional data. `phi_Ca` also has no downstream effect while `rho_A = 0`. |

## How a profile separates findings, directions and values

Each disorder-inspired profile keeps two distinct kinds of record:

| Record | Field | Holds | Holds a number? |
|---|---|---|---|
| Research hypothesis | `candidate_directions` | **finding** (the reported biological finding), **direction** (proposed direction of change), the review's evidence rating, kind of evidence, limitations, sources named by the review and their verification status | No (`magnitude: null`, `applied: false`) |
| Applied value | `parameter_settings` | one entry per value that differs from the Reference: **value**, Reference value, actual direction, linked finding and proposed direction (if any), **value_basis**, **justification**, **sources**, **confidence**, **limitations** | Yes |

`value_basis` is one of `directly_measured`, `literature_derived`, `estimated`, `exploratory_assumption`.
Rules enforced in `app/core/profiles.py`:

- A literature-supported direction never makes a value evidence-based. Every new or changed value
  starts as `exploratory_assumption` with confidence `unassessed`; only the researcher can reclassify it.
- `directly_measured` and `literature_derived` need a stated justification, at least one source and an
  assessed confidence; `estimated` needs a justification.
- A value that goes against the recorded proposed direction is refused.
- The records must match the values exactly (one per changed value, none for unchanged values).
- `parameterized`, `parameterization_status` and `status_note` are derived from the values on every
  write and are never read back from a file, so an overwritten preset can no longer claim to be
  unparameterized (and an unchanged one cannot claim to be parameterized).

## Decisions (Checkpoint 2)

1. All four disorder-inspired profiles start at the exact Reference values; candidate directions are metadata only.
2. `M_bias = 0` in all five primary profiles; `M_bias` is adjustable in Custom Brain only and is not associated with any diagnosis.
3. Primary protocol: **A-secondary**, locked and identical for all five primary experiments. Other protocols are for separately labelled exploratory experiments.
4. Adjustable parameters: exactly the existing 16 (`engine_bridge.ADJUSTABLE_MODEL_PARAMS`) plus `M_bias`, with the existing slider bounds (registry sampling range). No frozen parameter was made adjustable.
5. Slider groups follow the parameters' roles in the equations: astrocytic (`V_G`, `K_G`, `phi_Ca`, `tau_Ca`), purinergic signaling (`a_N`, `k_E`, `k_Ad`, `r7`), microglial (`s_M`, `k_X7`, `k_Cy`, `k_off`), synaptic plasticity (`eta1`, `eta2`, `kappa1`, `lambda2`), other (`M_bias`). There is no neuronal group because no neuronal parameter is adjustable.
6. Saved experiment results go to `results/experiments/` (git-ignored); the review PDF is git-ignored.

## Files

- `primary/reference.json`: metadata only. It contains no parameter values; they are read from
  `configs/reference.yaml` at load time, and loading fails if the config hash differs from the frozen hash.
- `primary/{bd,mdd,scz,adhd}_inspired.json`: complete explicit values of all 16 adjustable parameters,
  `M_bias`, evidence status, candidate directions and applied-value records (currently none).
- `primary/history/`: the previous version of a preset, kept automatically when the researcher explicitly
  overwrites it.
- `custom/<name>.json`: researcher-defined Custom Brain profiles.

## Editing rules (enforced in code)

- The Reference is never written by the app.
- Moving a slider changes only the on-screen working copy; a preset is overwritten only after the explicit
  "Overwrite the saved preset" confirmation, and the old file is kept in `history/`.
- A custom profile name that already exists is not overwritten.
- Values outside the slider bounds, unknown or frozen parameters, and non-zero `M_bias` in a primary profile are rejected.

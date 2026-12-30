# Five-profile interpretation

Research/documentation only. No profile was changed.

## Precise definition of each configuration

- **Reference / baseline neural circuit.** The frozen default parameter set in `configs/reference.yaml` (config hash 57c5fec3...). It is a self-consistent mathematical baseline of the 12-state neuron-glia circuit, not a clinically verified normal human brain. Its resting state is calibrated so that each pool sits at its baseline (G0 = U0 = 1, etc.); which stable state it ends in after stimulation depends on the protocol.
- **BD-inspired configuration.** A hypothetical, exploratory parameter set intended to hold any future bipolar-disorder-informed changes. Currently equal to the Reference.
- **MDD-inspired configuration.** Same, for major depressive disorder. Currently equal to the Reference. Carries a recorded, not-applied candidate direction (possible V_G reduction).
- **Schizophrenia-inspired configuration.** Same, for schizophrenia. Currently equal to the Reference. Candidate direction (V_G) recorded as contested.
- **ADHD-inspired configuration.** Same, for ADHD. Currently equal to the Reference. No candidate direction (no quantitative glial evidence).

## Why the four disorder configurations currently retain Reference values

Across the research stages, no disorder-parameter pairing reached direct or indirect quantitative support: of 68 cells, 0 were class A or B, 1 directional-only (C), 6 contradictory (D), 61 no-evidence (E) in the corrected calibration baseline. The barriers are specific: the model's glutamate axis has no measured reference concentration; its time unit has no fixed physical mapping; cytokine/TSPO levels are not the model's rate constants; microglial markers are not the abstract reactivity variable; and several parameters are confounded or structurally degenerate. Assigning a number to any disorder would therefore be an unsupported choice, and because the Reference calibration compensates (s_G is recomputed), a chosen V_G/K_G would change dynamics with no empirical basis. The honest state is: no defensible change yet, so the configurations are identical.

## How to describe them without misleading judges

- Call them **"configurations"** or **"inspired profiles"**, never "the BD brain" or "a patient".
- State that **all five are currently identical** and **why** (no defensible numerical change), and that identical outputs do not mean the disorders are biologically equivalent.
- Present the Reference as a **mathematical baseline**, not a healthy human brain.
- Frame the disorder configurations as **named slots awaiting evidence**: each will differ only when a process-matched, unit-compatible measurement supports a specific parameter, and any change will be recorded with its evidence basis (the profile system already enforces this: value_basis, confidence, sources).

## Preserving future parameterization

The architecture already supports evidence-graded future changes: a disorder profile can hold per-parameter records (value, basis, justification, sources, confidence, limitations), a value defaults to `exploratory_assumption` until the researcher reclassifies it, and candidate directions are stored separately from applied values. So keeping the profiles at Reference now does not foreclose anything; it simply reflects that the evidence bar has not been met.

## One-line summary for each

- Reference: the fixed mathematical baseline.
- BD / MDD / schizophrenia / ADHD-inspired: hypothetical configurations currently equal to the baseline, reserved for future evidence-supported changes, not models of diagnosed patients.

# One-page reference sheet

A single page to hold at the board. Concise by design.

## What it is (2 sentences)
NeuroAdapt is an interactive 12-variable mathematical model of a small reward circuit that includes neurons, astrocytes, and microglia, built to explore how neuron-glia communication shapes the circuit's response to repeated stimulation. Its main result is an honest one: current evidence does not justify disorder-specific parameter values, so the four disorder-inspired profiles remain identical to the Reference baseline.

## Research question
Does altered communication between neurons and their support cells change how well a reward circuit recovers from repeated stimulation - does it recover, or get stuck?

## Main model components
- **Dopamine input** and two neuron populations (**D1**, **D2**).
- **Astrocyte** signals: glutamate (a lumped ambient pool) and calcium (observational - its downstream coupling is off).
- **Microglial** signals: nucleotides, adenosine, a scalar reactivity index, cytokines.
- **Circuit state:** synaptic strength, accumulated stress, repair reserve.
- Solved as coupled differential equations; variables normalized (resting = 1); time in simulation hours.

## The five profiles
Reference (fixed mathematical baseline) plus four disorder-inspired configurations (bipolar, depression, schizophrenia, ADHD). The four names were the chosen project scope, not a ranking. All five are currently identical because no disorder-specific value is yet defensible.

## Three strongest defensible findings
1. **A documented negative/identifiability result:** across 68 disorder-parameter combinations, none had evidence strong enough to justify a specific value - so none was invented.
2. **A verified model property:** the recovery-vs-persistent tipping point is a genuine bistability of the equations (true no-input equilibrium, residual ~3.6e-15; boundary stable across solvers/tolerances) - a mathematical fact, not biology.
3. **A transparent, reproducible tool:** deterministic engine with fixed trajectory hashes, immutable saved experiments verified by checksum, and 911 passing automated tests (software validation, not biological validation).

## Three key limitations
1. **Uncalibrated and not validated:** parameters are exploratory placeholders; no comparison to biological data.
2. **No physical scale:** variables are normalized and time is simulation hours; no concentrations and no model-time-to-real-time mapping.
3. **No clinical content:** makes no diagnosis or prediction; disorder profiles are identical, so the names mark intended scope, not modeled disorders.

## Five likely judge questions + concise answers
1. **Does it model/diagnose psychiatric disorders?** No - generic input, normalized variables, identical profiles; no diagnosis, prediction, or disorder reproduction.
2. **Why are the graphs identical?** On purpose: I reviewed the evidence per parameter per disorder and none justified a different number, so I kept them equal rather than fake differences.
3. **Is the tipping point real or a bug?** A verified property of the equations (true equilibrium, stable across solvers), tested by 911 automated checks - but mathematical, not demonstrated biology.
4. **Why trust an uncalibrated model?** Trust it as a transparent, fully inspectable exploration tool and an honest evidence review - not as a predictor, which I never claim.
5. **Isn't "can't calibrate it" a failure?** No - it's a rigorous negative result that prevents false claims and names the exact missing measurement.

## Originality (1 sentence)
Distinctive at the project level: combining three cell types in one reward-circuit model plus a disciplined, reproducible evidence-and-identifiability review that refused to fabricate disorder values - not claimed as a field first (no priority search done).

## Why the profiles are identical (1 sentence)
Because no experimental evidence was strong enough to justify a disorder-specific parameter value, keeping them identical to the Reference is the honest choice, and any future evidence-based change would show up as a departure from this baseline.

# Why the five profiles remain identical (baseline rationale)

A durable, self-contained explanation of why NeuroAdapt's Reference and four disorder-inspired profiles currently carry identical parameter values, written so a future maintainer or judge can understand the decision without re-reading the whole research record. This is the scientific rationale behind Baseline NAB-1.

## The short version

We reviewed, parameter by parameter and disorder by disorder, whether experimental evidence justifies giving any disorder-inspired profile a numerical value different from the Reference. Across all 68 combinations, none did. Rather than invent differences to make graphs look distinct, we kept all four profiles equal to the Reference and documented exactly why and what would change it.

## Three things that must not be conflated

A disorder profile should differ from the Reference on a parameter only if all three hold. They are distinct, and evidence routinely satisfies the first without the others:

1. **A mechanism differs between diagnostic groups** — sometimes supported (e.g. MDD glutamate-transporter *expression* is reduced; MDD/SCZ/BD show elevated inflammation markers; SCZ/ADHD show dopamine differences).
2. **A specific NeuroAdapt parameter differs** — not established for any parameter. The measured quantities are expression levels, binding (TSPO), concentrations, or imaging/behavioral contrasts, which do not map to the model's rates, gains, sensing capacities, or (for dopamine) to any adjustable parameter at all.
3. **The magnitude of that parameter difference is estimable** — not possible for any cell, because of missing physical scales (Gref, the model-time mapping) and structural confounds.

No cell reaches level 2, so none reaches A/B, so none yields a number.

## Why the strongest-looking cases still fail

- **MDD V_G (class C, directional only):** glutamate-transporter mRNA is reduced (Choudary 2005, Blacker 2020) — a direction. But expression is not uptake kinetics, cortex is not striatum, V_G is confounded with capacity U (only the product V_G·U is observable), the resting level is uninformative because the calibration recomputes s_G, and MRS shows Glx *lower* while a V_G reduction would *raise* extracellular glutamate — a sign conflict. Direction at best, no magnitude.
- **Microglia/inflammation (D cells: BD k_Cy, MDD s_M, MDD k_X7, SCZ s_M, SCZ k_Cy):** in-vivo TSPO-PET often rises while postmortem microglia look homeostatic (non-activated) — genuinely contradictory. TSPO binding is not the model's sensing capacity (s_M) or feedback gain (k_Cy); a cytokine level cannot set a production/feedback rate (q_M, k_C are frozen; k_Cy and k_off are practically confounded).
- **Dopamine (SCZ presynaptic elevation; ADHD striatal DAT):** among the most robust disorder findings, but the model's dopamine coupling is frozen — there is **no adjustable parameter** these map to. Direction also flips with medication for ADHD DAT.
- **ADHD (all E):** no quantitative human glial measurement was found that maps to any adjustable parameter.

## Why identical is the honest choice, not a limitation to hide

- A chosen V_G/K_G would change the model's dynamics with no empirical basis, because the Reference calibration (s_G recomputed) keeps the resting state fixed for any V_G/K_G.
- Identical profiles are the correct control: the moment a defensible value exists, it will appear as a departure from this baseline, recorded with its evidence. Identical now means "no defensible numbers yet," not "these disorders are biologically the same."
- The contribution is the transparent, reproducible evidence-and-identifiability review and its honest negative result — stronger science than manufactured disorder differences.

## What would make a profile legitimately differ

The exact measurement program is recorded in the calibration decision report and the change-control policy. In brief: a striatal, astrocyte-specific glutamate-uptake curve across ≥2 concentrations in absolute units, plus the resting ambient glutamate (Gref) and a model-time mapping, would let V_G and K_G be placed jointly; functional (not expression) disorder-specific, subgroup/medication-resolved measurements would turn directions into magnitudes; CNS cytokine/reactivity *rate* measurements (with q_M/k_C unfrozen) would be needed for the inflammation parameters. Until then, the profiles stay identical.

# Classification consistency audit

Tests whether the C/D/E classifications follow the package's own protocol consistently across the four disorders, with focus on the two flagged upward changes (MDD s_M, MDD kappa1).

## The protocol's own definitions (from `calibration_research_protocol.md`)

- A measurement supports a parameter only if BOTH **process match** (the measured process is the one the parameter governs) AND **unit/scale compatibility** hold.
- **C — Directional only:** "a plausible direction, no defensible magnitude." Read with the mapping rule, a C requires directional evidence *about the quantity the parameter governs* — not merely a related biological signal.
- Explicitly forbidden: treating "a biological association as evidence for a numerical parameter change," and equating receptor/marker density with a gain, a level with a rate, etc.

The protocol therefore defines two tiers of "no": **E** (no adequate evidence *for this parameter*) and **D** (contradictory/context-dependent *for this parameter*). A signal that does not map to the parameter at all is E (or, if the mapping is attempted and the signal conflicts, D) — not C.

## The two disputed upgrades

### MDD s_M: E → C — NOT defensible as stated; should be D or E

- **Parameter meaning (verified in `algebra.py`):** `Mp = s_M * y12 * (1 − nu·Mr)`. s_M scales the microglial *sensing* of the P2Y12-type purinergic signal — a sensing-capacity gain upstream of reactivity.
- **Cited evidence:** TSPO-PET elevation in MDD (Enache 2019 ACC SMD 0.78; Schubert 2021 d=0.49). TSPO is a translocator-protein binding signal — an activation/abundance readout, expressed by astrocytes as well as microglia. It is **not** a sensing capacity.
- **The file's own reason** says: "TSPO ≠ sensing capacity; contradicted by postmortem." By the protocol, "≠ the parameter's quantity" is a **process mismatch (→ E)**, and "contradicted by postmortem" (Snijders 2021, Böttcher 2020: homeostatic, non-activated) is **contradictory (→ D)**. Either way, not C.
- **Internal inconsistency:** the *same* TSPO-vs-postmortem contradiction led the package to rate **SCZ s_M = D** and, for the transcript version, **BD s_M = E**. Identical logic should give MDD s_M = D (replicated TSPO up vs postmortem homeostatic is a genuine conflict), not C.
- **Recommendation:** reclassify MDD s_M to **D** (preferred — the contradiction is real and parallels SCZ s_M) or E. Not C.

### MDD kappa1: E → C — NOT defensible; should be E

- **Parameter meaning (verified in `algebra.py`):** `P1 = kappa1 · e1 · s_DA`. kappa1 is the **D1-pathway potentiation gain** in the E9 plasticity rule.
- **Cited evidence:** reduced striatal reward-feedback BOLD activation (Keren 2018) and reduced reward sensitivity in a behavioral RL model (Huys 2013).
- **Mapping failure:** a BOLD contrast and a behavioral reinforcement-learning "reward sensitivity" parameter are neither a D1 potentiation gain nor anything in model units. The file concedes this: "reduced reward response/sensitivity is directional but process-mismatched (not a gain)."
- **Decisive internal inconsistency:** the package rates **MDD eta1 = E** using the **same two sources** (Keren, Huys), with reason "reward imaging/behavior ≠ plasticity rate." eta1 and kappa1 are both E9 plasticity parameters driven by the identical evidence; rating one E and the other C is indefensible. Reward BOLD/RL does not distinguish a *rate* (eta1) from a *gain* (kappa1) — it maps to neither.
- **Recommendation:** reclassify MDD kappa1 to **E**, matching MDD eta1.

## Consistency check across all four disorders (same evidence type → same class?)

| Evidence type | BD | MDD | SCZ | ADHD | Consistent? |
|---|---|---|---|---|---|
| Microglial activation marker (TSPO/transcript) → s_M | E | **C** | D | E | **No** — MDD is the outlier; should be D (or E) |
| Reward BOLD / behavioral RL → plasticity (eta1/kappa1) | — | eta1=E, **kappa1=C** | — | — | **No** — same sources, split verdict; kappa1 should be E |
| Cytokine level → k_Cy | D (PET+postmortem) | E | D | E | Borderline but within range (BD/SCZ have in-vivo PET conflict → D; MDD level-only → E is defensible) |
| Transporter expression/function → V_G | E | C | D | E | Consistent (MDD = expression direction; SCZ = contradictory functional+expression; BD/ADHD = none) |
| DAT / dopamine → M_bias (no adjustable target) | — | — | E | E | Consistent (maps to frozen coupling) |

Two cells break consistency: **MDD s_M** and **MDD kappa1** — exactly the two flagged upgrades.

## Are any other classifications overly generous or under-justified?

- **MDD V_G = C:** defensible. Choudary 2005 (verified: abstract confirms SLC1A2/SLC1A3 down-regulation and an explicit "could elevate extracellular glutamate" inference) plus Blacker 2020 give a genuine *direction* on glutamate-transporter expression — the process the parameter governs (uptake), even if expression ≠ kinetics and the MRS sign conflicts. C (directional, no magnitude, process-adjacent) is reasonable; it is not a numeric candidate.
- **SCZ V_G = D, SCZ s_M = D, SCZ k_Cy = D, BD k_Cy = D, MDD k_X7 = D:** all rest on genuinely conflicting verified evidence (null-vs-down-vs-up; PET-vs-postmortem) that at least attempts to map to the parameter's process. D is defensible for these.
- **All ADHD = E:** defensible; the best ADHD biology (DAT) maps to no adjustable parameter and is itself medication-heterogeneous.
- No classification is *too harsh* (no cell that should be higher was suppressed).

## Verdict

The downward changes (BD s_M/eta1/kappa1 → E; SCZ s_M → D; MDD k_Cy → E) are well justified and improve consistency. **The two upward changes are not consistently justified.** MDD s_M should be **D** (or E) and MDD kappa1 should be **E**, to match how the same evidence types were treated for the other disorders and for MDD eta1. Correcting both would change the distribution to **C=1, D=6, E=61** (if s_M→D) or **C=1, D=5, E=62** (if s_M→E); either way, still **A=0, B=0, no numeric proposals** — the bottom line is unchanged.

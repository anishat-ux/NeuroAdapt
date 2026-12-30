# Five-profile comparison visual specification

Specification for FIG P1: how to present the five experimental profiles on the poster. The visual must show that the four disorder-inspired profiles currently share identical parameter values with the Reference, and make the reason clear — the evidence review did not justify any disorder-specific numerical difference. It must not make the four disorder-inspired profiles look biologically distinct, and must not use colors or imagery implying clinical differences.

Verified this stage: `profiles.PRIMARY_KEYS = ('reference','bd_inspired','mdd_inspired','scz_inspired','adhd_inspired')`; each disorder-inspired profile has **0 changed values** vs the Reference, M_bias = 0, not parameterized.

---

## 1. The five profiles (exact labels)

Use these display names consistently (see the consistency guide):

| Internal key | Poster label |
|---|---|
| reference | Reference (mathematical baseline) |
| bd_inspired | Bipolar-disorder-inspired |
| mdd_inspired | Major-depression-inspired |
| scz_inspired | Schizophrenia-inspired |
| adhd_inspired | ADHD-inspired |

Always append "-inspired" to the four disorder names on every appearance. Never label them simply "Bipolar," "Depression," etc.

## 2. Primary visual: the "identical by design" parameter panel

A compact table or aligned strip, NOT five differently colored bars (which would imply difference). Design:

```
Parameter set (17 adjustable)   | Reference | BD-insp. | MDD-insp. | SCZ-insp. | ADHD-insp.
--------------------------------|-----------|----------|-----------|-----------|-----------
V_G, K_G, ... (all 17)          |   base    |  = base  |  = base   |  = base   |  = base
M_bias                          |    0      |    0     |    0      |    0      |    0
--------------------------------------------------------------------------------------------
Changed values vs Reference     |    —      |    0     |    0      |    0      |    0
```

- Render the four "= base" / "0" cells in the **same neutral color** as the Reference column, so the eye reads them as identical.
- Add one prominent caption line (amber highlight allowed here): **"All five profiles currently use identical parameter values. This is intentional."**

## 3. Supporting element: the reason, stated plainly

Directly below the panel, a short explanatory block (≤ 60 words):

> "Across 68 disorder-parameter combinations (4 disorders × 17 parameters), none had evidence strong enough to justify a disorder-specific value (0 reached the top two evidence classes). Rather than invent differences, the profiles were kept equal to the Reference. Identical values mean 'no defensible numbers yet,' not 'these disorders are biologically the same.'"

(The 0-of-68 breakdown — A=0, B=0, C=1, D=6, E=61 in the corrected calibration baseline — is verified in the research record; the poster need only state "none reached the top two classes.")

## 4. How this pairs with the results figure (FIG R1)

FIG P1 (parameters) explains *why* FIG R1 (the 8-panel output comparison) shows perfectly overlapping curves. Place P1 so a judge reads it before or alongside R1. R1's caption should cross-reference: "Curves coincide because inputs are identical (see profile table) — not because the disorders are equivalent."

## 5. Color and imagery rules (anti-misleading)

- **One neutral color** for all five profiles in the parameter panel. Do NOT assign each disorder a distinct color here.
- No clinical imagery: no brain-scan pictures, no mood icons, no diagnostic symbols, no red-for-disease / green-for-healthy coding.
- If a legend distinguishes profiles anywhere (e.g. in the output comparison where lines overlap), use neutral line styles (solid/short-dash/long-dash/dotted/dash-dot) plus text labels, in a single hue or greyscale — so no profile looks "worse" or "diseased." Because the curves coincide, a single labeled note "all five overlap exactly" is clearer than five legend entries.
- Do not order the profiles by "severity" or imply a ranking; order them Reference first, then the four in a neutral fixed order (BD, MDD, SCZ, ADHD).

## 6. Required qualifications on/near the figure

- "Reference is a mathematical baseline, not a normal brain."
- "The four disorder-inspired profiles are hypothetical scope markers, currently identical to the Reference."
- "Identical outputs are expected and do not demonstrate biological equivalence."

## 7. What this visual must NOT do

- Must not show the four disorder profiles with different values, curves, colors, or severity ordering.
- Must not imply any profile reproduces, predicts, or diagnoses a disorder.
- Must not present the identical result as a disappointment; present it as the honest, documented outcome and the baseline any future evidence-based change would depart from.

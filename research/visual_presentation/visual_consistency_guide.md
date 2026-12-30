# Visual consistency and accessibility guide

Rules so every poster element, figure, caption, and handout uses the same names, notation, terminology, units, colors, and citation style — and so mathematical, hypothetical, and biological statements stay clearly distinguished. Accessibility requirements are included.

---

## 1. Profile names (use exactly these, everywhere)

| Internal key | Display name |
|---|---|
| reference | Reference (mathematical baseline) |
| bd_inspired | Bipolar-disorder-inspired |
| mdd_inspired | Major-depression-inspired |
| scz_inspired | Schizophrenia-inspired |
| adhd_inspired | ADHD-inspired |

- Always keep the "-inspired" suffix on the four disorder profiles. Never shorten to "Bipolar," "Depression," "Schizophrenia," "ADHD" alone.
- Fixed order where listed: Reference, then BD, MDD, SCZ, ADHD. No severity ordering.

## 2. Parameter and variable notation

- Use the engine's canonical symbols, upright (not italic) for multi-letter names: `V_G`, `K_G`, `G`, `Ca`, `U`, `Nu`, `Ad`, `Mr`, `Cy`, `W1`, `W2`, `S`, `R`, `D`, `M_bias`, `rho_A`.
- Subscripts rendered as subscripts (V_G, K_G) consistently in print.
- If the app's display aliases are used in a figure, add the canonical symbol in the caption once; do not mix alias and canonical for the same quantity within one figure.
- Keep the same symbol for the same quantity across poster, handout, and appendix.

## 3. Scientific terminology (one term per concept)

- "neuron–glia communication" (en dash), not "neuron/glia" or "neuroglial."
- "astrocyte," "microglia," "glutamate," "cytokine" — introduce each once in Background.
- "normalized variables (resting = 1)" — not "scaled" or "unitless" elsewhere.
- "simulation hours" / "model hours" — pick one ("simulation hours") and keep it.
- "persistent state" always paired with "mathematical" on first use and whenever ambiguity is possible.
- "exploratory placeholder" for parameter values — not "estimated" or "chosen value."
- "disorder-inspired profile" — not "disorder model" or "disorder condition."

## 4. Graph labels and units

- x-axis: "Simulation time (model hours)".
- y-axis: "Normalized value (resting = 1)".
- Never label an axis with a physical unit (µM, s, mg) — the model is uncalibrated.
- Panel titles match the app's: Dopamine response; D1-type activity; D2-type activity; Synaptic strengths W1 and W2; Astrocytic calcium and extracellular glutamate; Microglial reactivity and cytokines; Accumulated stress and repair reserve; Recovery trajectories.
- State "model output" vs "conceptual schematic" in every figure caption.

## 5. Colors

- Follow the palette in `poster_layout_specification.md` (teal structure accent, slate borders, amber only for the single most important honesty highlight).
- **Do not color-code the four disorder-inspired profiles distinctly** (implies difference). Use one neutral color for all five in the parameter panel.
- Where overlapping curves need distinguishing, use neutral line styles + text labels in one hue/greyscale, or a single "all five overlap exactly" note.
- No red-for-disease / green-for-healthy. No clinical color symbolism.

## 6. Legends

- Prefer text labels over color-only legends.
- Where curves coincide, a single note ("all five profiles overlap exactly") is clearer and more honest than five legend entries.
- Any legend uses the exact profile display names from §1.

## 7. Footnotes and qualifications

- A persistent honesty footnote appears in the References area: "The Reference is a mathematical baseline, not a normal brain; the four disorder-inspired profiles are hypothetical and currently identical to it; variables are normalized (resting = 1) and time is simulation hours; bistability and persistent states are verified model properties, not biology; the automated tests validate software, not biology."
- Figure qualifications are italic, directly under each figure, and never dropped for space.

## 8. Citation formatting

- One consistent style across poster and handout: Author(s) Year — short descriptor (e.g. "Thomas et al. 2009 — striatal glutamate clearance").
- A citation supports a mechanism's *form* or the evidence review — never a calibrated parameter value; the References honesty line must say so.
- Do not list any source as verified beyond the level actually checked (verified DOI/abstract vs recalled); keep per-source status available in the handout/appendix, not necessarily on the board.
- Suggested poster references (8–10): Arriza 1994; Thomas 2009; Dvorzhak 2019; Schlag 1998; Petr 2015; Choudary 2005; Enache 2019; O'Donovan 2024; Gurney 2015; Shen 2008.

## 9. Keeping three claim levels distinct (critical)

Give each its own consistent visual treatment so a judge never confuses them:

| Claim level | Example | Visual treatment |
|---|---|---|
| **Mathematical model property** (verified) | bistability; V_G/K_G joint identifiability; identical outputs | plain body text; "model property" / "verified in the model" wording |
| **Hypothetical / exploratory** | Explore V_G change; any biological reading | italic "hypothetical, uncalibrated" tag; un-named |
| **Established biology (background only)** | astrocytes clear glutamate | Background section only; "general neuroscience," not a project result |

Never let a mathematical result sit next to a biological word without its "model property / not biology" qualifier.

## 10. Accessibility

- **Contrast:** body text to background ≥ 7:1 where possible (WCAG AAA for normal text), never below 4.5:1. The near-black (#1A1A1A) on near-white (#F7F8FA) palette satisfies this; check any colored text against its background.
- **Do not rely on color alone:** every distinction also uses text labels, line style, or position (line styles for curves; labels for regions; "off" tags for inactive couplings in the architecture diagram).
- **Font size:** body ≥ 24 pt at 48×36 in; captions ≥ 22 pt; references ≥ 18 pt (per layout spec).
- **Color-vision safety:** avoid red/green as the only differentiator; the teal/slate/amber palette is distinguishable in common color-vision deficiencies, but still pair with labels.
- **Line and marker redundancy:** in any multi-series figure, vary line style and add direct labels, not just color.
- **Legibility:** sans-serif headings, generous line spacing (1.2–1.35×), left-aligned text, 45–75 characters per line.

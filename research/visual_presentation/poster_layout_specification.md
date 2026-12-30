# Poster layout specification

A complete layout for a professional three-column science-fair research poster for NeuroAdapt. Content comes from the finalized submission files; this document specifies only placement, hierarchy, sizing, color, type, and spacing. No new scientific claims.

Scientific qualifications that must survive layout (never cut for space): Reference = mathematical baseline (not a normal brain); the four disorder-inspired profiles are hypothetical and currently identical to the Reference; "persistent" = mathematical state (not a symptom); variables normalized (resting = 1), not concentrations; time = simulation hours (not real time); bistability = verified model property (not demonstrated biology); 911 tests validate software, not biology.

---

## 1. Board size and grid

- **Board:** standard 48 in × 36 in (landscape), single foam board or tri-fold. (A1/A0 metric equivalents work; keep the 4:3 landscape ratio.)
- **Margins:** 1.5 in on all outer edges.
- **Columns:** three equal columns inside the margins, ~14.3 in wide each, with 1 in gutters between.
- **Title band:** full width across the top, ~6 in tall, above the three columns.
- **Baseline grid:** align section tops across columns where possible; every box snaps to a 0.5 in grid.

## 2. Visual reading order

Left-to-right, top-to-bottom within each column. A judge reading only the left column and the top of the right column must still reach "why the graphs are identical."

1. Title band
2. Left column: Abstract → Research question → Background → Objective/Hypothesis
3. Center column: Methods → Model architecture (diagram) → Experimental design
4. Right column: Results (comparison figure) → Scientific interpretation → Limitations → Future research → References

Add a subtle numbered flow (1–4 small circled numerals at each column head, or a thin arrow from title into the left column) so the path is obvious from a few feet away.

## 3. Section placement map

```
+==================================================================================+
|  TITLE (full width, 6 in)                                                        |
|  NeuroAdapt: an exploratory neuron–astrocyte–microglia model of a reward         |
|  circuit — and an honest test of what its parameters can support                 |
|  [subtitle] Interactive mathematical model & evidence review · [Name] · [School] |
+===================+==============================+===============================+
| LEFT (col 1)      | CENTER (col 2)               | RIGHT (col 3)                 |
|                   |                              |                               |
| Abstract          | Methods                      | Results                       |
|  (~110 words)     |  (~90 words + flow strip)    |  [FIG R1: 8-panel comparison] |
|                   |                              |  (~120 words incl. 3 findings)|
| Research question | Model architecture           |                               |
|  (~40 words +     |  [FIG A1: wiring diagram]    | Scientific interpretation     |
|   recover/stuck   |  (~70 words)                 |  [can / cannot box]           |
|   mini-sketch)    |                              |  (~90 words)                  |
|                   | Experimental design          |                               |
| Background        |  (~80 words +                | Limitations                   |
|  [FIG B1: synapse |   [FIG M1: methods flow])    |  (bulleted, ~90 words)        |
|   + glia cartoon] |                              |                               |
|  (~90 words)      |  [FIG P1: five-profile       | Future research               |
|                   |   identical-values panel]    |  (~70 words)                  |
| Objective /       |                              |                               |
| Hypothesis        |                              | References (8–10, small)      |
|  (~60 words)      |                              |  + honesty footnote           |
+===================+==============================+===============================+
```

Figure IDs map to the other specs: **A1** = `model_architecture_diagram_specification.md`; **P1** = `five_profile_visual_specification.md`; **R1** and the Explore overlay = `results_visualization_specification.md`; **B1/M1** = schematics you draw (synapse/glia cartoon, methods flow).

Place the Explore altered-vs-Reference overlay (**FIG R2**) either beneath R1 in the right column if space allows, or as a handout figure; R1 (the five-profile comparison) has priority on the board.

## 4. Heading hierarchy

| Level | Use | Case | Weight |
|---|---|---|---|
| H0 | Poster title | Sentence case | Bold |
| H0-sub | Subtitle / author line | Sentence case | Regular |
| H1 | Section headings (Abstract, Methods, Results, …) | Sentence case | Bold, colored accent bar |
| H2 | Sub-labels (e.g. "Can show / Cannot show", finding numbers) | Sentence case | Semibold |
| Body | Paragraphs and bullets | Sentence case | Regular |
| Caption | Figure captions + qualifications | Sentence case | Italic, smaller |
| Footnote | References, honesty footnote | Sentence case | Regular, smallest |

Give each H1 a thin colored accent bar (see palette) to the left of or under the heading; keep it identical for every section.

## 5. Recommended text sizes (readability from ~6 ft)

Minimum body text on a science-fair poster should be readable at arm's length and ideally from a few feet; use these point sizes at 48×36 in:

| Element | Size | Notes |
|---|---|---|
| H0 title | 90–110 pt | Readable across the room |
| H0 subtitle/author | 36–44 pt | |
| H1 section headings | 48–54 pt | |
| H2 sub-labels | 32–36 pt | |
| Body text | 28–32 pt | Never below 24 pt |
| Figure captions | 22–24 pt | |
| References/footnotes | 18–20 pt | Smallest allowed |

Line length: aim for 45–75 characters per line within a column. Line spacing 1.2–1.35×.

## 6. Approximate word limits per section

Keep the board sparse; detail lives in the handout and technical appendix.

| Section | Target words |
|---|---|
| Abstract | 100–120 (trim the 150-word abstract) |
| Research question | ≤ 40 |
| Background | ≤ 90 |
| Objective/Hypothesis | ≤ 60 |
| Methods | ≤ 90 |
| Model architecture | ≤ 70 (diagram carries the load) |
| Experimental design | ≤ 80 |
| Results | ≤ 120 (figure + 3 findings as short bullets) |
| Scientific interpretation | ≤ 90 (can/cannot box) |
| Limitations | ≤ 90 (bullets) |
| Future research | ≤ 70 |
| References | 8–10 entries + 1-line honesty footnote |

Total body text target: roughly 900–1,000 words across the board.

## 7. Figure placement

- **R1 (five-profile 8-panel comparison):** top of the right column, the single largest figure (~13 in wide). It is the centerpiece; the identical overlays are the point.
- **A1 (architecture wiring diagram):** center column, directly under Methods; ~13 in wide, tall enough to label all 12 variables.
- **P1 (five-profile identical-values strip):** lower center column; compact, shows the five names all mapping to one value set.
- **B1 (synapse/glia cartoon):** left column under Background; conceptual, clearly captioned "schematic, not model output."
- **M1 (methods flow):** small horizontal strip inside Methods.
- **R2 (Explore overlay):** under R1 if space; otherwise the judge handout.
- Every figure sits in a bordered card with its caption and qualification directly beneath it. Leave ≥ 0.5 in padding inside each card.

## 8. Color palette

Restrained, professional, high-contrast. Color is decorative/organizational only — never the sole carrier of meaning (see accessibility in the consistency guide).

| Role | Color | Hex |
|---|---|---|
| Background | near-white / very light grey | #F7F8FA |
| Primary text | near-black | #1A1A1A |
| Section accent (headings, bars) | deep teal | #0E6B6B |
| Secondary accent (cards, rules) | slate blue-grey | #3E5C76 |
| Caption/qualification text | medium grey | #555555 |
| Highlight (sparingly, e.g. "identical by design") | warm amber | #C77D0A |

Rules: one accent (teal) for structure, one secondary (slate) for borders, amber only for the single most important honesty highlight. No red/green pairing for meaning. Do not tint the four disorder-inspired profiles with distinct "clinical" colors (see the five-profile and consistency specs).

## 9. Typography

- **Headings:** a clean humanist sans-serif (e.g. Source Sans, Lato, or Calibri), bold.
- **Body:** the same family, regular/light, for a unified look; or a highly legible serif (e.g. Source Serif) for body if contrast with sans headings is wanted. Pick one pairing and keep it everywhere.
- **Math/parameter notation:** a consistent upright style for multi-letter names (V_G, K_G, W1, W2, Mr, Cy) matching the app's convention; subscripts as subscripts. Do not italicize multi-letter model names.
- No more than two type families on the board. Avoid decorative or condensed display fonts.

## 10. Spacing and alignment

- Left-align all body text and headings (no centered paragraphs; center only the title band).
- Equal vertical rhythm: consistent space above each H1 (≥ 0.75 in) and below (≥ 0.3 in).
- Align figure cards to the column grid; keep figure widths consistent within a column.
- White space is a feature: leave generous breathing room; do not fill every inch.
- Keep the Limitations box visually equal in prominence to Results — do not shrink or tuck it away.

## 11. Looks-like-research (not a worksheet) checklist

- One title band, one accent color, one type pairing, consistent card style.
- Figures captioned and qualified uniformly.
- No clip-art borders, no gradients, no drop shadows beyond a subtle card edge, no rainbow text.
- Numbered reading flow and aligned grid.
- Dense enough to show real work, sparse enough to read from several feet.

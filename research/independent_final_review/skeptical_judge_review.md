# Skeptical judge review

From the perspective of a judge trained in neuroscience, computational biology, and scientific methodology. The ten hardest questions, an assessment of the current answers, and improved answers where needed.

## The ten hardest questions

### 1. "You built a model of four disorders but gave them identical parameters. Isn't the disorder framing then just marketing?"
Current Q&A: strong ("workflow proof + honest baseline + method"). Add directness: "It would be marketing if we named them disordered and then faked differences. We did the opposite - we kept them identical because the evidence did not justify differences, and we say so on screen. The disorder names mark where future evidence would go, not where we claim to be now."

### 2. "How did you decide these four disorders specifically?"
Current Q&A: **weakest answer** - claims they are "most discussed in the literature we reviewed", which no research document supports. Improved honest answer: "They were the scope we set for the project at the start, chosen because altered glutamate and immune signaling are frequently *proposed* in them. We did not run a ranking of which disorders are 'most studied'; we then tested, parameter by parameter, whether evidence supported modeling any of them - and it did not yet." (Mandatory reword; see corrections M1.)

### 3. "Your equations have specific functional forms. How do you know those forms are right and not just convenient?"
Current Q&A: good (forms standard, numbers exploratory). Strengthen: "The forms are the standard textbook ones - saturable transporter uptake, first-order clearance, a three-factor plasticity rule - each mapped to a line of code and a literature note. We don't claim the forms are uniquely correct; we claim they are conventional and transparent, and we treat every numerical value as unverified."

### 4. "Your evidence registry citations - were those papers actually read and verified?"
Not currently asked. The registry is entirely `recalled_unverified`; later stages verified DOIs and read abstracts (a few full texts). Honest answer: "The original registry citations were recalled and unverified; in later stages we verified DOIs through a public database and read abstracts, and a handful of full texts, recording the exact verification level per source. We never present a DOI as proof of a finding." (Add to Q&A; see corrections C1/missing-Q.)

### 5. "A persistent state looks like a disease outcome. Why isn't it?"
Current Q&A: correct (second stable equilibrium, not symptoms). Keep; optionally add that it is a verified no-input equilibrium of the equations (max|f|~3.6e-15), which is concrete and credible.

### 6. "Your variables are normalized and your time is 'model hours'. Then what does any graph actually mean quantitatively?"
Current docs cover this in the units note. Improved spoken answer: "Quantitatively, the graphs are relative: a value of 1.2 means 20% above that variable's own resting level, and the time axis orders events but is not a real clock. That is enough to compare conditions and see transitions; it is not enough to state a concentration or a real duration, and we don't."

### 7. "You claim V_G and K_G can't be separately calibrated. Isn't that just a data problem you could fix with more data?"
Current docs: partly. Sharper answer: "It's partly structural, not just missing data. The model's own calibration holds resting glutamate at 1 for any V_G and K_G, so a resting measurement is uninformative, and a single clearance curve constrains only a combination of them. Separating them needs a concentration-response curve spanning the saturation knee, plus a physical concentration scale and a time mapping - specific, nameable requirements."

### 8. "Astrocytic calcium is in your model but has no effect. Why include a variable that does nothing?"
Not currently asked. Honest answer: "Calcium is included because it is central to astrocyte biology and to future versions, but the coupling that would let it influence the circuit (rho_A) is switched off in the frozen configuration, so right now it is a readout, not a driver. We label it observational rather than quietly letting it do nothing." (Add to Q&A; missing-Q.)

### 9. "What would falsify your model, or is it unfalsifiable?"
Not currently asked - a methodology judge will. Answer: "As a biological claim it is not yet testable, because it is uncalibrated - which is exactly why we make no biological claims. As a mathematical object it is fully falsifiable and tested: 911 automated tests check its invariants, and its behavior (bistability, boundaries, identifiability) is reproducible. The biological step would become falsifiable once the glutamate-uptake calibration is done; we specify that experiment." (Add to Q&A; missing-Q.)

### 10. "What is genuinely new here versus a standard ODE model with a UI?"
Honest answer: "The equations use standard forms and standard techniques. What's distinctive is the integration of neuron, astrocyte, and microglia in one reward-circuit model, and - more importantly - the disciplined, reproducible evidence-and-identifiability review that concluded we cannot yet justify disorder-specific values and refused to fake them. The contribution is rigor and honesty, plus a working, reproducible tool, not a new equation." (Matches the originality assessment; avoid the word 'novel'.)

## Weakest current answers
- Q2 (disorder selection) - unsupported; mandatory reword.
- Q3/Q7 - correct but could be sharper (optional).

## Answers that sound more confident than the evidence
- The disorder-selection answer (Q2). No other answer overstates.

## Important questions missing from the existing Q&A
- Registry verification (Q4), calcium-does-nothing (Q8), falsifiability (Q9). Recommended additions; none is mandatory for the demo, but Q4 and Q9 are likely from a methodology-literate judge.

## Explanations too difficult for a general audience
- The s_G-compensation / joint-identifiability argument (Q7) is correct but dense. For a general audience, lead with the plain version: "the model is built so the resting glutamate level is always the same, so measuring it tells you nothing about these two knobs - you'd need to measure how uptake changes across several glutamate levels." Keep the technical version for a specialist judge.

## Overall
The existing Q&A is honest and mostly strong. One answer (disorder selection) is unsupported and should be reworded; three worthwhile additions (registry verification, observational calcium, falsifiability) would pre-empt a methodology judge. None of this blocks the demonstration.

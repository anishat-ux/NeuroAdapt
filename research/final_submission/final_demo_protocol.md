# Final demonstration protocol

One reliable demonstration sequence for the actual judging environment, verified against the running app (9 pages; the comparison shows 8 panels; "Run all five" auto-confirms and offers the comparison; the Explore page overlays a hypothetical altered condition on the Reference; Custom Brain starts from the Reference). Page titles below are the app's exact navigation labels.

**Rule for every fallback: if something fails, explain what the app does and why; never substitute an invented result.**

---

## Pre-demo setup

1. Launch locally from the project root:
   `.venv/bin/streamlit run app/streamlit_app.py`
2. Confirm the browser opens on the **Home** page titled "NeuroAdapt (exploratory model)".
3. Pre-warm: on **Saved Experiments & Comparison**, run all five once before judging so panels are cached and render quickly.
4. Have the one-page reference sheet and judge handout on the table. Keep the research folders available but not open.
5. Decide your Explore demo value in advance: lower **V_G** (astrocyte glutamate clearance) by one step — a value known to stay stable.

## 1. Application startup / introduction

- **Do:** show the **Home** page.
- **Say:** "This is NeuroAdapt, an interactive model of a small reward circuit with neurons, astrocytes, and microglia. It's an exploration and teaching tool — not a diagnostic or validated model."
- **Do not claim:** that it is clinically validated or represents a real patient.

## 2. Reference explanation

- **Do:** open **Saved Experiments & Comparison** (Profiles & runs view) and select the **Reference** profile; note the locked sliders at frozen defaults.
- **Say:** "The Reference is a fixed, self-consistent mathematical baseline. It is not a claim that this is a biologically normal human brain."
- **Do not claim:** Reference = healthy brain.

## 3. Five-experiment run

- **Do:** press **"Run all five primary profiles (A-secondary)"**.
- **Judge sees:** a short spinner, a "Saved 5 primary experiments" confirmation, then a **"Compare all five experiments"** button.
- **Do:** click **"Compare all five experiments"**.
- **Say:** "Each profile runs as an independent, saved, timestamped experiment, using the saved profile values."
- **Do not claim:** that running them proves anything biological.

## 4. Comparison interpretation

- **Do:** let the **eight panels** render; scroll to the numeric table.
- **Say:** "Eight panels plus a numbers table. Axes are normalized — multiples of each variable's resting level, not concentrations — and time is simulation hours, not real time. Every curve lies on top of the others, on purpose: I reviewed the evidence for 68 disorder-parameter combinations and none justified a different number, so I kept them identical rather than invent differences."
- **Do not claim:** identical means the disorders are biologically the same; or that a plotted value is a concentration or a real duration.

## 5. Explore-page demonstration

- **Do:** open **Explore the Model**; show the stimulation controls and the optional "hypothetical altered condition" with the grey-dashed Reference overlay.
- **Say:** "Explore lets me change one setting and compare a hypothetical, un-named altered condition against the Reference, live. This is deliberately separate from the named disorder profiles."
- **Do not claim:** that an Explore change is a disorder.

## 6. Hypothetical parameter alteration

- **Do:** choose "Hypothetical altered condition", lower **V_G** one step, press **Run simulation**.
- **Judge sees:** the altered curve overlaid on the grey-dashed Reference; glutamate rises; near the boundary the circuit can flip to persistent.
- **Say:** "Slowing glutamate clearance raises glutamate, and near a sharp tipping point the circuit can switch from recovering to staying stuck — a verified property of the equations, not a disorder and not a real biological effect."
- **Do not claim:** that this reproduces a disorder or a biological effect.

## 7. Custom Brain workflow

- **Do:** on **Saved Experiments & Comparison**, select "Custom Brain (starts from the Reference)"; adjust one slider; "Save as new".
- **Say:** "A researcher can build and save their own exploratory configuration from the Reference, clearly labeled as exploratory. Diagnosis words are refused as names."
- **Do not claim:** a Custom Brain is validated or disorder-specific.

## 8. Closing explanation

- **Say:** "What it can show: how this circuit responds to repeated stimulation, where its tipping points are, and which parameters are influential or confounded. What it cannot show: real-brain behavior, concentrations, real time, diagnoses, or disorder-specific biology — because the numbers are exploratory and uncalibrated. The contribution is a transparent, reproducible tool and an honest evidence review, including knowing when to say 'not yet.'"

---

## Fallback plans

**Slow graph rendering.**
Wait the few seconds for Plotly to draw the 8 panels; narrate the "why identical" evidence point meanwhile so there is no dead air. Pre-warming in setup prevents most delay. Do not describe curves before they render.

**Application loading failure.**
Fall back to the prepared screenshots on the poster/handout and narrate from the one-pager. State plainly: "The live app isn't loading right now; here is the same output captured from my own run." Do not describe behavior you cannot show and never invent numbers.

**A failed experiment (e.g. an extreme slider value).**
The app rejects it with a clear "no stable baseline" message and stores it as "failed" without affecting other records. Say: "That configuration has no stable baseline, so the app refuses it — there's no data-loss path," then pick a known-valid value and rerun.

**An empty results page.**
If no experiments are present, go to Saved Experiments and run the five profiles (or a single Reference run) to populate it; the empty state does not crash. Explain that storage is write-once, so nothing was lost.

**A judge asks for something the model cannot establish** (a diagnosis, a real concentration, a real-time duration, a biological prediction).
Answer honestly: "The model can't establish that — it's uncalibrated, with normalized variables and no real-time mapping, so it makes no biological or clinical claim. Here's the experiment that would be needed first: a striatal astrocyte-specific glutamate-uptake curve to put the key parameters on a real scale." Do not improvise a biological claim.

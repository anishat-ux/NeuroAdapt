# Live demonstration speaking guide

Follows the actual verified application workflow. For each step: what the presenter does, what the judge sees, what to say, the justified conclusion, and what must NOT be concluded. Verified against the running app (9 pages, 8 comparison panels, auto-jump after Run-all, Explore overlay, Custom Brain path).

## 1. Introduce the application
- **Do:** open the Home page.
- **Judge sees:** the title "NeuroAdapt (exploratory model)" and an intro plus a status warning.
- **Say:** "This is an interactive model of a small reward circuit with neurons, astrocytes, and microglia. It's an exploration and teaching tool, not a diagnostic or validated model."
- **Justified:** it is a working, documented simulation.
- **Do not conclude:** that it is clinically validated or represents a real patient.

## 2. Explain the Reference baseline
- **Do:** go to Saved Experiments, select the Reference profile.
- **Judge sees:** the Reference with locked sliders at frozen defaults.
- **Say:** "The Reference is the fixed mathematical baseline - a self-consistent starting point. It is not a claim that this is a biologically normal human brain."
- **Justified:** it is the comparison baseline.
- **Do not conclude:** that the Reference equals a healthy brain.

## 3. Run all five experiments
- **Do:** press "Run all five primary profiles (A-secondary)".
- **Judge sees:** a short spinner, a "Saved 5 primary experiments" confirmation, then the app jumps to the comparison.
- **Say:** "Each profile runs as an independent, saved, timestamped experiment. The app takes me straight to the five-condition comparison."
- **Justified:** the workflow runs and saves five independent records reproducibly.
- **Do not conclude:** that running them proves anything biological.

## 4. Explain the comparison graphs and metric table
- **Do:** let the eight panels render; scroll to the table.
- **Judge sees:** eight overlay panels (dopamine; D1; D2; synaptic W1/W2; astrocytic calcium and glutamate; microglia and cytokines; stress and reserve; recovery) and a numeric comparison table.
- **Say:** "Eight panels plus a numbers table. The axes are normalized - multiples of each variable's resting level, not concentrations - and time is simulation hours, not real time."
- **Justified:** the graphs show the model's computed dynamics for each saved run.
- **Do not conclude:** that a plotted value is a physical concentration or a real duration.

## 5. Explain why the profiles currently have identical values
- **Do:** point to the overlapping curves and the on-screen "not yet parameterized" note.
- **Judge sees:** all curves coincide; an explicit note that identical outputs are expected and do not show biological equivalence.
- **Say:** "They're identical on purpose. I reviewed the evidence for every parameter and every disorder - 68 combinations - and none justified a different number, so I did not invent one."
- **Justified:** the identical result reflects identical inputs and an honest evidence review.
- **Do not conclude:** that the four disorders are biologically the same, or that no biological differences exist in reality - only that no defensible model number exists yet.

## 6. Demonstrate the Explore page
- **Do:** open Explore the Model.
- **Judge sees:** controls for stimulation and an optional "hypothetical altered condition", with a grey-dashed Reference overlay.
- **Say:** "Explore lets me change one setting and compare a hypothetical altered condition against the Reference, live."
- **Justified:** it is a single-parameter what-if tool.
- **Do not conclude:** that an altered condition here is a disorder.

## 7. Demonstrate a hypothetical parameter alteration
- **Do:** choose "Hypothetical altered condition", lower V_G (astrocyte glutamate clearance) one step, press Run simulation.
- **Judge sees:** the altered curve overlaid on the grey-dashed Reference; glutamate rises; near the boundary the run can flip to persistent.
- **Say:** "Slowing glutamate clearance raises glutamate, and near a sharp tipping point the circuit can switch from recovering to staying stuck - a verified property of the equations."
- **Justified:** a mechanism change alters the model's behavior in a reproducible way.
- **Do not conclude:** that this reproduces a disorder or a real biological effect; it is an uncalibrated model behavior.

## 8. Explain Explore vs a named disorder-inspired profile
- **Do:** contrast this un-named Explore change with the named profiles from step 3.
- **Say:** "This exploration is an un-named hypothetical. It is deliberately separate from the disorder-inspired profiles - I never move a named disorder's sliders live and call the result 'the BD condition.' The named profiles only change when evidence supports it, and right now they don't."
- **Justified:** the tool cleanly separates exploration from disorder claims.
- **Do not conclude:** that an Explore tweak is a disorder model.

## 9. Show the Custom Brain workflow
- **Do:** on Saved Experiments, select "Custom Brain (new, starts from the Reference)"; adjust a slider; "Save as new".
- **Judge sees:** a researcher-defined configuration starting from the Reference, saved under a name (diagnosis words are refused).
- **Say:** "A researcher can build and save their own exploratory configuration from the Reference, clearly labeled as exploratory."
- **Justified:** the app supports user-defined, labeled exploration with independent saving.
- **Do not conclude:** that a Custom Brain is a validated or disorder-specific model.

## 10. Explain what the simulation can and cannot establish
- **Say:** "What it can show: how this circuit, with these equations, responds to repeated stimulation; where it has tipping points; and which parameters are influential or confounded. What it cannot show: real-brain behavior, concentrations, real time, diagnoses, or disorder-specific biology - because the numbers are exploratory and uncalibrated."
- **Justified:** model behavior, methodology, and an honest map of the unknowns.
- **Do not conclude:** any clinical, predictive, or validated-biology claim.

## General reminders
- A numerical difference on a graph is a model difference, not a demonstrated biological effect.
- Let the 8 panels finish drawing (~8 s) before narrating them.
- If a run ever fails (e.g. an extreme slider value), it is rejected with a clear message and stored as "failed"; other experiments are unaffected - say so and pick a valid value.

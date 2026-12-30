# Complete demonstration guide

A repeatable, judge-facing walkthrough. Every step below was validated against the running application (Playwright, headless, temporary store). No model, parameter, profile, or UI change was made for this guide.

## Recommended order (and why)

The order moves from "what and why" to "see it work" to "explore", so a judge understands the science before seeing numbers and never has to guess what a graph means.

| # | Step | Page | Purpose |
|---|---|---|---|
| 1 | Introduce NeuroAdapt and the question | Home / About | set the scientific purpose before any graph |
| 2 | Explain neuron-astrocyte-microglia interaction | Model Modules / Model Architecture | show the circuit and what each cell does |
| 3 | Introduce the Reference configuration | Home demo / Saved Experiments (Reference profile) | establish the mathematical baseline |
| 4 | Explain the four disorder-inspired configurations and why they match Reference | Saved Experiments (profile selector) | the honesty centerpiece: no defensible disorder numbers yet |
| 5 | Show how one experiment is configured and run | Saved Experiments (select a profile, section 5) | the run mechanics |
| 6 | Run all five primary experiments | Saved Experiments -> "Run all five primary profiles" | the core workflow |
| 7 | Navigate to the comparison graphs | auto-jumps to "Compare all five experiments" | the five-condition comparison (8 panels + table) |
| 8 | Explain what the graphs do and do not show | comparison view notes | interpretation and limits |
| 9 | Demonstrate Custom Brain | Explore the Model (or Saved Experiments -> Custom Brain) | researcher-defined exploration |
| 10 | Show how a parameter change alters emergent behavior | Explore the Model: altered vs Reference overlay | e.g. lower V_G -> glutamate rises, can flip to persistent |
| 11 | Explain save / retrieve / compare | Saved Experiments (table, export, views) | reproducibility and independence |

## Step-by-step

**1. Introduce (Home / About).** "NeuroAdapt is an interactive model of a small reward-circuit with neurons, astrocytes, and microglia. The question: does altered neuron-glia communication change how vulnerable the circuit is to repeated stimulation? It is an exploration tool, not a diagnostic or validated model."

**2. The circuit (Model Modules / Model Architecture).** Point to the 12-state circuit; name the three cell types and the signals (glutamate, calcium, nucleotides/adenosine, cytokines) and the two neuron pools (D1, D2). Use `scientific_explanation_reference.md` wording.

**3. Reference (Saved Experiments, Reference profile selected).** "This is the frozen mathematical baseline. Its sliders are locked; they show the frozen defaults. It is a reference point, not a verified healthy brain."

**4. The four disorder configurations (profile selector).** Switch the profile selector through BD/MDD/SCZ/ADHD. "Each is a hypothetical configuration. They currently hold the **same** values as the Reference, because across a full evidence review no disorder-specific number was defensible. We chose not to invent differences. Identical does not mean the disorders are biologically the same - it means we have not found defensible numbers yet."

**5. Configure and run one (section 5).** With a profile selected, show section 5: "A run snapshots the parameters and protocol, runs the frozen engine, and saves an independent record." Optionally press "Run this profile and save".

**6. Run all five.** Press **"Run all five primary profiles (A-secondary)"**. Validated: five experiments save in ~4 s, and the app **jumps to the comparison** automatically.

**7. Comparison graphs.** The comparison view shows 8 overlay panels (dopamine, D1, D2, synaptic W1/W2, astrocytic Ca and glutamate, microglia and cytokines, stress and reserve, recovery) plus a numerical metric table. Validated: 8 graphs + table render.

**8. What the graphs show / cannot establish.** Read the on-screen note: model time is simulation hours; variables are normalized multiples of baseline, not concentrations; the baseline is not a clinically normal brain; a persistent state is mathematical, not a symptom prediction; identical curves reflect identical parameters, not biological equivalence. All five curves coincide now (identical configs), which the app states explicitly.

**9. Custom Brain.** On Explore the Model (or Saved Experiments -> "Custom Brain (new, starts from the Reference)"), show that a researcher can define their own configuration from the Reference and label it.

**10. Parameter change -> emergent behavior.** On Explore, choose "Hypothetical altered condition", lower V_G one step, press **Run simulation**. The altered curve overlays the grey-dashed Reference; glutamate rises, and near the boundary the run can flip from recovered to persistent. Say clearly: "this is an exploratory, uncalibrated change showing model behavior, not a disorder."

**11. Save / retrieve / compare.** Back on Saved Experiments: the table lists every saved experiment (newest first), they survive restart, each is independent (editing a profile never changes a saved run), a rerun creates a new record (never overwrites), and the export button produces a ZIP. The "Compare all five experiments" view/button reopens the comparison.

## Timing

Home interactive ~1-4 s; page navigation ~0.2 s; a single simulation ~0.8 s; five-run batch ~4 s; first render of an 8-panel view ~8 s. Budget a few seconds of silence while the 8 panels draw.

## The single honesty message to repeat

"We did the hard scientific work and found that the evidence does not yet justify different numbers for the four disorders, so we kept them identical rather than fake differences. The tool shows how the circuit *would* behave if a mechanism changed, and exactly what measurement we would need to make a disorder-specific claim."

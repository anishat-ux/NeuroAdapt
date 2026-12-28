"""Tutorial & Guide (Phase 4): an interactive educational guide for a high-school science-fair audience.

Content is generated from the verified parameter guide (`app.core.param_guide`) and the circuit mapping
(`app.core.circuit`), so it cannot describe pathways or parameters that are not in the implementation.
"""
import streamlit as st

from app.core import circuit as K
from app.core import engine_bridge as eb
from app.core import mathtext as MT
from app.core import param_guide as PG
from app.core import variables as V
from app.core import wording as W
from app.ui import param_ui as PU
from app.ui import theme as T

st.title("Tutorial & Guide")
T.caption("A plain-language walkthrough of what NeuroAdapt is, how to use it, and how to read its results. "
           "Written for a science-fair audience; nothing here changes the model.")

sections = [
    "A · What is NeuroAdapt?",
    "B · The neural circuit",
    "C · How to use the simulator",
    "D · Parameter dictionary",
    "E · Understanding the graphs",
    "F · Experiment Mode",
    "G · Scientific limitations",
    "H · Model modules",
]
choice = st.radio("Jump to", sections, horizontal=True, label_visibility="collapsed", key="tut_section")

# ----------------------------------------------------------------------------- A
if choice == sections[0]:
    T.section("A · What is NeuroAdapt?")
    T.md(
        "NeuroAdapt is an exploratory mathematical model of neuron–glia communication. It represents a small "
        "reward-circuit module with three cell types (neurons, astrocytes, microglia) and the chemical signals between "
        "them, written as a system of differential equations.\n\n"
        "**The scientific question it explores:** when the circuit is given a *repeated dopamine-elevating stimulation*, "
        "how do the signals and synapses respond, and does the circuit return to baseline afterward or settle into a "
        "lasting altered ('persistent') state?\n\n"
        "**What it represents:** the *directions* and *relationships* between signals that are reported in the "
        "neuroscience literature, assembled into one closed loop. **What it does not do:** it does not use calibrated "
        "biological numbers, does not simulate a specific drug or patient, and does not diagnose anything."
    )
    T.warning(W.MODEL_STATUS)
    T.info("The **Reference condition** is the model's baseline (all settings at their frozen defaults). "
            "A **hypothetical altered condition** changes one or more settings to ask a 'what if' question. " + W.REFERENCE)

# ----------------------------------------------------------------------------- B
elif choice == sections[1]:
    T.section("B · Understanding the neural circuit")
    T.md(
        "The simulator draws a **schematic** of the modeled circuit. It shows conceptual cell populations and the "
        "signaling links that actually exist in the equations, not a literal anatomical picture.")
    T.subheader("Cell types and signals in the model")
    T.md(
        "- **Neurons (two populations, D1-type and D2-type).** Striatal projection neurons whose activity (N1, N2) "
        "responds to cortical input and dopamine. Their cortical synapse strengths (W1, W2) change with use.\n"
        "- **Astrocytes.** Glial cells that clear extracellular **glutamate** ([[G]]) through an uptake capacity (U), and "
        "whose **calcium** (Ca) responds to dopamine and glutamate.\n"
        "- **Microglia.** Immune cells that **sense** extracellular nucleotides (a surveillance state) and can become "
        "**reactive** (Mr), producing **cytokines** (Cy).\n"
        "- **Dopamine signaling (D).** The stimulation input; it raises the dopamine signal, which gates neuronal "
        "activity and synaptic plasticity.\n"
        "- **Glutamate signaling ([[G]]).** Released with cortical drive, cleared by astrocytes; excess glutamate "
        "contributes to accumulated stress.\n"
        "- **Neuroimmune / purinergic signaling (Nu, Ad).** Activity and stress release **nucleotides** (Nu), which are "
        "converted to **adenosine** (Ad) and sensed by microglia; adenosine feeds back onto neurons (A1) and the D2 "
        "pathway (A2A)."
    )
    T.md("The relationships represented form a closed loop: dopamine and cortical input drive neuronal activity $\\rightarrow$ "
                "activity and stress release nucleotides $\\rightarrow$ nucleotides are sensed by microglia and converted to "
                "adenosine $\\rightarrow$ microglial reactivity and cytokines rise $\\rightarrow$ cytokines and glutamate feed accumulated stress "
                "$\\rightarrow$ stress is repaired in proportion to a repair reserve. Synapse strengths change through a "
                "dopamine-gated plasticity rule.")
    with st.container(border=True):
        T.subheader("Circuit legend")
        T.caption("Same colours as the schematic.")
        fam = T.FAMILY_COLORS
        legend = [("Dopamine input (D)", "dopamine"), ("D1-type neuron / synapse W1", "d1"),
                  ("D2-type neuron / synapse W2", "d2"), ("Glutamate ([[G]]) & uptake (U)", "glutamate"),
                  ("Astrocytic calcium (Ca) — observational", "calcium"), ("Nucleotides (Nu) & microglial links", "nucleotide"),
                  ("Adenosine (Ad) & A1 links", "adenosine"), ("Microglia: sensing & reactivity (Mr)", "microglia"),
                  ("Cytokines (Cy)", "cytokine"), ("Accumulated stress (S)", "stress"), ("Repair reserve (R)", "reserve")]
        for name, key in legend:
            T.md(
                f'<span style="display:inline-block;width:12px;height:12px;border-radius:3px;'
                f'background:{fam.get(key, "#888")};margin-right:8px;vertical-align:-1px"></span>{name}',
                unsafe_allow_html=True)
    T.caption("Astrocytic calcium is marked *observational*: with the contested astrocyte-to-nucleotide coupling off "
               "(the frozen default), calcium has no downstream effect in the model.")

# ----------------------------------------------------------------------------- C
elif choice == sections[2]:
    T.section("C · How to use the simulator")
    T.md(
        "1. Open 'Explore the Model' from the sidebar.\n"
        "2. Start in the Reference condition. This is the baseline with all model parameters at their frozen "
        "defaults. The left circuit panel and the grey dashed graph lines always show the Reference.\n"
        "3. Choose a stimulation protocol (section 2) or adjust the **stimulation settings** (section 3): how strong "
        "each pulse is, how long it lasts, how many pulses, and the gaps between them.\n"
        "4. Switch to 'Hypothetical altered condition' (section 1) to enable the model-parameter sliders.\n"
        "5. Select a parameter and move its slider (section 4). Parameters are grouped by the biological process "
        "they affect; hover a slider for a quick explanation, or open 'What does each setting mean?' for full detail.\n"
        "6. Press 'Run simulation'. The engine solves the equations for both the Reference and your altered "
        "condition.\n"
        "7. Observe the circuit. Two panels appear: Reference (grey dashed frame) and your altered condition (solid "
        "frame). Brightness, thickness and bar length show each signal's level at the current time.\n"
        "8. Examine the graphs below the circuit, and use **Play / Pause / Reset** to move a time cursor through the "
        "run; the circuit and graphs move together.\n"
        "9. Compare and interpret: read the Run summary (end state, peak stress, recovery time) and watch where the "
        "altered (solid) trace departs from the Reference (grey dashed)."
    )
    with st.container(border=True):
        T.subheader("What the buttons do")
        T.md(
            "- **Run simulation** — solves the equations for the current settings (nothing updates until you press it).\n"
            "- **G1–G4** — apply a documented hypothetical glial preset to the sliders (G1 astrocytic glutamate-uptake "
            "capacity, G2 microglial inflammatory sensitivity, G3 microglial nucleotide sensing, G4 astrocytic calcium "
            "response gain).\n"
            "- **Reset model parameters to Reference** — return all model sliders to their frozen defaults.\n"
            "- ▶ Play / ⏸ Pause / ⟲ Reset — move or stop the time cursor over the already-computed run (they do not "
            "re-solve the model).\n"
            "- **Show circuit schematic** — toggle the circuit panels on or off.")

# ----------------------------------------------------------------------------- D
elif choice == sections[3]:
    T.section("D · Parameter dictionary")
    T.caption("Every adjustable setting in the simulator, grouped by biological process. For each: plain name, symbol, "
               "unit, allowed range, what it represents, the effect of increasing/decreasing it, the model equation it "
               "enters, and its evidence status.")
    total = 0
    for cat, guides in PG.by_category().items():
        present = [g for g in guides]
        if not present:
            continue
        T.subheader(cat)
        for g in present:
            total += 1
            with st.expander(f"{g.name}  ·  {g.sym}"):
                PU.explanation(g.param)
    T.subheader("Display names and equation symbols")
    PU.display_name_reference()
    T.subheader("Quantities that appear in the equations but are not settings")
    T.caption("These are computed inside the model from the settings above. They are listed so that symbols such as P1 "
               "or Q2, which you may meet in the documentation, are not mistaken for sliders.")
    for d in PG.DERIVED.values():
        with st.expander(f"{d.name}  ·  {MT.inline(d.symbol)}"):
            T.md(f"**Formula** (from `algebra.py`): `{d.formula}`\n\n{d.note}")
    T.success(f"Dictionary covers all {total} adjustable settings "
               f"({len([g for g in PG.GUIDE.values() if g.kind == 'protocol'])} stimulation inputs, "
               f"{len([g for g in PG.GUIDE.values() if g.kind == 'model'])} model parameters, "
               f"1 hypothetical bias knob).")

# ----------------------------------------------------------------------------- E
elif choice == sections[4]:
    T.section("E · Understanding the graphs")
    T.md(
        "- **X-axis:** model time in hours. The simulation runs through the stimulation pulses and then a recovery "
        "window.\n"
        "- **Y-axis:** the value of the plotted variable. Each variable is a **dimensionless model quantity** (a "
        "fraction, a multiple of its Reference baseline, or an abstract index), **not** a physical concentration.\n"
        "- **Grey dashed line:** the **Reference** condition.\n"
        "- **Solid coloured line:** the **hypothetical altered** condition. Each variable family has a consistent "
        "colour (e.g. glutamate green, microglia red, stress orange).\n"
        "- **Dotted horizontal line:** that condition's own resting baseline.\n"
        "- Amber vertical bands labelled 'Pulse 1, Pulse 2…' (or '#1, #2…' when there are many): the stimulation "
        "pulses (when the input is on).\n"
        "- **A trajectory rising and staying high** after the pulses means the variable did not return to baseline; "
        "**returning to the dotted line** means recovery.\n"
        "- **Comparing conditions:** look at where the solid line separates from the grey dashed line, and compare the "
        "Run-summary numbers (end state, peak stress, recovery time)."
    )
    T.subheader("What each plotted variable represents")
    for g in V.GROUPS:
        T.md(f"*{g.title}* — " + ", ".join(V.BY_NAME[n].math_label for n in g.default))

# ----------------------------------------------------------------------------- F
elif choice == sections[5]:
    T.section("F · Experiment Mode")
    T.md(
        "**Experiments** runs the documented stimulation protocols and compares conditions side by side.\n\n"
        "1. Select an experiment / protocol in the sidebar (A-secondary, A, or B — each is a documented pulse "
        "train).\n"
        "2. Configure the comparison: choose one or more hypothetical glial presets (G1–G4) and optionally add an "
        "M_bias perturbation. Each becomes one altered condition compared against the Reference.\n"
        "3. Press 'Run experiment'.\n"
        "4. Interpret the numerical results in the Outcome-classification table: the **end state** "
        "(recovered vs persistent), **peak stress**, **stress AUC**, peak activity, and **recovery time** "
        "(shown as 'censored' when recovery is not confirmed within the window).\n"
        "5. Compare trajectories in the time-series plot and the per-variable recovery figure.\n"
        "6. Export results with the download buttons: the outcome table (CSV), the trajectories (CSV), and the "
        "reproducibility records (JSON, with the configuration hash, protocol and solver settings)."
    )
    with st.container(border=True):
        T.subheader("The documented protocols")
        for p in eb.named_protocols():
            T.md(f"- **{p.key}** — {p.role}: {PU.protocol_sentence(p.values)}. {p.note}")
    T.info(W.PROTOCOL_B)

# ----------------------------------------------------------------------------- H
elif choice == sections[7]:
    T.section("H · Model modules")
    T.md(
        "A **module** is a group of settings that act on one biological process (for example astrocytic glutamate "
        "uptake or microglial state). The model has no on/off switch for a module; changing a module's settings changes "
        "the equations' inputs, and the effect spreads to every variable that depends on them.")
    T.info("The selector above the graphs on **Explore the Model** and the group selector on **Results & "
            "Visualizations** only choose which variables are plotted. They do not change the simulation.")
    T.md("The **Model Modules** page documents every module (mechanism, equations, expected effects, "
                "interpretation), states whether it is connected to the simulation, and runs a live Reference-versus-"
                "modified comparison with the real engine. One module, astrocytic calcium, is computed but observational: "
                "at the frozen settings nothing in the model reads it.")
# ----------------------------------------------------------------------------- G
else:
    T.section("G · Scientific limitations")
    T.warning(W.MODEL_STATUS)
    T.md(
        "- This is an **exploratory mathematical model**, not a clinically validated bipolar-disorder simulator and not "
        "a diagnostic tool.\n"
        "- A model state labelled **'persistent'** is a *mathematical* property (the equations settle into a second "
        "stable state). It is **not** the same as a manic or depressive episode, and the simulator does not represent "
        "clinical mood states.\n"
        "- The parameters are **exploratory placeholders**. Matching a value to a real measurement would require "
        "separate calibration that has not been done.\n"
        "- **M_bias** is an abstract bias knob. " + W.M_BIAS + "\n"
        "- Showing a signal rise or fall is a statement about *this model's equations*, not a demonstrated biological "
        "fact.\n"
        "- The circuit schematic is a diagram driven by the computed numbers; " + W.ANIMATION)
    T.caption("For the full literature review and per-claim evidence assessment, see the project documentation "
               "(docs/literature_review.md). Equations and defaults are frozen.")

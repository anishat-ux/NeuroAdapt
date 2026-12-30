"""LEARN & UNDERSTAND nav page: Tutorial.

A practical, step-by-step walkthrough of the real application after the navigation redesign. It uses
the actual interface labels and page names, covers the full five-profile save-and-compare workflow,
individual and 'Run all five' runs, subset comparison and Custom Brain, and how to read the output.
It changes nothing in the model; deeper reference material lives in the User Guide and in Neuroscience
& Model Concepts.
"""
import streamlit as st

from app.core import profiles as PR
from app.core import wording as W
from app.ui import theme as T

st.title("Tutorial")
T.caption("A step-by-step walkthrough of running the five brain profiles and comparing them. Follow it in order the "
          "first time; every label below matches what you see in the app.")
T.warning(W.MODEL_STATUS)

PRIMARY_NAMES = [PR.load_primary(k).name for k in PR.PRIMARY_KEYS]

# ------------------------------------------------------------------ orientation
T.section("Before you start: the two menus")
T.md("At the top of every page there are two menus:\n"
     "- **EXPERIMENT** — where you run and compare simulations.\n"
     "- **LEARN & UNDERSTAND** — background reading (you are here).\n\n"
     "Everything in this tutorial happens in the **EXPERIMENT** menu.")

# ------------------------------------------------------------------ step-by-step
T.section("Step 1 — Open the Experiment section")
T.md("From the top menu, open **EXPERIMENT → Five Brain Profiles**. This is the page with the **Profile** dropdown and "
     "the run buttons.")

T.section("Step 2 — Select the Reference profile")
T.md(f"In the **Profile** dropdown, choose **{PRIMARY_NAMES[0]}**. The Reference is locked: its sliders show the frozen "
     "defaults and cannot be changed. That is expected — it is the baseline everything else is compared against.")

T.section("Step 3 — Configure and run a simulation")
T.md("Section **2 · Stimulation protocol** shows the locked primary protocol (A-secondary) used by all five primary "
     "experiments. Section **3 · Model parameters** shows the values. For the Reference these are fixed. Press "
     "**Run this profile and save**.")
T.info("A run is deterministic: the same inputs always produce the same outputs. Running goes through the one frozen "
       "simulation engine.")

T.section("Step 4 — Save its results")
T.md("The run is saved automatically as its own record the moment it finishes — you will see a confirmation with the new "
     "experiment ID. There is no separate 'save' step to forget.")

T.section("Steps 5–8 — Run and save the four disorder-inspired profiles")
T.md("Repeat Steps 2–4 for each disorder-inspired profile, selecting it in the **Profile** dropdown and pressing "
     "**Run this profile and save** each time:")
T.md("\n".join(f"{i}. **{name}** → *Run this profile and save*."
               for i, name in zip(range(5, 9), PRIMARY_NAMES[1:])))
T.info(f"The four disorder-inspired profiles currently hold the **same values as {PRIMARY_NAMES[0].split(' — ')[0]}** "
       "(no disorder-specific number is scientifically justified yet: 0 of 68 evidence cells reach the A/B bar, "
       "A=0 | B=0 | C=1 | D=6 | E=61), so their graphs will match. That is expected and does not mean the disorders are "
       "biologically equivalent.")

with st.expander("Shortcut: run all five at once"):
    T.md("Instead of Steps 2–8, press **Run all five primary profiles (A-secondary)** on the Five Brain Profiles page. "
         "It runs Reference and the four disorder-inspired profiles one after another from their saved values, saves "
         "five independent records, and opens **Compare Experiments** automatically.")

T.section("Step 9 — Open individual saved results")
T.md("Go to **EXPERIMENT → Saved Results**. Pick any experiment from the dropdown to see its identity, the exact "
     "parameter values it ran with, its metrics, and its graphs. These are rebuilt from the saved record, so they never "
     "change when you move a slider elsewhere.")

T.section("Step 10 — Compare all five experiments")
T.md("Go to **EXPERIMENT → Compare Experiments** and keep **Compare all five experiments** selected. The five runs are "
     "overlaid on the same panels, with a metric table showing each value and its difference from the Reference. Because "
     "the inputs are identical, the five curves lie on top of one another — the page says so explicitly.")

T.section("Step 11 — Compare a subset of experiments")
T.md("On the same page, switch to **Compare selected experiments** and tick any two or more saved runs (for example "
     "Reference plus one disorder-inspired run, or two Custom Brains). The comparison and metric table update to just "
     "your selection.")

T.section("Step 12 — Create and save a Custom Brain")
T.md(f"Back on **Five Brain Profiles**, choose **Custom Brain (new, starts from the {PRIMARY_NAMES[0].split(' — ')[0]})** "
     "in the Profile dropdown. Now the sliders are editable: adjust any parameters (including **M_bias**, the abstract "
     "circuit-bias knob), then open **Save as a new Custom Brain profile**, give it a name, and save. Run it like any "
     "other profile. A Custom Brain is exploratory, cannot overwrite an official profile, and cannot be named after a "
     "diagnosis.")

T.section("Step 13 — Understand the graphs and metrics")
T.md("- **X-axis:** model time in hours (not real time).\n"
     "- **Y-axis:** a normalized value (a multiple of the variable's resting level) or a dimensionless index — never a "
     "physical concentration.\n"
     "- **Grey dashed line:** the Reference.\n"
     "- **End state:** whether the circuit *recovered* or settled into a *persistent* (high-stress) mathematical state.\n"
     "- **Metric table:** each cell shows the value and, for non-Reference runs, the difference from the Reference (Δ).")
T.caption("A curve rising or falling is a statement about this model's equations, not a demonstrated biological fact. "
          "For the meaning of every variable and parameter, see **Explore the Model**; for the equations and claims, see "
          "**Neuroscience & Model Concepts**.")

# ------------------------------------------------------------------ recap
T.section("Quick recap")
T.md("**Five Brain Profiles** → pick a profile → *Run this profile and save* (or *Run all five*). "
     "**Saved Results** → inspect one run. **Compare Experiments** → overlay all five or a subset. "
     "**Custom Brain** → build and save your own exploratory configuration.")

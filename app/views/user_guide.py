"""LEARN & UNDERSTAND nav page: User Guide.

A reference document (not a step-by-step tutorial): what each page and control does, organised by
topic. Parameter facts are read from the verified parameter guide (`app.core.param_guide`) so the
guide cannot describe a parameter, unit or bound that differs from the implementation.
"""
import pandas as pd
import streamlit as st

from app.core import param_guide as PG
from app.core import mathtext as MT
from app.core import profiles as PR
from app.ui import theme as T

st.title("User Guide")
T.caption("A reference for every part of NeuroAdapt. For a guided first run, use the **Tutorial**; for the science, see "
          "**Neuroscience & Model Concepts**.")

# ------------------------------------------------------------------ overview
T.section("Application overview")
T.md("NeuroAdapt is an interactive, exploratory mathematical model of a small reward-related circuit of neurons, "
     "astrocytes and microglia. You deliver a repeated dopamine-elevating stimulation and watch how the circuit responds "
     "and whether it recovers. It is a teaching and exploration tool built on a fixed set of 12 coupled equations; it is "
     "not biologically or clinically validated.")

# ------------------------------------------------------------------ navigation
T.section("Navigation")
T.md("The app has two menus at the top of every page:")
T.md("- **EXPERIMENT** — the practical workflow: *Experiment Dashboard*, *Configure & Run Experiments*, "
     "*Five Brain Profiles*, *Saved Results*, *Compare Experiments*.\n"
     "- **LEARN & UNDERSTAND** — background: *Explore the Model*, *Tutorial*, *User Guide*, "
     "*Neuroscience & Model Concepts*.")

# ------------------------------------------------------------------ experiment workflow
T.section("Experiment workflow")
T.md("1. Open **Five Brain Profiles** (EXPERIMENT menu).\n"
     "2. Choose a profile from the **Profile** dropdown.\n"
     "3. For a disorder-inspired profile or Custom Brain, adjust the parameter sliders if you wish.\n"
     "4. Press **Run this profile and save** to run one profile, or **Run all five primary profiles** to run the set.\n"
     "5. Review each run under **Saved Results**.\n"
     "6. Overlay runs under **Compare Experiments**.")

# ------------------------------------------------------------------ five primary profiles
T.section("Five primary profiles")
T.md("Each profile is selectable and independently identifiable even though the four disorder-inspired profiles "
     "currently hold the same values as the Reference.")
T.table(pd.DataFrame([
    {"Profile": PR.load_primary(k).name,
     "Kind": ("Reference (locked baseline)" if k == PR.REFERENCE_KEY else "Disorder-inspired (hypothetical)"),
     "Parameterized?": ("n/a" if k == PR.REFERENCE_KEY else "No — equals Reference under NAB-1")}
    for k in PR.PRIMARY_KEYS]))
T.caption("The four disorder-inspired profiles are identical to the Reference because no disorder-specific numerical "
          "value is scientifically justified yet (0 of 68 parameter/profile evidence cells reach the A/B bar; "
          "A=0 | B=0 | C=1 | D=6 | E=61). Identical outputs are expected and do not show biological equivalence.")

# ------------------------------------------------------------------ parameter reference
T.section("Parameter reference")
T.caption("The 17 adjustable parameters, from the verified parameter guide. Values are dimensionless model quantities or "
          "rates in 1/h; no physical concentration units are implied.")
rows = []
for p, g in PG.GUIDE.items():
    if g.kind != "model":
        continue
    rows.append({"Parameter": g.name, "Symbol": g.sym if g.sym else p, "Unit": MT.unit(g.unit),
                 "Default": f"{g.default:g}", "Range": f"{g.bounds[0]:g} – {g.bounds[1]:g}"})
T.table(pd.DataFrame(rows), max_height="32rem")
T.caption("Full plain-language definitions, the equation each parameter enters, and the effect of raising or lowering "
          "each one are on **Explore the Model** (section G) and in **Neuroscience & Model Concepts → Modules**.")

# ------------------------------------------------------------------ remaining reference topics
T.section("Parameter controls")
T.md("Sliders appear on **Explore the Model** (altered condition) and in **Five Brain Profiles** for the disorder-inspired "
     "and Custom Brain profiles. Their ranges and units come from the parameter registry. The Reference is locked: its "
     "sliders show the frozen defaults and cannot be changed. **M_bias** (an abstract circuit-bias parameter, not a measured "
     "biological feature) is adjustable only in Custom Brain and on Configure & Run Experiments.")

T.section("Simulation execution")
T.md("Every run goes through the one frozen simulation engine. A run is deterministic: the same inputs always give the "
     "same outputs. Running a profile snapshots its values and the stimulation protocol, then saves an independent record.")

T.section("Saved experiments")
T.md("Each run is stored as its own read-only record under `results/experiments/` with a unique ID, the full parameter "
     "snapshot, the protocol, the time-series data and a content hash. Records are never overwritten, survive an app "
     "restart, and do not change when you later move sliders.")

T.section("Results pages")
T.md("**Saved Results** reopens any experiment and shows its identity, the parameter values it used, its metrics and its "
     "graphs — all rebuilt from the saved record, not from current slider values.")

T.section("Graph interpretation")
T.md("The x-axis is model time in hours (not real time). The y-axis is a normalized value (a multiple of each variable's "
     "resting level) or a dimensionless index. The grey dashed line is the Reference. Curves that lie on top of each other "
     "mean identical inputs, not a biological finding.")

T.section("Experiment comparison")
T.md("**Compare Experiments** overlays saved experiments on the same panels and shows a metric table with each value and "
     "its difference from the Reference. Use *Compare all five experiments* for the primary set, or *Compare selected "
     "experiments* for any subset. Comparisons use saved data only; nothing is re-run and current sliders are never "
     "substituted. Experiments run on different stimulation protocols are flagged and not overlaid.")

T.section("Custom Brain")
T.md("On **Five Brain Profiles**, choose *Custom Brain (new, starts from the Reference)*, adjust sliders (including "
     "M_bias), then **Save as a new Custom Brain profile**. Custom Brains are exploratory, cannot overwrite an official "
     "profile, and may not be named after a psychiatric diagnosis.")

T.section("Scientific limitations")
T.md("- Exploratory model; parameter values are placeholders; not biologically or clinically validated.\n"
     "- The Reference is a mathematical baseline, not a validated healthy human brain.\n"
     "- The four disorder-inspired profiles are identical to the Reference and make no clinical claim.\n"
     "- Variables are normalized/dimensionless; time is model hours; calcium is observational in the frozen configuration.\n"
     "- See **Neuroscience & Model Concepts** for the full statement.")

# ------------------------------------------------------------------ FAQ
T.section("Troubleshooting & FAQ")
with st.expander("Why do all five profiles produce the same graphs?"):
    T.md("Because the four disorder-inspired profiles currently hold the Reference values (no disorder-specific number is "
         "justified yet). Identical inputs give identical outputs. This is expected and documented.")
with st.expander("I changed a slider but a saved result didn't change."):
    T.md("That is intended. A saved experiment keeps its own snapshot; editing sliders afterwards never alters a stored "
         "run. Run again to create a new record.")
with st.expander("Where are my experiments stored, and do they survive a restart?"):
    T.md("In `results/experiments/`, one read-only folder per run. They persist across restarts and are reopened from "
         "**Saved Results** and **Compare Experiments**.")
with st.expander("Can I overwrite the Reference or a disorder profile by mistake?"):
    T.md("No. The Reference is locked. Saving a Custom Brain cannot use a primary profile's name, and overwriting a saved "
         "primary preset requires explicit confirmation.")
with st.expander("What does 'Run all five primary profiles' do?"):
    T.md("It runs Reference, BD-, MDD-, Schizophrenia- and ADHD-inspired profiles one after another on the locked primary "
         "protocol, saves five independent records, and opens **Compare Experiments**.")

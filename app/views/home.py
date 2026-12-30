"""Home: a plain-language landing page. Technical metadata lives in an Advanced information expander (Phase 3)."""
import json

import streamlit as st

from app.core import engine_bridge as eb
from app.core import wording as W
from app.ui import theme as T
from app.ui.plots import timeseries
from app.ui.state import engine, run_cached

st.title("Experiment Dashboard")
T.subheader("NeuroAdapt — an interactive, exploratory model of neuron–glia communication")
T.warning(W.MODEL_STATUS)

eng = engine()  # load/calibrate once (kept here so later pages are fast); its details are shown under Advanced only

st.write(
    "NeuroAdapt lets you deliver a repeated dopamine-elevating stimulation to a small model circuit of neurons, "
    "astrocytes, and microglia, and watch how the circuit responds and whether it recovers afterward. "
    "It is a teaching and exploration tool built on a fixed set of mathematical equations."
)
T.caption(W.REFERENCE)

# ------------------------------------------------------------------ start here
T.section("Start an experiment")
st.write("The five-profile workflow lives in the **EXPERIMENT** menu: pick a profile (Reference or a disorder-inspired "
         "profile), run it, save it, and compare all five. New here? Open **Learn & Understand → Tutorial** for a "
         "step-by-step walkthrough, or **Explore the Model** for a plain-language introduction.")
b1, b2 = st.columns(2)
if b1.button("Go to Five Brain Profiles → run & save", type="primary", width="stretch", key="dash_go_profiles"):
    st.switch_page("views/five_brain_profiles.py")
if b2.button("Open the Tutorial walkthrough", width="stretch", key="dash_go_tutorial"):
    st.switch_page("views/tutorial.py")

T.section("Where to go")
T.caption("The application has two menus: **EXPERIMENT** (run and compare simulations) and "
          "**LEARN & UNDERSTAND** (background and how-to).")
T.md("**EXPERIMENT**")
c1, c2, c3 = st.columns(3)
with c1:
    T.subheader("Five Brain Profiles")
    T.md("**The core workflow.** Select Reference or a disorder-inspired profile "
         "(BD, MDD, Schizophrenia, ADHD), configure it, then run and save each as its own experiment "
         "(or use **Run all five**).")
with c2:
    T.subheader("Configure & Run Experiments")
    T.md("Run the documented stimulation protocols and hypothetical altered conditions against the Reference, "
         "side by side.")
with c3:
    T.subheader("Saved Results · Compare Experiments")
    T.md("Reopen any saved experiment, then overlay all five (or any subset) to compare graphs and metrics.")

T.md("**LEARN & UNDERSTAND**")
c4, c5, c6 = st.columns(3)
with c4:
    T.subheader("Explore the Model")
    T.md("A plain-language introduction: what NeuroAdapt is, the circuit, the variables and parameters, and how to "
         "read the graphs.")
with c5:
    T.subheader("Tutorial · User Guide")
    T.md("A step-by-step walkthrough of the five-profile workflow, plus a reference guide to every page and control.")
with c6:
    T.subheader("Neuroscience & Model Concepts")
    T.md("The biology and the equations behind each module, the model architecture, and what the model does and "
         "does not claim.")

# ------------------------------------------------------------------ a simple Reference demonstration
T.section("A quick look: the Reference condition")
st.write("Below is the Reference condition (the model's baseline, with no altered settings) under one documented "
         "stimulation protocol. Accumulated stress S and repair reserve R are shown over time.")
protos = eb.named_protocols()
key = st.radio("Stimulation protocol", [p.key for p in protos], horizontal=True,
               format_func=lambda k: f"{k} — {eb.protocol_by_key(k).role}")
p = eb.protocol_by_key(key)
if key == "B":
    T.info(W.PROTOCOL_B)

res = run_cached(eb.RunRequest.from_named(key))
if not res.ok:
    T.error("Run failed: " + "; ".join(res.errors))
    st.stop()

m = st.columns(3)
m[0].metric("End state", res.end_class.get("label", "?"), help="What the circuit settles to with no input: recovered or persistent.")
m[1].metric("Peak accumulated stress", f"{res.outcomes['S_peak']:.4g}", help="Highest value of the dimensionless stress index S.")
rec = res.outcomes["rec_overall"]
m[2].metric("Recovery time", "did not confirm" if rec is None else f"{rec:.0f} h",
            help="Time after the last pulse for every required variable to return to baseline (censored if not confirmed).")
st.plotly_chart(timeseries(res, ("S", "U", "G", "N1"),
                           title="Reference condition over time"), width="stretch", theme=None)
T.caption("S and R are dimensionless model indices, not clinical biomarkers. See **Neuroscience & Model Concepts** for "
          "the model's limitations and claims.")

# ------------------------------------------------------------------ advanced information (Phase 3)
with st.expander("Advanced information (engine version, configuration hash, reproducibility record)"):
    status = eb.frozen_status()
    a1, a2, a3 = st.columns(3)
    a1.metric("Engine version", eng.engine_version)
    a2.metric("Config hash", eng.config_hash[:12] + "…")
    a3.metric("Frozen files verified", f"{sum(status.values())}/{len(status)}")
    if not all(status.values()):
        T.error("Frozen engine files differ from the recorded hashes: "
                 + ", ".join(k for k, v in status.items() if not v))
    T.caption("The reproducibility record (configuration hash, protocol, solver settings, trajectory hashes) for the "
               "run shown above:")
    T.code_block(json.dumps(res.record, indent=2))

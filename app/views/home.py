"""Home: a plain-language landing page. Technical metadata lives in an Advanced information expander (Phase 3)."""
import json

import streamlit as st

from app.core import engine_bridge as eb
from app.core import wording as W
from app.ui import theme as T
from app.ui.plots import timeseries
from app.ui.state import engine, run_cached

st.title("NeuroAdapt")
st.subheader("An interactive, exploratory model of neuron–glia communication")
st.warning(W.MODEL_STATUS)

eng = engine()  # load/calibrate once (kept here so later pages are fast); its details are shown under Advanced only

st.write(
    "NeuroAdapt lets you deliver a repeated dopamine-elevating stimulation to a small model circuit of neurons, "
    "astrocytes, and microglia, and watch how the circuit responds and whether it recovers afterward. "
    "It is a teaching and exploration tool built on a fixed set of mathematical equations."
)
st.caption(W.REFERENCE)

T.section("Where to go")
c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Tutorial & Guide")
    st.markdown("Start here. What the circuit is, how to use the simulator, "
                "a dictionary of every adjustable setting, and how to read the graphs.")
with c2:
    st.subheader("Explore the Model")
    st.markdown("Adjust one setting at a time and compare a hypothetical altered condition "
                "against the Reference, with a live circuit schematic.")
with c3:
    st.subheader("Experiments")
    st.markdown("Run the documented stimulation protocols, compare conditions side by side, "
                "and export the results.")
c4, c5, c6 = st.columns(3)
with c4:
    st.subheader("Model Modules")
    st.markdown("What each group of parameters is wired to in the equations, and a live "
                "Reference-versus-modified comparison.")
with c5:
    st.subheader("Results & Visualizations")
    st.markdown("Grouped scientific plots for every model variable, with explanations.")
with c6:
    st.subheader("About the Model")
    st.markdown("What the model does and does not claim, and its limitations.")

# ------------------------------------------------------------------ a simple Reference demonstration
T.section("A quick look: the Reference condition")
st.write("Below is the Reference condition (the model's baseline, with no altered settings) under one documented "
         "stimulation protocol. Accumulated stress S and repair reserve R are shown over time.")
protos = eb.named_protocols()
key = st.radio("Stimulation protocol", [p.key for p in protos], horizontal=True,
               format_func=lambda k: f"{k} — {eb.protocol_by_key(k).role}")
p = eb.protocol_by_key(key)
if key == "B":
    st.info(W.PROTOCOL_B)

res = run_cached(eb.RunRequest.from_named(key))
if not res.ok:
    st.error("Run failed: " + "; ".join(res.errors))
    st.stop()

m = st.columns(3)
m[0].metric("End state", res.end_class.get("label", "?"), help="What the circuit settles to with no input: recovered or persistent.")
m[1].metric("Peak accumulated stress", f"{res.outcomes['S_peak']:.4g}", help="Highest value of the dimensionless stress index S.")
rec = res.outcomes["rec_overall"]
m[2].metric("Recovery time", "did not confirm" if rec is None else f"{rec:.0f} h",
            help="Time after the last pulse for every required variable to return to baseline (censored if not confirmed).")
st.plotly_chart(timeseries(res, ("S", "U", "G", "N1"),
                           title="Reference condition over time"), width="stretch", theme=None)
st.caption("S and R are dimensionless model indices, not clinical biomarkers. See About the Model for limitations.")

# ------------------------------------------------------------------ advanced information (Phase 3)
with st.expander("Advanced information (engine version, configuration hash, reproducibility record)"):
    status = eb.frozen_status()
    a1, a2, a3 = st.columns(3)
    a1.metric("Engine version", eng.engine_version)
    a2.metric("Config hash", eng.config_hash[:12] + "…")
    a3.metric("Frozen files verified", f"{sum(status.values())}/{len(status)}")
    if not all(status.values()):
        st.error("Frozen engine files differ from the recorded hashes: "
                 + ", ".join(k for k, v in status.items() if not v))
    st.caption("The reproducibility record (configuration hash, protocol, solver settings, trajectory hashes) for the "
               "run shown above:")
    st.code(json.dumps(res.record, indent=2), language="json")

"""Overview and engine check: runs a documented protocol on the Reference through the real engine."""
import json

import streamlit as st

from app.core import engine_bridge as eb
from app.core import wording as W
from app.ui.plots import timeseries
from app.ui.state import engine, run_cached

st.title("NeuroAdapt: neuron-glia model explorer")
st.warning(W.MODEL_STATUS)
st.caption(W.REFERENCE)

eng = engine()
status = eb.frozen_status()
c1, c2, c3 = st.columns(3)
c1.metric("Engine version", eng.engine_version)
c2.metric("Config hash", eng.config_hash[:12] + "...")
c3.metric("Frozen files verified", f"{sum(status.values())}/{len(status)}")
if not all(status.values()):
    st.error("Frozen engine files differ from the recorded hashes: " + ", ".join(k for k, v in status.items() if not v))

st.header("Engine check")
st.write("Runs one documented protocol on the Reference condition with the engine's own solver settings. "
         "Nothing on this page is adjustable model physics.")
protos = eb.named_protocols()
key = st.radio("Protocol", [p.key for p in protos], horizontal=True,
               format_func=lambda k: f"{k} ({eb.protocol_by_key(k).role})")
p = eb.protocol_by_key(key)
st.caption(f"{p.values} — {p.note}")
if key == "B":
    st.info(W.PROTOCOL_B)

res = run_cached(eb.RunRequest.from_named(key))
if not res.ok:
    st.error("Run failed: " + "; ".join(res.errors))
    st.stop()

m = st.columns(4)
m[0].metric("End state", res.end_class.get("label", "?"))
m[1].metric("Peak stress S_peak", f"{res.outcomes['S_peak']:.4g}")
rec = res.outcomes["rec_overall"]
m[2].metric("Recovery time (h)", "censored" if rec is None else f"{rec:.1f}")
m[3].metric("Solver time (s)", res.record["solver_wall_s"])
st.plotly_chart(timeseries(res, ("S", "U", "G", "N1")), width="stretch", theme=None)
with st.expander("Reproducibility record"):
    st.code(json.dumps(res.record, indent=2), language="json")

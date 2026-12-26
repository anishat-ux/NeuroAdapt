"""Streamlit glue: cached access to the engine bridge (keeps caching out of the bridge itself)."""
from __future__ import annotations

import streamlit as st

from app.core import engine_bridge as eb


@st.cache_resource(show_spinner="Calibrating the Reference...")
def engine():
    return eb.load_engine()


@st.cache_data(show_spinner="Running the model...", max_entries=64)
def run_cached(req: eb.RunRequest) -> eb.RunResult:
    return eb.run(req)


@st.cache_data(show_spinner=False, max_entries=16)
def circuit_payload_cached(req: eb.RunRequest) -> dict:
    """Animation payload for an Explore request (Reference + hypothetical altered condition, same protocol)."""
    from app.core.circuit import build_payload

    ref = run_cached(req.reference())
    if req.is_reference:
        return build_payload(ref, None)
    alt = run_cached(req)
    if not alt.ok:
        return build_payload(ref, None, altered_error="Not simulated: " + "; ".join(alt.errors))
    return build_payload(ref, alt)

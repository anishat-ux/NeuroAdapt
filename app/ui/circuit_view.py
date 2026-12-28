"""Streamlit wrapper for the circuit-animation component (app/components/circuit/).

The trajectory payload (about 1.4 MB for a two-condition run) is sent to the browser ONCE per run: the component reports
the payload hash it holds as its value, and Python only resends when the hash differs. Every playback tick then sends just
the cursor index, the playing flag and the tick length.
"""
from __future__ import annotations

from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from app.core import display_names as DN
from . import theme as T

COMPONENT_DIR = Path(__file__).resolve().parents[1] / "components" / "circuit"
_COMPONENT = components.declare_component("neuroadapt_circuit", path=str(COMPONENT_DIR))


def component_args(payload: dict, cursor: int, playing: bool, tick_ms: int, have_hash) -> dict:
    """Arguments sent to the browser on this run (pure; tested)."""
    h = payload.get("hash", "none")
    return {"payload": payload if have_hash != h else None, "hash": h, "cursor": int(cursor), "playing": bool(playing),
            "tick_ms": int(tick_ms), "colors": dict(T.FAMILY_COLORS), "theme": T.circuit_palette(),
            "labels": DN.circuit_labels()}   # display names only; the payload keeps the engine identifiers


def circuit_view(payload: dict, cursor: int, playing: bool, tick_ms: int, key: str = "circuit"):
    args = component_args(payload, cursor, playing, tick_ms, st.session_state.get(key))
    return _COMPONENT(**args, key=key, default=None)

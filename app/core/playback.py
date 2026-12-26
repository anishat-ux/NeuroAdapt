"""Playback of a precomputed trajectory (pause / resume / reset). Pure functions; no Streamlit.

The model is solved in full before playback (one run takes under a second), so pausing stops the time cursor, not the
solver. The cursor moves along the result's own time grid, which is denser inside input pulses, so playback slows
down during pulses; the current model time is always displayed.
"""
from __future__ import annotations

FRAMES_PER_PLAYTHROUGH = 150


def frame_step(n_points: int, frames: int = FRAMES_PER_PLAYTHROUGH) -> int:
    return max(1, n_points // frames)


def advance(index: int, n_points: int, step: int):
    """Next cursor index and whether playback should continue."""
    nxt = min(index + step, n_points - 1)
    return nxt, nxt < n_points - 1


def start_index(index: int, n_points: int) -> int:
    """Resume from the current position; restart from 0 if the cursor is already at the end."""
    return 0 if index >= n_points - 1 else index

#: Interval between playback ticks (s). The Plotly cursor and the circuit animation both advance on this tick; between
#: ticks the animation steps through the already computed samples it skipped.
TICK_S = 0.35

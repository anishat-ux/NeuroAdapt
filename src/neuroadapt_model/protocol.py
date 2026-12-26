"""Input protocol: generic dopamine-elevating pulse train (no substance, no dose).

The pulse indicator eps(t) is piecewise constant, so the solver integrates piecewise:
segment boundaries fall EXACTLY on the pulse onsets t_k and offsets t_k + tau_p.

    lead-in (eps = 0)  ->  n pulses of duration tau_p every T_int  ->  recovery (eps = 0)

These are computational experimental parameters. They are not instructions for, or a
model of, any real substance use.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import List, Tuple

from .params import Protocol


@dataclass(frozen=True)
class Segment:
    t0: float
    t1: float
    eps: float  # value of the pulse indicator on [t0, t1)

    @property
    def duration(self) -> float:
        return self.t1 - self.t0


def build_segments(protocol: Protocol) -> List[Segment]:
    """Ordered, contiguous integration segments covering [0, t_end]."""
    segs: List[Segment] = []
    t = 0.0
    for tk in protocol.onsets():
        if tk > t:
            segs.append(Segment(t, tk, 0.0))
        segs.append(Segment(tk, tk + protocol.tau_p, 1.0))
        t = tk + protocol.tau_p
    if protocol.t_end > t:
        segs.append(Segment(t, protocol.t_end, 0.0))
    return segs


def eps_at(protocol: Protocol, t: float) -> float:
    """eps(t), right-continuous at the switch times (a pulse covers [t_k, t_k + tau_p))."""
    for tk in protocol.onsets():
        if tk <= t < tk + protocol.tau_p:
            return 1.0
    return 0.0


def pulse_windows(protocol: Protocol, w: float) -> List[Tuple[float, float]]:
    """Peak-response windows Omega_k = [t_k, min(t_k + tau_p + w, t_{k+1})); the last window
    ends at t_k + tau_p + w."""
    on = protocol.onsets()
    out = []
    for k, tk in enumerate(on):
        end = tk + protocol.tau_p + w
        if k + 1 < len(on):
            end = min(end, on[k + 1])
        out.append((tk, end))
    return out


def single_input_protocol(protocol: Protocol, match_horizon: bool = True) -> Protocol:
    """The single standardized input: identical A, tau_p, cue, and interval, with n = 1.

    With `match_horizon` the silent recovery period is extended so that the run ends at
    the SAME elapsed time as the repeated run (so the two can be compared at matched
    elapsed times). Recovery metrics are still measured from the single input's own last
    pulse.
    """
    single = dataclasses.replace(protocol, n=1)
    if match_horizon:
        extra = protocol.t_end - single.t_end
        single = dataclasses.replace(single, T_rec=single.T_rec + max(extra, 0.0))
    return single

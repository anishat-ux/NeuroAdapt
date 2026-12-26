"""State ordering and calibration containers shared across modules.

State vector x (12 states), in this fixed order:
    0 D   effective dopamine elevation (input filter)           E1
    1 G   ambient (extrasynaptic) glutamate                      E2
    2 Ca  astrocytic calcium activity                            E3
    3 Nu  extracellular nucleotide pool (ATP and ADP pooled)     E4
    4 Ad  extracellular adenosine                                E5
    5 Mr  microglial inflammatory reactivity                     E6
    6 Cy  lumped pro-inflammatory cytokine                       E7
    7 U   astrocytic glutamate-uptake capacity                   E8
    8 W1  D1-type cortico-striatal synaptic strength             E9
    9 W2  D2-type cortico-striatal synaptic strength             E10
   10 S   accumulated stress load (latent index)                 E11
   11 R   reserve for stress repair (latent index)               E12
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

STATE_NAMES: Tuple[str, ...] = ("D", "G", "Ca", "Nu", "Ad", "Mr", "Cy", "U", "W1", "W2", "S", "R")
IDX = {name: i for i, name in enumerate(STATE_NAMES)}
N_STATES = len(STATE_NAMES)

EQUATION_OF_STATE = {name: f"E{i + 1}" for i, name in enumerate(STATE_NAMES)}


@dataclass(frozen=True)
class Derived:
    """Constants derived ONCE at Reference calibration and then held fixed (section 4.6).

    They are not free parameters. Altered conditions reuse the Reference values, so an
    altered condition's baseline can differ from the Reference baseline.
    """

    s_G: float  # glutamate release scale (anchors G0 = 1)
    a_0: float  # tonic nucleotide release (anchors Nu0 = 1)
    a_Ad0: float  # tonic adenosine release (anchors Ad0 = 1)
    xi: float  # nucleotide-to-adenosine conversion yield
    theta1: float  # D1-type MSN offset (anchors N1_0)
    theta2: float  # D2-type MSN offset (anchors N2_0)
    a2a_m0_ref: float  # Reference microglial A2A occupancy
    c0_ref: float  # Reference cytokine saturation c_hat at baseline


@dataclass(frozen=True)
class ConditionBaseline:
    """A condition's own no-input baseline: full state and baseline firing rates."""

    x: Tuple[float, ...]
    N1: float  # own baseline firing rate, D1-type (plasticity eligibility reference)
    N2: float  # own baseline firing rate, D2-type

"""Shared fixtures.

`HAND_DERIVED` holds the HAND-CALCULATED reference constants from the specification
(section 4.6). They are used only by local-derivative and algebra tests that do not need
an exact equilibrium. The exact numerical calibration is verified in test_baseline.py.
"""

import pytest

from neuroadapt_model.params import make_model_params, make_protocol
from neuroadapt_model.state import Derived

HAND_DERIVED = Derived(
    s_G=62.5,
    a_0=16.19990,
    a_Ad0=3.6,
    xi=0.777785,
    theta1=0.879907,
    theta2=0.954907,
    a2a_m0_ref=0.25,
    c0_ref=8.229e-5 / (1.0 + 8.229e-5),
)


@pytest.fixture
def mp():
    return make_model_params()


@pytest.fixture
def protocol():
    return make_protocol()


@pytest.fixture
def dv():
    return HAND_DERIVED


@pytest.fixture
def x_active():
    """A generic non-baseline state with dopamine elevated and activity above baseline.

    Order: D, G, Ca, Nu, Ad, Mr, Cy, U, W1, W2, S, R.
    """
    return [2.5, 1.6, 0.3, 1.4, 1.3, 0.05, 0.2, 0.9, 1.2, 0.9, 0.4, 0.8]

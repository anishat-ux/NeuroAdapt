"""Task 4 tests: Reference calibration, equilibrium, and P2X7 reach.

All tests here are class A (mathematical invariants) unless marked otherwise. The
hand-calculated values are compared WITHOUT altering any default. Each hand value was
written with a limited number of digits, so agreement is judged both by the literal 1e-5
relative rule (reported) and by the hand value's own rounding resolution.
"""

import dataclasses
import math
from decimal import Decimal

import numpy as np
import pytest
from scipy.optimize import brentq

from neuroadapt_model.baseline import (
    calibrate_reference,
    loop_gain_lambda,
    mr_cy_equilibrium,
    p2x7_reach,
    residual_report,
)
from neuroadapt_model.equations import rhs
from neuroadapt_model.params import make_model_params, replace_params
from neuroadapt_model.registry import REGISTRY
from neuroadapt_model.stability import eigen_summary, numerical_jacobian

# Hand-calculated values exactly as written in the specification (strings keep the digits).
HAND = {
    "Mr0": "0.00004115",
    "Cy0": "0.00008229",
    "Mp0": "0.399992",
    "a_0": "16.19990",
    "xi": "0.777785",
    "a_Ad0": "3.6",
    "s_G": "62.5",
    "theta1": "0.879907",
    "theta2": "0.954907",
}


def half_unit(s: str) -> float:
    """Half a unit in the last written digit of a decimal string."""
    return 0.5 * 10.0 ** Decimal(s).as_tuple().exponent


def computed(cal):
    dv = cal.derived
    return {"Mr0": cal.Mr0, "Cy0": cal.Cy0, "Mp0": cal.Mp0, "a_0": dv.a_0, "xi": dv.xi,
            "a_Ad0": dv.a_Ad0, "s_G": dv.s_G, "theta1": dv.theta1, "theta2": dv.theta2}


@pytest.fixture(scope="module")
def cal():
    return calibrate_reference(make_model_params())


@pytest.mark.invariant
def test_all_twelve_derivatives_vanish_at_reference_equilibrium(cal):
    mp = make_model_params()
    rep = residual_report(cal.x0, mp, cal.derived, cal.N1, cal.N2)
    assert rep["max_scaled"] <= 1e-12
    raw = np.array([r["residual"] for r in rep["rows"].values()])
    assert np.max(np.abs(raw)) < 1e-12
    # direct check through the solver-facing RHS as well
    f = np.array(rhs(list(cal.x0), 0.0, 0.0, mp, cal.derived, cal.N1, cal.N2))
    assert np.max(np.abs(f)) < 1e-12


@pytest.mark.invariant
def test_baseline_firing_rates_equal_specified_N0(cal):
    assert cal.N1 == pytest.approx(0.2, abs=1e-14)
    assert cal.N2 == pytest.approx(0.2, abs=1e-14)


@pytest.mark.invariant
def test_derived_constants_nonnegative_and_xi_le_one(cal):
    dv = cal.derived
    assert dv.s_G > 0 and dv.a_0 >= 0 and dv.a_Ad0 >= 0
    assert 0 < dv.xi <= 1.0
    assert not [v for v in cal.checks if v.severity == "error"]


@pytest.mark.invariant
def test_hand_values_agree_within_their_own_rounding(cal):
    comp = computed(cal)
    for k, s in HAND.items():
        diff = abs(comp[k] - float(s))
        assert diff <= half_unit(s) * (1 + 1e-9), (k, comp[k], s)


@pytest.mark.invariant
def test_hand_values_literal_1e5_comparison_is_recorded(cal):
    """Report (not hide) which hand values miss the literal 1e-5 relative rule.

    Expectation, to be reviewed by the user: only Mr0 and Cy0 exceed 1e-5 relative, and
    only because the hand values were written to 4 significant digits (the computed values
    round to exactly the written digits). No default is altered.
    """
    comp = computed(cal)
    over = {k: abs(comp[k] - float(s)) / abs(float(s)) for k, s in HAND.items()
            if abs(comp[k] - float(s)) / abs(float(s)) > 1e-5}
    assert set(over) <= {"Mr0", "Cy0"}, over
    for k in over:
        assert f"{comp[k]:.4g}" == f"{float(HAND[k]):.4g}"  # computed rounds to the written digits


@pytest.mark.invariant
def test_occupancies_at_reference(cal):
    o = cal.occupancy
    assert o["a1_0"] == pytest.approx(2 / 3)
    assert o["a2a_n0"] == pytest.approx(0.25) and o["a2a_m0"] == pytest.approx(0.25)
    assert o["y12_0"] == pytest.approx(0.4)
    assert o["x7_0"] == pytest.approx(1.0 / (450.0**2 + 1.0))
    assert o["r0"] == pytest.approx(0.8)


@pytest.mark.invariant
def test_reference_baseline_is_asymptotically_stable(cal):
    mp = make_model_params()
    f = lambda x: np.array(rhs(list(x), 0.0, 0.0, mp, cal.derived, cal.N1, cal.N2))
    es = eigen_summary(numerical_jacobian(f, np.array(cal.x0)))
    assert es["stable"], es["eigenvalues"]
    assert es["max_real"] < -1e-3
    assert es["n_near_zero"] == 0


@pytest.mark.invariant
def test_reference_requires_M_zero():
    with pytest.raises(ValueError):
        calibrate_reference(make_model_params({"M": 0.3}))


# ---------------------------------------------------------------------------------------
# Mr-Cy closed form (correction A)
# ---------------------------------------------------------------------------------------
def _F(m, a, k_Cy, k_off, kappa, K_c):
    c = kappa * m / (K_c + kappa * m)
    return (1 - m) * (a + k_Cy * c) - k_off * m


@pytest.mark.invariant
def test_mr_cy_closed_form_matches_numerical_root_and_is_unique():
    rng = np.random.default_rng(7)
    for _ in range(200):
        a = 10 ** rng.uniform(-8, -0.5)
        k_Cy, k_off = rng.uniform(0, 0.2), 10 ** rng.uniform(np.log10(0.02), np.log10(0.5))
        q_M, k_C, K_c = rng.uniform(0.05, 3), 10 ** rng.uniform(-1, np.log10(2)), 10 ** rng.uniform(np.log10(0.2), np.log10(5))
        kappa = q_M / k_C
        m, cy = mr_cy_equilibrium(a, k_Cy, k_off, q_M, k_C, K_c)
        assert 0.0 < m < 1.0
        assert cy == pytest.approx(kappa * m)
        assert abs(_F(m, a, k_Cy, k_off, kappa, K_c)) < 1e-12
        # exactly one sign change of F on (0, 1) => unique equilibrium for a > 0
        grid = np.linspace(0.0, 1.0, 4001)
        vals = np.array([_F(g, a, k_Cy, k_off, kappa, K_c) for g in grid])
        assert vals[0] > 0 > vals[-1]
        assert int(np.sum(np.diff(np.sign(vals)) != 0)) == 1
        root = brentq(lambda g: _F(g, a, k_Cy, k_off, kappa, K_c), 0.0, 1.0, xtol=1e-15, rtol=1e-14)
        assert m == pytest.approx(root, rel=1e-8, abs=1e-14)


@pytest.mark.invariant
def test_small_mr_linearisation_describes_low_reactivity_baseline():
    mp = make_model_params()
    cal = calibrate_reference(mp)
    lam = loop_gain_lambda(mp)
    assert lam == pytest.approx(0.04)
    approx = cal.a_drive / (mp.k_off + cal.a_drive - lam)
    assert cal.Mr0 == pytest.approx(approx, rel=1e-3)
    assert lam < mp.k_off + cal.a_drive  # the (approximate) low-reactivity condition holds here


@pytest.mark.invariant
def test_a_equals_zero_branches():
    # Lambda < k_off: the stable equilibrium is Mr = 0. Lambda > k_off: a positive stable branch.
    m0, _ = mr_cy_equilibrium(0.0, 0.02, 0.1, 1.0, 0.5, 1.0)  # Lambda = 0.04 < 0.1
    assert m0 == 0.0
    m1, cy1 = mr_cy_equilibrium(0.0, 0.2, 0.1, 1.0, 0.5, 1.0)  # Lambda = 0.4 > 0.1
    assert m1 > 0.0
    assert abs(_F(m1, 0.0, 0.2, 0.1, 2.0, 1.0)) < 1e-12


@pytest.mark.invariant
def test_prior_default_k_cy_0p2_has_no_quiescent_baseline():
    """Documents the reason k_Cy = 0.02 was approved: with 0.2 the baseline is reactive."""
    mp = make_model_params({"k_Cy": 0.2})
    cal = calibrate_reference(mp)
    assert not cal.quiescent
    assert cal.Mr0 > 0.4


# ---------------------------------------------------------------------------------------
# Validity conditions are REPORTED, never clamped
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_a0_nonnegative_over_the_whole_registered_range():
    rng = np.random.default_rng(3)
    for _ in range(300):
        over = {}
        for n in ("k_T", "k_E", "a_N", "eps_M", "s_M", "r7", "K_12", "k_X7", "k_Cy", "k_off"):
            sp = REGISTRY[n]
            lo, hi = sp.sample_range
            over[n] = float(np.exp(rng.uniform(np.log(lo), np.log(hi)))) if sp.scale == "log" and lo > 0 else float(rng.uniform(lo, hi))
        cal = calibrate_reference(make_model_params(over))
        assert cal.derived.a_0 >= 0.0


@pytest.mark.invariant
def test_xi_greater_than_one_is_reported():
    mp = make_model_params({"f_conv": 0.9, "k_Ad": 30.0, "k_E": 2.0, "eps_M": 0.0})
    cal = calibrate_reference(mp)
    assert cal.derived.xi > 1.0
    assert any(v.code == "xi" and v.severity == "error" for v in cal.checks)
    assert cal.derived.xi == pytest.approx(0.9 * 30.0 / 2.0)  # reported value is not clamped


@pytest.mark.invariant
def test_cs_threshold_violation_is_reported():
    mp = make_model_params({"r7": 3.0, "C_S": 0.1})
    cal = calibrate_reference(mp)
    assert any(v.code == "C_S" for v in cal.checks)


# ---------------------------------------------------------------------------------------
# P2X7 reach (correction B)
# ---------------------------------------------------------------------------------------
def _reach(**kw):
    return p2x7_reach(replace_params(make_model_params(), **{k: float(v) for k, v in kw.items()}))


@pytest.mark.invariant
def test_p2x7_reach_matches_hand_estimates_default_a_S():
    r300 = _reach(r7=300)
    assert r300["Nu_sup"] == pytest.approx(2.02, rel=0.01)
    assert r300["Xi"] == pytest.approx(0.0045, rel=0.01)
    assert r300["x7_max"] == pytest.approx(2e-5, rel=0.05)
    r30 = _reach(r7=30)
    assert r30["Xi"] == pytest.approx(0.045, rel=0.02)
    assert r30["x7_max"] == pytest.approx(2e-3, rel=0.05)


@pytest.mark.invariant
def test_p2x7_reach_r7_3_is_non_quiescent_and_differs_modestly_from_hand_estimate():
    r3 = _reach(r7=3)
    assert not r3["quiescent"] and "non-quiescent" in r3["baseline_class"]
    assert r3["Mr0"] == pytest.approx(0.23, abs=0.01) and r3["Cy0"] == pytest.approx(0.46, abs=0.01)
    # Hand estimate used Nu_sup = 2.02 (Xi = 0.45, x7_max = 0.17). The reactive baseline
    # lowers Mp0 and hence a_0, so Nu_sup is smaller; this explains the ~5% difference.
    assert r3["Xi"] == pytest.approx(0.45, rel=0.05)
    assert r3["x7_max"] == pytest.approx(0.17, rel=0.08)
    assert r3["Nu_sup"] < 2.02


@pytest.mark.invariant
def test_surge_variant_does_not_activate_p2x7_at_r7_300():
    s300 = _reach(r7=300, a_S=100)
    assert s300["Nu_sup"] == pytest.approx(9.93, rel=0.01)
    assert s300["Xi"] == pytest.approx(0.022, rel=0.02)
    assert s300["x7_max"] < 1e-3  # NOT a meaningful P2X7 activation
    s30 = _reach(r7=30, a_S=100)
    assert s30["Xi"] == pytest.approx(0.22, rel=0.02)
    assert s30["x7_max"] == pytest.approx(0.046, rel=0.05)
    assert s30["x7_max"] > 20 * s300["x7_max"]


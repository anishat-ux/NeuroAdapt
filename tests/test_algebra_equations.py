"""Task 3 tests: algebraic relations and the ODE right-hand side.

Classes
    invariant   - failure indicates a code or mathematical error
    directional - LOCAL sign checks of partial derivatives (other state held fixed). They
                  test the implementation of individual couplings. They do NOT assert
                  that any emergent full-system outcome moves in a particular direction.
"""

import dataclasses
import math

import numpy as np
import pytest
from scipy.optimize import brentq

from neuroadapt_model import algebra
from neuroadapt_model.algebra import algebraics, cortical_drive, hill2, occupancy, pos, sigmoid
from neuroadapt_model.equations import rhs, rhs_terms
from neuroadapt_model.params import EPS_S, make_model_params
from neuroadapt_model.state import IDX, N_STATES

N1B = N2B = 0.2


def _rhs(x, mp, dv, eps=1.0, A=2.0):
    return np.array(rhs(x, eps, A, mp, dv, N1B, N2B))


def _alg(x, mp, dv, eps=1.0):
    return algebraics(x, eps, mp, dv, N1B, N2B)


def _fd(fn, mp, name, h=1e-6):
    """Central finite difference of fn(mp) with respect to parameter `name`."""
    v = getattr(mp, name)
    hp = h * max(1.0, abs(v))
    up = dataclasses.replace(mp, **{name: v + hp})
    dn = dataclasses.replace(mp, **{name: v - hp})
    return (fn(up) - fn(dn)) / (2 * hp)


# ---------------------------------------------------------------------------------------
# Elementary functions
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_pos_is_zero_below_zero_and_c1_at_zero():
    for x in (-5.0, -1e-3, 0.0):
        assert pos(x) == 0.0
    h = 1e-7
    assert pos(h) / h == pytest.approx(0.0, abs=1e-4)  # slope 0 at 0+
    assert pos(h) >= 0.0


@pytest.mark.invariant
def test_pos_formula_monotone_and_asymptote():
    xs = np.linspace(-1, 10, 400)
    ys = np.array([pos(x) for x in xs])
    assert np.all(np.diff(ys) >= -1e-15)  # non-decreasing
    assert pos(0.5) == pytest.approx(0.25 / (0.5 + EPS_S))
    assert pos(100.0) == pytest.approx(100.0 - EPS_S, rel=1e-3)
    assert all(pos(x) <= max(x, 0.0) + 1e-15 for x in xs)  # never exceeds the hard positive part


@pytest.mark.invariant
def test_sigmoid_logit_roundtrip_and_stability():
    for p in (0.01, 0.2, 0.5, 0.99):
        assert sigmoid(algebra.logit(p)) == pytest.approx(p)
    assert sigmoid(-800.0) == 0.0 or sigmoid(-800.0) < 1e-300
    assert sigmoid(800.0) == 1.0


@pytest.mark.invariant
def test_occupancy_and_hill_clip_negative_states():
    assert occupancy(-1.0, 0.5) == 0.0
    assert hill2(-3.0, 2.0) == 0.0
    assert 0.0 < occupancy(1.0, 0.5) < 1.0
    assert hill2(1.0, 450.0) == pytest.approx(1.0 / (450.0**2 + 1.0))


@pytest.mark.invariant
def test_cortical_drive_and_M_bias_scaling(mp):
    assert cortical_drive(0.0, 0.0, mp.mu_g, mp.mu_c, mp.c_cue) == 1.0
    assert cortical_drive(1.0, 0.0, mp.mu_g, mp.mu_c, mp.c_cue) == pytest.approx(1.0 + mp.c_cue)
    # M shifts BOTH tonic drive and cue gain.
    assert cortical_drive(0.0, 1.0, mp.mu_g, mp.mu_c, mp.c_cue) == pytest.approx(1.0 + mp.mu_g)
    assert cortical_drive(1.0, 1.0, mp.mu_g, mp.mu_c, mp.c_cue) == pytest.approx(
        (1 + mp.mu_g) * (1 + mp.c_cue * (1 + mp.mu_c))
    )
    # u stays nonnegative over the full allowed M range at the allowed coupling maxima.
    assert cortical_drive(0.0, -1.0, 0.5, 1.0, 2.0) >= 0.5
    assert cortical_drive(1.0, -1.0, 0.5, 1.0, 2.0) >= 0.0


# ---------------------------------------------------------------------------------------
# Algebraic outputs and RHS structure
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_algebraic_outputs_lie_in_unit_interval(mp, dv):
    rng = np.random.default_rng(12345)
    for _ in range(300):
        x = [
            1 + rng.uniform(0, 5), rng.uniform(0, 6), rng.uniform(0, 2), rng.uniform(0, 30),
            rng.uniform(0, 10), rng.uniform(0, 1), rng.uniform(0, 2), rng.uniform(0, 1.3),
            rng.uniform(0.3, 2), rng.uniform(0.3, 2), rng.uniform(0, 20), rng.uniform(0.15, 1),
        ]
        a = _alg(x, mp, dv, eps=rng.integers(0, 2))
        for name in ("a1", "a2a_n", "a2a_m", "y12", "x7", "c_hat", "S_hat", "s_DA"):
            assert 0.0 <= getattr(a, name) < 1.0, name
        for name in ("N1", "N2", "Nbar"):
            assert 0.0 < getattr(a, name) < 1.0, name
        assert a.P1 >= 0 and a.Q1 >= 0 and a.P2 >= 0 and a.Q2 >= 0
        assert a.Gamma > 0 and a.g_C > 0


@pytest.mark.invariant
def test_gamma_positive_over_allowed_gamma_range():
    # Gamma = 1 + gamma*(a2a_m - a2a_m0) > 0 for every a2a_m in [0,1) and every K_A2A_m.
    for K in (1.5, 3.0, 10.0):
        a2a0 = 1.0 / (K + 1.0)
        for gamma in (-0.5, 0.0, 1.0):
            for a2a in np.linspace(0.0, 0.999, 50):
                assert 1.0 + gamma * (a2a - a2a0) > 0.0


@pytest.mark.invariant
def test_rhs_equals_sum_of_terms_and_has_12_outputs(mp, dv, x_active):
    for eps in (0.0, 1.0):
        d = _rhs(x_active, mp, dv, eps=eps)
        assert d.shape == (N_STATES,)
        terms = rhs_terms(x_active, eps, 2.0, mp, dv, N1B, N2B)
        for i, key in enumerate([f"E{k}" for k in range(1, 13)]):
            assert sum(terms[key].values()) == pytest.approx(d[i], rel=1e-9, abs=1e-12), key


@pytest.mark.invariant
def test_clipping_does_not_change_stored_state_and_stays_finite(mp, dv):
    x = [1.0, -1e-9, 0.0, -1e-9, 1.0, -1e-12, -1e-12, 1.0, 1.0, 1.0, -1e-12, 1.0]
    x_copy = list(x)
    d = rhs(x, 0.0, 2.0, mp, dv, N1B, N2B)
    assert x == x_copy
    assert all(math.isfinite(v) for v in d)


# ---------------------------------------------------------------------------------------
# Class B: LOCAL mechanistic sign checks (other state held fixed)
# ---------------------------------------------------------------------------------------
@pytest.mark.directional
def test_dG_dt_decreases_with_V_G(mp, dv, x_active):
    g = _fd(lambda m: _rhs(x_active, m, dv)[IDX["G"]], mp, "V_G")
    assert g < 0.0


@pytest.mark.directional
def test_release_drive_decreases_with_eps_pre(mp, dv, x_active):
    g = _fd(lambda m: _alg(x_active, m, dv).r, mp, "eps_pre")
    assert g <= 0.0


@pytest.mark.directional
def test_N1_decreases_with_A1_postsynaptic_inhibition(mp, dv, x_active):
    g = _fd(lambda m: _alg(x_active, m, dv).N1, mp, "eps_A1")
    assert g <= 0.0


@pytest.mark.directional
def test_N2_increases_with_A2A_excitation(mp, dv, x_active):
    g = _fd(lambda m: _alg(x_active, m, dv).N2, mp, "eps_A2A")
    assert g >= 0.0


@pytest.mark.directional
def test_N1_increases_with_D1_facilitation_when_dopamine_elevated(mp, dv, x_active):
    assert _alg(x_active, mp, dv).d_tilde > 0
    assert _fd(lambda m: _alg(x_active, m, dv).N1, mp, "beta1") >= 0.0


@pytest.mark.directional
def test_N2_decreases_with_D2_inhibition_when_dopamine_elevated(mp, dv, x_active):
    assert _fd(lambda m: _alg(x_active, m, dv).N2, mp, "beta2") <= 0.0


@pytest.mark.directional
def test_A2A_antagonism_of_D2_raises_N2_when_dopamine_elevated(mp, dv, x_active):
    # omega reduces D2 signalling, so more omega gives more N2 (at fixed state).
    assert _fd(lambda m: _alg(x_active, m, dv).N2, mp, "omega") >= 0.0


@pytest.mark.directional
def test_ectonucleotidase_conversion_increases_with_microglial_sensing(mp, dv, x_active):
    # J_ect = k_E (1 + eps_M Mp) Nu with Mp proportional to s_M; at fixed Nu it rises with s_M.
    g = _fd(lambda m: rhs_terms(x_active, 1.0, 2.0, m, dv, N1B, N2B)["E4"]["ectonucleotidase"], mp, "s_M")
    assert g <= 0.0  # the term enters E4 with a minus sign: more conversion, more loss
    g_ad = _fd(lambda m: _rhs(x_active, m, dv)[IDX["Ad"]], mp, "s_M")
    assert g_ad >= 0.0  # and more adenosine production (xi > 0)


@pytest.mark.directional
def test_uptake_recovery_decreases_with_cytokine_suppression(mp, dv, x_active):
    assert _alg(x_active, mp, dv).c_hat > dv.c0_ref
    assert _fd(lambda m: _rhs(x_active, m, dv)[IDX["U"]], mp, "k_UC") <= 0.0


@pytest.mark.directional
def test_D1_potentiation_increases_with_kappa1(mp, dv, x_active):
    a = _alg(x_active, mp, dv)
    assert a.e1 > 0 and a.s_DA > 0 and x_active[IDX["W1"]] < mp.W_max
    assert _fd(lambda m: _rhs(x_active, m, dv)[IDX["W1"]], mp, "kappa1") >= 0.0


@pytest.mark.directional
def test_D2_depression_increases_with_lambda2(mp, dv, x_active):
    a = _alg(x_active, mp, dv)
    assert a.e2 >= 0 and x_active[IDX["W2"]] > mp.W_min
    assert _fd(lambda m: _rhs(x_active, m, dv)[IDX["W2"]], mp, "lambda2") <= 0.0


@pytest.mark.directional
def test_stress_repair_and_reserve_signs(mp, dv, x_active):
    assert _fd(lambda m: _rhs(x_active, m, dv)[IDX["S"]], mp, "kappa0") <= 0.0
    assert _fd(lambda m: _rhs(x_active, m, dv)[IDX["R"]], mp, "k_Ru") <= 0.0
    assert _fd(lambda m: _rhs(x_active, m, dv)[IDX["R"]], mp, "k_Rg") >= 0.0


@pytest.mark.directional
def test_open_loop_steady_glutamate_decreases_with_V_G(mp, dv):
    """Open loop: receptor occupancies and U held fixed, steady G is monotone in V_G."""
    a1 = occupancy(1.0, mp.K_A1)
    r = cortical_drive(1.0, 0.0, mp.mu_g, mp.mu_c, mp.c_cue) * (1 - mp.eps_pre * a1)

    def G_star(V_G):
        f = lambda G: dv.s_G * r - V_G * 1.0 * G / (mp.K_G + G) - mp.k_G * G
        return brentq(f, 0.0, 50.0)

    vals = [G_star(v) for v in (20.0, 40.0, 60.0, 80.0, 100.0)]
    assert all(b < a for a, b in zip(vals, vals[1:]))

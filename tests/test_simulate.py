"""Task 5 tests: protocol segmentation and the piecewise solver.

These test SOLVER MECHANICS and mathematical invariants. They deliberately do not assert
any particular full-system outcome (e.g. whether the Reference returns to baseline after
repeated input); that is an emergent property tracked separately.
"""

import dataclasses

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from neuroadapt_model.baseline import calibrate_reference
from neuroadapt_model.equations import rhs
from neuroadapt_model.params import SolverSettings, make_model_params, make_protocol
from neuroadapt_model.protocol import (
    build_segments,
    eps_at,
    pulse_windows,
    single_input_protocol,
)
from neuroadapt_model.simulate import check_bounds, simulate, simulate_no_input
from neuroadapt_model.state import IDX


@pytest.fixture(scope="module")
def ref():
    mp = make_model_params()
    cal = calibrate_reference(mp)
    return mp, cal, cal.baseline()


# ---------------------------------------------------------------------------------------
# Protocol segmentation
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_segments_are_contiguous_and_boundaries_are_exact():
    p = make_protocol({"n": 3, "T_int": 10.0, "tau_p": 0.5, "lead_in": 5.0, "T_rec": 60.0})
    segs = build_segments(p)
    assert segs[0].t0 == 0.0 and segs[-1].t1 == p.t_end
    for a, b in zip(segs, segs[1:]):
        assert a.t1 == b.t0
    on = [s for s in segs if s.eps == 1.0]
    assert [s.t0 for s in on] == [5.0, 15.0, 25.0]
    assert all(s.t1 - s.t0 == pytest.approx(0.5) for s in on)
    assert p.t_last_end == pytest.approx(25.5) and p.t_end == pytest.approx(85.5)


@pytest.mark.invariant
def test_eps_at_is_right_continuous():
    p = make_protocol({"n": 2, "T_int": 10.0, "tau_p": 1.0, "lead_in": 4.0})
    assert eps_at(p, 3.999) == 0 and eps_at(p, 4.0) == 1 and eps_at(p, 4.999) == 1
    assert eps_at(p, 5.0) == 0 and eps_at(p, 14.0) == 1


@pytest.mark.invariant
def test_pulse_windows_do_not_overlap_and_respect_w():
    p = make_protocol({"n": 4, "T_int": 24.0, "tau_p": 0.5})
    wins = pulse_windows(p, w=2.0)
    assert len(wins) == 4
    assert all(b > a for a, b in wins)
    assert wins[0][1] == pytest.approx(p.t0 + 0.5 + 2.0)
    assert all(wins[i][1] <= wins[i + 1][0] for i in range(3))


@pytest.mark.invariant
def test_single_input_protocol_matches_horizon():
    p = make_protocol()
    s = single_input_protocol(p)
    assert s.n == 1 and (s.A, s.tau_p, s.T_int, s.lead_in) == (p.A, p.tau_p, p.T_int, p.lead_in)
    assert s.t_end == pytest.approx(p.t_end)
    s2 = single_input_protocol(p, match_horizon=False)
    assert s2.t_end == pytest.approx(p.t0 + p.tau_p + p.T_rec)


# ---------------------------------------------------------------------------------------
# No-input and zero-input invariants
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_no_input_run_stays_at_baseline(ref):
    mp, cal, b = ref
    tr = simulate_no_input(mp, cal.derived, b, 500.0)
    scale = np.maximum(1.0, np.abs(np.array(b.x)))
    assert np.max(np.abs(tr.X - np.array(b.x)) / scale) < 1e-9


@pytest.mark.invariant
def test_zero_dopamine_and_zero_cue_leave_state_and_W_at_baseline(ref):
    mp, cal, b = ref
    mp0 = dataclasses.replace(mp, c_cue=0.0)
    cal0 = calibrate_reference(mp0)
    p = make_protocol({"A": 0.0, "n": 5})
    tr = simulate(mp0, cal0.derived, cal0.baseline(), p)
    base = np.array(cal0.baseline().x)
    assert np.max(np.abs(tr.X[:, IDX["W1"]] - 1.0)) < 1e-9
    assert np.max(np.abs(tr.X[:, IDX["W2"]] - 1.0)) < 1e-9
    assert np.max(np.abs(tr.X - base)) < 1e-9


# ---------------------------------------------------------------------------------------
# Bounds
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_bounds_hold_for_default_protocol(ref):
    mp, cal, b = ref
    tr = simulate(mp, cal.derived, b, make_protocol())
    assert check_bounds(tr) == []


@pytest.mark.invariant
def test_bounds_hold_under_extreme_valid_protocol_and_surge(ref):
    mp = make_model_params({"a_S": 100.0, "rho_A": 2.0, "psi2": 0.1, "r7": 30.0})
    cal = calibrate_reference(mp)
    assert not [v for v in cal.checks if v.severity == "error"]
    p = make_protocol({"A": 5.0, "tau_p": 4.0, "T_int": 24.0, "n": 14, "T_rec": 100.0})
    tr = simulate(mp, cal.derived, cal.baseline(), p)
    assert check_bounds(tr) == []


@pytest.mark.invariant
def test_D_follows_its_exact_first_order_response(ref):
    """E1 has the closed form D(t) = target + (D0 - target) exp(-t/tau_D) inside a segment."""
    mp, cal, b = ref
    p = make_protocol({"n": 1})
    tr = simulate(mp, cal.derived, b, p)
    t = p.t0 + 0.2
    expect = 1.0 + p.A * (1.0 - np.exp(-0.2 / mp.tau_D))
    assert tr.state_at(t)[0, IDX["D"]] == pytest.approx(expect, rel=1e-6)


# ---------------------------------------------------------------------------------------
# Reproducibility and identity
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_reproducibility_same_config_same_hash(ref):
    mp, cal, b = ref
    p = make_protocol()
    a = simulate(mp, cal.derived, b, p)
    c = simulate(mp, cal.derived, b, p)
    assert a.hash_exact() == c.hash_exact()
    assert a.hash_rounded() == c.hash_rounded()
    mp2 = dataclasses.replace(mp, V_G=mp.V_G * 1.01)
    cal2 = calibrate_reference(mp2)
    d = simulate(mp2, cal2.derived, cal2.baseline(), p)
    assert d.hash_exact() != a.hash_exact()


@pytest.mark.invariant
def test_identity_identical_parameters_give_bit_identical_output():
    p = make_protocol()
    outs = []
    for _ in range(2):  # separately constructed parameter objects and calibrations
        mp = make_model_params()
        cal = calibrate_reference(mp)
        outs.append(simulate(mp, cal.derived, cal.baseline(), p))
    assert np.array_equal(outs[0].t, outs[1].t)
    assert np.array_equal(outs[0].X, outs[1].X)
    assert outs[0].hash_exact() == outs[1].hash_exact()


# ---------------------------------------------------------------------------------------
# Piecewise integration consistency
# ---------------------------------------------------------------------------------------
def test_piecewise_matches_finely_resolved_unsegmented_integration(ref):
    mp, cal, b = ref
    p = make_protocol({"n": 2, "T_int": 6.0, "tau_p": 0.5, "lead_in": 2.0, "T_rec": 48.0})
    tr = simulate(mp, cal.derived, b, p, SolverSettings(rtol=1e-10, atol=1e-12))

    def f(t, y):
        return rhs(y, eps_at(p, t), p.A, mp, cal.derived, b.N1, b.N2)

    fine = solve_ivp(f, (0.0, p.t_end), np.array(b.x), method="DOP853", rtol=1e-10, atol=1e-12,
                     max_step=0.004, dense_output=True)
    assert fine.success
    for t in (p.t0 + 0.4, p.t0 + 3.0, p.t0 + 6.2, p.t_end):
        got = tr.state_at(t)[0]
        ref_state = fine.sol(t)
        scale = np.maximum(1.0, np.abs(ref_state))
        assert np.max(np.abs(got - ref_state) / scale) < 1e-5, t


@pytest.mark.invariant
def test_state_is_continuous_across_segment_boundaries(ref):
    mp, cal, b = ref
    p = make_protocol()
    tr = simulate(mp, cal.derived, b, p)
    for part_a, part_b in zip(tr.parts, tr.parts[1:]):
        assert part_a.seg.t1 == part_b.seg.t0
        assert np.allclose(part_a.y[:, -1], part_b.y[:, 0], atol=0, rtol=0)


def test_firing_rate_jumps_at_pulse_onset_because_eps_switches(ref):
    mp, cal, b = ref
    tr = simulate(mp, cal.derived, b, make_protocol({"n": 1}))
    onset = 24.0
    idx = np.where(tr.t == onset)[0]  # exact: segment boundaries are exact by construction
    assert len(idx) == 2  # both one-sided limits are stored at the boundary
    n1 = tr.series("N1")
    assert n1[idx[1]] > n1[idx[0]] + 0.05  # cue-driven jump (continuous states, discontinuous input)


def test_causality_single_and_repeated_agree_before_second_pulse(ref):
    mp, cal, b = ref
    p = make_protocol()
    rep = simulate(mp, cal.derived, b, p)
    sing = simulate(mp, cal.derived, b, single_input_protocol(p))
    t = p.t0 + p.T_int - 0.01
    d = np.abs(rep.state_at(t) - sing.state_at(t))
    assert d.max() < 1e-6


def test_solver_methods_agree_on_a_pulse_protocol(ref):
    mp, cal, b = ref
    p = make_protocol({"n": 2, "T_rec": 72.0})
    a = simulate(mp, cal.derived, b, p, SolverSettings(method="Radau", rtol=1e-9, atol=1e-11))
    c = simulate(mp, cal.derived, b, p, SolverSettings(method="LSODA", rtol=1e-9, atol=1e-11))
    ga, gc = a.state_at(p.t_end), c.state_at(p.t_end)
    assert np.max(np.abs(ga - gc) / np.maximum(1.0, np.abs(ga))) < 1e-6


@pytest.mark.invariant
def test_series_exposes_states_and_algebraics(ref):
    mp, cal, b = ref
    tr = simulate(mp, cal.derived, b, make_protocol({"n": 1}))
    for nm in ("G", "S", "N1", "N2", "Nbar", "a1", "x7"):
        assert tr.series(nm).shape == tr.t.shape
    with pytest.raises(KeyError):
        tr.series("nope")
    g = tr.sample(1.0, names=("N1",))
    assert g["N1"].shape == g["t"].shape and g["t"][-1] <= tr.t_end

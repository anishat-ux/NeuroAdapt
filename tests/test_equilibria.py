"""Task 8 tests: equilibria, saddles, basins, and stability of the FROZEN Reference.

Class A (mathematical) tests check residuals, classification and consistency. Tests marked
`emergent` RECORD frozen-Reference behaviour (two stable no-input equilibria and an index-1
saddle) as regression records; they are not biological claims.
"""

import dataclasses

import numpy as np
import pytest

from neuroadapt_model.baseline import calibrate_reference
from neuroadapt_model.equations import rhs
from neuroadapt_model.equilibria import (
    classify_eigs, classify_end, fate, feasible, find_equilibria, make_f, ray_threshold, saddle_manifold_test,
    scaled_distance, state_scales,
)
from neuroadapt_model.params import make_model_params, make_protocol
from neuroadapt_model.simulate import simulate
from neuroadapt_model.stability import eigen_summary, numerical_jacobian
from neuroadapt_model.state import IDX


@pytest.fixture(scope="module")
def ref():
    mp = make_model_params()
    cal = calibrate_reference(mp)
    base = np.array(cal.x0)
    seeds = [base]
    for n in (3, 4):
        p = make_protocol({"n": n, "T_rec": 400.0})
        tr = simulate(mp, cal.derived, cal.baseline(), p)
        seeds += [tr.state_at(p.t_last_end + t)[0] for t in (0.0, 0.1, 1.0, 5.0, 20.0, 100.0)]
    res = find_equilibria(mp, cal.derived, cal.N1, cal.N2, n_starts=300, seed=0, extra_starts=seeds)
    return mp, cal, res


@pytest.mark.invariant
def test_classify_eigs_logic():
    assert classify_eigs(np.array([-1.0, -2.0]))["kind"] == "stable node"
    assert classify_eigs(np.array([-1 + 1j, -1 - 1j, -3.0]))["kind"] == "stable focus"
    c = classify_eigs(np.array([-1.0, 0.5, -2.0]))
    assert c["kind"] == "saddle (index 1)" and c["n_unstable"] == 1
    assert classify_eigs(np.array([0.5, 0.2]))["kind"].startswith("unstable")
    assert classify_eigs(np.array([-1.0, 0.0]))["kind"] == "marginal"


@pytest.mark.invariant
def test_scaled_distance_and_feasibility():
    xe = np.array([1.0, 0.0, 2.0])
    assert scaled_distance(xe, xe) == 0.0
    assert scaled_distance([1.0, 1e-3, 2.0], xe) == pytest.approx(1.0)  # floor scale 1e-3 for a zero state
    mp = make_model_params()
    cal = calibrate_reference(mp)
    assert feasible(np.array(cal.x0), mp)
    bad = np.array(cal.x0)
    bad[IDX["Mr"]] = 1.5
    assert not feasible(bad, mp)


@pytest.mark.invariant
def test_all_found_equilibria_have_small_residuals_and_are_feasible(ref):
    mp, cal, res = ref
    f = make_f(mp, cal.derived, cal.N1, cal.N2)
    assert res["equilibria"], "no equilibria found"
    for e in res["equilibria"]:
        assert e.newton_state_error <= 1e-9
        assert e.abs_residual <= 1e-8
        assert np.max(np.abs(f(e.x))) <= 1e-8
        assert feasible(e.x, mp)
        es = eigen_summary(numerical_jacobian(f, e.x))
        assert classify_eigs(es["eigenvalues"])["kind"] == e.kind


@pytest.mark.emergent
def test_frozen_reference_has_two_stable_states_and_an_index_one_saddle(ref):
    """Regression record of the frozen Reference (emergent; not a biological claim)."""
    mp, cal, res = ref
    eqs = res["equilibria"]
    stable = [e for e in eqs if e.n_unstable == 0]
    saddles = [e for e in eqs if e.n_unstable >= 1]
    assert len(stable) == 2 and len(saddles) == 1 and saddles[0].n_unstable == 1
    low, high = sorted(stable, key=lambda e: e.x[IDX["S"]])
    assert low.x[IDX["S"]] == pytest.approx(0.0, abs=1e-9)
    assert high.x[IDX["S"]] == pytest.approx(38.47, rel=1e-3)
    assert low.max_real == pytest.approx(-0.02, abs=1e-6)
    # the baseline equilibrium found numerically is the analytic Reference baseline
    assert np.max(np.abs(low.x - np.array(cal.x0)) / np.maximum(1.0, np.abs(low.x))) < 1e-9


@pytest.mark.emergent
def test_saddle_unstable_manifold_connects_the_two_stable_states(ref):
    mp, cal, res = ref
    f = make_f(mp, cal.derived, cal.N1, cal.N2)
    stable = sorted([e for e in res["equilibria"] if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    sad = [e for e in res["equilibria"] if e.n_unstable == 1][0]
    mt = saddle_manifold_test(sad, f, {"low": stable[0].x, "high": stable[1].x})
    assert mt["connects_two_attractors"]
    assert set(mt["fates"].values()) == {"low", "high"}
    assert mt["unstable_eigenvalue"] > 0


@pytest.mark.invariant
def test_fate_is_deterministic_and_agrees_across_solvers(ref):
    mp, cal, res = ref
    f = make_f(mp, cal.derived, cal.N1, cal.N2)
    stable = sorted([e for e in res["equilibria"] if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    atts = {"low": stable[0].x, "high": stable[1].x}
    base = stable[0].x
    for alpha, expect in ((0.0, "low"), (1.0, "high")):
        x = base + alpha * (stable[1].x - base)
        labs = {fate(x, f, atts, method=m, rtol=r, atol=a)[0] for m, r, a in
                (("Radau", 1e-6, 1e-8), ("Radau", 1e-10, 1e-12), ("LSODA", 1e-8, 1e-10))}
        assert labs == {expect}


@pytest.mark.emergent
def test_three_pulse_transition_is_a_basin_transition(ref):
    """n=2 post-pulse state is in the baseline basin, n=3 in the high-stress basin (all solvers)."""
    mp, cal, res = ref
    f = make_f(mp, cal.derived, cal.N1, cal.N2)
    stable = sorted([e for e in res["equilibria"] if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    atts = {"low": stable[0].x, "high": stable[1].x}
    for n, expect in ((2, "low"), (3, "high")):
        p = make_protocol({"n": n, "T_rec": 50.0})
        x = simulate(mp, cal.derived, cal.baseline(), p).state_at(p.t_last_end)[0]
        for method in ("Radau", "LSODA", "BDF"):
            assert fate(x, f, atts, method=method)[0] == expect
    r2 = ray_threshold(simulate(mp, cal.derived, cal.baseline(), make_protocol({"n": 2, "T_rec": 50.0})).state_at(
        make_protocol({"n": 2}).t_last_end)[0], atts["low"], f, atts, "high", mp)
    r3 = ray_threshold(simulate(mp, cal.derived, cal.baseline(), make_protocol({"n": 3, "T_rec": 50.0})).state_at(
        make_protocol({"n": 3}).t_last_end)[0], atts["low"], f, atts, "high", mp)
    assert r2["alpha_star"] is not None and r2["alpha_star"] > 1.0  # inside the baseline basin
    assert r3["alpha_star"] is not None and r3["alpha_star"] < 1.0  # already beyond the boundary


@pytest.mark.emergent
def test_persistent_state_is_stationary_when_initialised_directly(ref):
    mp, cal, res = ref
    stable = sorted([e for e in res["equilibria"] if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    high = stable[1].x
    from neuroadapt_model.protocol import Segment
    from neuroadapt_model.simulate import simulate_segments

    tr = simulate_segments([Segment(0.0, 2000.0, 0.0)], 0.0, mp, cal.derived, cal.baseline(), x0=high)
    assert np.max(np.abs(tr.X - high) / np.maximum(1.0, np.abs(high))) < 1e-8


@pytest.mark.invariant
def test_classify_end_labels(ref):
    mp, cal, res = ref
    b = cal.baseline()
    p1 = make_protocol({"n": 1, "T_rec": 300.0})
    assert classify_end(mp, cal.derived, b, simulate(mp, cal.derived, b, p1).X[-1])["label"] == "recovered"
    p5 = make_protocol({"n": 5, "T_rec": 300.0})
    e = classify_end(mp, cal.derived, b, simulate(mp, cal.derived, b, p5).X[-1])
    assert e["label"] == "persistent" and e["S_end"] == pytest.approx(38.47, rel=1e-3)


@pytest.mark.invariant
def test_mr_cy_block_jacobian_matches_analytic_derivatives():
    """Analytic check of the Mr-Cy 2x2 block of the baseline Jacobian (class A)."""
    mp = make_model_params()
    cal = calibrate_reference(mp)
    f = make_f(mp, cal.derived, cal.N1, cal.N2)
    J = numerical_jacobian(f, np.array(cal.x0))
    iM, iC = IDX["Mr"], IDX["Cy"]
    Mr, Cy = cal.Mr0, cal.Cy0
    x7 = cal.occupancy["x7_0"]
    chat = Cy / (mp.K_c + Cy)
    dchat = mp.K_c / (mp.K_c + Cy) ** 2
    drive = mp.k_X7 * x7 + mp.k_Cy * chat  # S_hat = 0, Gamma = 1 at baseline
    d_MrMr = -drive - mp.k_off
    d_MrCy = (1 - Mr) * mp.k_Cy * dchat
    assert J[iM, iM] == pytest.approx(d_MrMr, rel=1e-4, abs=1e-8)
    assert J[iM, iC] == pytest.approx(d_MrCy, rel=1e-4, abs=1e-8)
    assert J[iC, iM] == pytest.approx(mp.q_M, rel=1e-6)
    assert J[iC, iC] == pytest.approx(-mp.k_C, rel=1e-6)


@pytest.mark.invariant
def test_stress_reserve_subsystem_is_monostable_for_fixed_input():
    """For fixed input Sigma, h(S) = kappa0 k_Rg S (K_S+S)/(k_Rg K_S + (k_Rg+k_Ru) S) is strictly increasing,
    so S-R alone has a unique equilibrium (class A, from the specification)."""
    mp = make_model_params()
    S = np.linspace(0.0, 200.0, 4001)
    a = mp.k_Rg * mp.K_S
    b = mp.k_Rg + mp.k_Ru
    h = mp.kappa0 * mp.k_Rg * S * (mp.K_S + S) / (a + b * S)
    assert np.all(np.diff(h) > 0)


@pytest.mark.invariant
def test_calibration_unchanged_by_the_three_diagnostic_variants():
    """k_UC, k_MS and sigma_G do not enter the Reference calibration, so zeroing them keeps the derived constants."""
    mp = make_model_params()
    ref = calibrate_reference(mp).derived
    for ch in ({"k_UC": 0.0}, {"k_MS": 0.0}, {"sigma_G": 0.0}, {"k_UC": 0.0, "k_MS": 0.0, "sigma_G": 0.0}):
        assert calibrate_reference(dataclasses.replace(mp, **ch)).derived == ref


@pytest.mark.invariant
def test_classify_end_regression_state_already_at_baseline_is_recovered(ref):
    """Regression: a run that has fully recovered (end state already inside the tolerance band)
    must be 'recovered'; the terminal event cannot fire when the state starts inside the band."""
    mp, cal, res = ref
    b = cal.baseline()
    assert classify_end(mp, cal.derived, b, np.array(b.x))["label"] == "recovered"
    # a near-baseline state (inside the band) and a long fully-recovered single-pulse run
    near = np.array(b.x) * (1.0 + 1e-7)
    assert classify_end(mp, cal.derived, b, near)["label"] == "recovered"
    p = make_protocol({"n": 1, "T_rec": 1200.0})
    tr = simulate(mp, cal.derived, b, p)
    assert classify_end(mp, cal.derived, b, tr.X[-1])["label"] == "recovered"


@pytest.mark.invariant
def test_fate_initial_state_inside_an_attractor_band_returns_immediately(ref):
    mp, cal, res = ref
    f = make_f(mp, cal.derived, cal.N1, cal.N2)
    stable = sorted([e for e in res["equilibria"] if e.n_unstable == 0], key=lambda e: e.x[IDX["S"]])
    atts = {"low": stable[0].x, "high": stable[1].x}
    assert fate(stable[0].x, f, atts) == ("low", 0.0)
    assert fate(stable[1].x, f, atts) == ("high", 0.0)

"""Task 6 tests: scenarios, condition baselines, 2x2 builder.

Class A invariants unless marked otherwise. Nothing here asserts that an altered condition
fares better or worse than the Reference.
"""

import dataclasses

import numpy as np
import pytest

from neuroadapt_model.algebra import algebraics, cortical_drive
from neuroadapt_model.baseline import calibrate_reference, solve_condition_baseline
from neuroadapt_model.params import make_model_params, replace_params
from neuroadapt_model.scenarios import (
    CELL_LABELS,
    DISCLAIMER,
    PRESETS,
    Scenario,
    apply_scenario,
    build_2x2,
    build_condition,
)
from neuroadapt_model.simulate import simulate_no_input
from neuroadapt_model.state import IDX, ConditionBaseline


@pytest.fixture(scope="module")
def ref():
    mp = make_model_params()
    return mp, calibrate_reference(mp)


# ------------------------------------------------------------------------- scenarios
@pytest.mark.invariant
def test_scenario_multipliers_and_directions():
    assert Scenario("G1").multipliers() == {"V_G": pytest.approx(0.7)}
    assert Scenario("G1", "increase").multipliers() == {"V_G": pytest.approx(1 / 0.7)}
    m = Scenario("G2").multipliers()
    assert m == {"k_X7": 1.5, "k_Cy": 1.5}
    assert Scenario("G2", "reduce").multipliers()["k_X7"] == pytest.approx(1 / 1.5)
    assert Scenario("G3").multipliers() == {"s_M": pytest.approx(0.7)}
    assert Scenario("G4").multipliers() == {"phi_Ca": 1.5}
    assert Scenario("G5", custom={"V_G": 0.9, "s_M": 1.1}).multipliers() == {"V_G": 0.9, "s_M": 1.1}
    assert Scenario("G1", magnitude=2.0, direction="reduce").multipliers() == {"V_G": 0.5}


@pytest.mark.invariant
def test_scenario_validation():
    with pytest.raises(ValueError):
        Scenario("G1", magnitude=0.5).multipliers()  # ratio must be >= 1
    with pytest.raises(ValueError):
        Scenario("G1", direction="sideways").multipliers()
    with pytest.raises(ValueError):
        Scenario("G9").multipliers()


def test_scenarios_are_labelled_hypothetical_not_bipolar_profiles():
    assert "Hypothetical" in DISCLAIMER and "not an established bipolar disorder profile" in DISCLAIMER
    for p in PRESETS:
        assert "Hypothetical parameter perturbation" in Scenario(p, custom={"V_G": 1.0} if p == "G5" else None).describe()


@pytest.mark.invariant
def test_apply_scenario_scales_only_named_parameters(ref):
    mp, _ = ref
    alt = apply_scenario(mp, Scenario("G2"))
    for f in dataclasses.fields(mp):
        a, b = getattr(mp, f.name), getattr(alt, f.name)
        if f.name in ("k_X7", "k_Cy"):
            assert b == pytest.approx(1.5 * a)
        else:
            assert a == b


# ---------------------------------------------------------------------- identity / baselines
@pytest.mark.invariant
def test_identity_condition_returns_exact_reference_baseline(ref):
    mp, cal = ref
    c = build_condition(mp, cal, "identity", scenario=Scenario("G1", magnitude=1.0))
    assert c.baseline_result.baseline_class == "identical_to_reference"
    assert c.baseline.x == cal.baseline().x
    assert (c.baseline.N1, c.baseline.N2) == (cal.N1, cal.N2)


@pytest.mark.invariant
def test_baseline_is_continuous_in_parameters(ref):
    mp, cal = ref
    mp2 = dataclasses.replace(mp, V_G=mp.V_G * (1 + 1e-9))
    res = solve_condition_baseline(mp, cal, mp2)
    assert res.status == "ok"
    assert np.max(np.abs(np.array(res.baseline.x) - np.array(cal.x0))) < 1e-6


ALL_BUILDS = [(p, d, M) for p in ("G1", "G2", "G3", "G4") for d in ("reduce", "increase") for M in (0.5, -0.5)]
KNOWN_NO_LOW_STRESS_BASELINE = {("G1", "reduce", 0.5, "c11")}  # documented finding, see report


@pytest.fixture(scope="module")
def all_cells(ref):
    mp, cal = ref
    return {(p, d, M): build_2x2(mp, cal, M, Scenario(p, d)) for p, d, M in ALL_BUILDS}


@pytest.mark.invariant
def test_accepted_baselines_meet_acceptance_criteria(all_cells):
    n_ok = 0
    for key, cells in all_cells.items():
        for cell, c in cells.items():
            r = c.baseline_result
            if r.status != "ok":
                continue
            n_ok += 1
            if r.baseline_class != "identical_to_reference":
                assert r.newton_state_error <= 1e-10, (key, cell)
                assert r.max_real_eig < 0.0, (key, cell)
                assert r.integration_drift < 1e-6, (key, cell)
    assert n_ok >= 28


def test_not_ok_conditions_are_exactly_the_documented_case(all_cells):
    not_ok = {(*k, cell) for k, cells in all_cells.items() for cell, c in cells.items()
              if c.baseline_result.status != "ok"}
    assert not_ok == KNOWN_NO_LOW_STRESS_BASELINE
    r = all_cells[("G1", "reduce", 0.5)]["c11"].baseline_result
    assert r.baseline_class == "no_stable_baseline"
    assert any("continuation failed" in n for n in r.notes)


@pytest.mark.invariant
def test_own_baseline_rates_match_state(all_cells, ref):
    mp, cal = ref
    for cells in all_cells.values():
        for c in cells.values():
            if c.baseline_result.status != "ok":
                continue
            a = algebraics(c.baseline.x, 0.0, c.mp, cal.derived, 1.0, 1.0)
            assert c.baseline.N1 == pytest.approx(a.N1, abs=1e-14)
            assert c.baseline.N2 == pytest.approx(a.N2, abs=1e-14)


@pytest.mark.invariant
def test_derived_constants_are_not_recomputed_for_altered_conditions(all_cells, ref):
    """Altered conditions reuse the Reference calibration, so their baselines can shift."""
    mp, cal = ref
    c = all_cells[("G1", "reduce", 0.5)]["c01"]  # glia altered, M reference
    assert c.baseline_result.status == "ok"
    assert c.baseline.x[IDX["G"]] != pytest.approx(1.0, abs=1e-3)  # shifted baseline


@pytest.mark.invariant
def test_M_bias_changes_tonic_drive_and_baseline(ref):
    mp, cal = ref
    up = build_condition(mp, cal, "M+", M=0.5)
    dn = build_condition(mp, cal, "M-", M=-0.5)
    assert cortical_drive(0.0, 0.5, mp.mu_g, mp.mu_c, mp.c_cue) == pytest.approx(1 + mp.mu_g * 0.5)
    assert up.baseline.x[IDX["G"]] != pytest.approx(1.0, abs=1e-3)
    assert dn.baseline.x[IDX["G"]] != pytest.approx(1.0, abs=1e-3)
    assert up.baseline.x[IDX["G"]] != dn.baseline.x[IDX["G"]]


@pytest.mark.invariant
def test_no_W_drift_without_input_in_accepted_conditions(all_cells, ref):
    mp, cal = ref
    for cells in all_cells.values():
        for c in cells.values():
            if c.baseline_result.status != "ok":
                continue
            tr = simulate_no_input(c.mp, cal.derived, c.baseline, 500.0)
            for w in ("W1", "W2"):
                assert np.max(np.abs(tr.X[:, IDX[w]] - c.baseline.x[IDX[w]])) < 1e-9


def test_2x2_has_four_labelled_cells_sharing_one_calibration(ref):
    mp, cal = ref
    cells = build_2x2(mp, cal, 0.5, Scenario("G3"))
    assert tuple(cells) == ("c00", "c10", "c01", "c11")
    assert cells["c00"].baseline_result.baseline_class == "identical_to_reference"
    assert cells["c00"].name == CELL_LABELS["c00"]
    assert cells["c10"].M == 0.5 and cells["c01"].M == 0.0 and cells["c11"].M == 0.5
    assert cells["c10"].scenario is None and cells["c01"].scenario.preset == "G3"


# ----------------------------------------------------------------- persistent plasticity
@pytest.mark.invariant
def test_persistent_plasticity_variant_is_marginal_not_strictly_stable():
    mp = make_model_params({"inv_tau_W1": 0.0, "inv_tau_W2": 0.0})
    cal = calibrate_reference(mp)
    c = build_condition(mp, cal, "persistent M+", M=0.3)
    r = c.baseline_result
    assert r.status == "ok"
    assert any("persistent plasticity" in n for n in r.notes)
    assert r.max_real_eig < 0.0  # off-W eigenvalues strictly negative
    # Non-unique no-input equilibrium. Structure of the continuum (a finding, not a bug):
    #  * W2 (psi2 = 0): displaced W2 stays displaced on BOTH sides (zero mode).
    #  * W1 below its baseline stays displaced (no activity above baseline, so no depression).
    #  * W1 above its baseline raises N1 above its own baseline, and the D1 rule depresses
    #    activity without dopamine, so W1 relaxes back toward baseline: one-sided continuum.
    from neuroadapt_model.protocol import Segment
    from neuroadapt_model.simulate import simulate_segments

    def end_W(key, value):
        x0 = list(c.baseline.x)
        x0[IDX[key]] = value
        tr = simulate_segments([Segment(0.0, 300.0, 0.0)], 0.0, c.mp, cal.derived, c.baseline, x0=x0)
        return tr.X[-1, IDX[key]]

    for v in (0.9, 1.1):
        assert end_W("W2", v) == pytest.approx(v, abs=1e-9)
    assert end_W("W1", 0.9) == pytest.approx(0.9, abs=1e-9)
    w1_hi = end_W("W1", 1.1)
    assert 1.0 < w1_hi < 1.1  # relaxes toward (but is slowed near) the baseline
    tr0 = simulate_no_input(c.mp, cal.derived, c.baseline, 300.0)
    assert tr0.X[-1, IDX["W1"]] == pytest.approx(1.0, abs=1e-9)

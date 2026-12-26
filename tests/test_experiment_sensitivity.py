"""Tasks 9-10 tests: experiment runner, sensitivity sampling/PRCC, convergence logic, reproducibility.

Class A unless marked. None of these tests asserts that an altered condition is better or worse.
"""

import json
import math
from pathlib import Path

import numpy as np
import pytest
import scipy

from neuroadapt_model.baseline import calibrate_reference
from neuroadapt_model.convergence import ACCEPT_REL, compare_flat, run_flat, solver_for
from neuroadapt_model.experiment import contrasts, run_2x2, run_cell
from neuroadapt_model.outcomes import OUTCOME_SPECS, effects_2x2
from neuroadapt_model.params import AnalysisSettings, SolverSettings, make_model_params, make_protocol
from neuroadapt_model.registry import REGISTRY
from neuroadapt_model.scenarios import CELLS, Scenario, build_condition
from neuroadapt_model.sensitivity import (
    EXCLUDE, classify_sample, lhs, prcc, sample_vectors, sampled_specs, unit_to_value,
)
from neuroadapt_model.simulate import simulate

ROOT = Path(__file__).resolve().parents[1]
FAST = SolverSettings(rtol=1e-6, atol=1e-8)


@pytest.fixture(scope="module")
def ref():
    mp = make_model_params()
    return mp, calibrate_reference(mp)


# ---------------------------------------------------------------------------- experiment runner
@pytest.fixture(scope="module")
def exp(ref):
    mp, cal = ref
    return run_2x2(mp, cal, 0.5, Scenario("G3"), make_protocol({"n": 2, "T_rec": 336.0}), FAST,
                   AnalysisSettings(), keep_outcomes=True)


@pytest.mark.invariant
def test_2x2_runs_four_cells_with_the_same_protocol(exp):
    assert tuple(exp["cells"]) == CELLS
    p = exp["protocol"]
    for c in CELLS:
        assert exp["cells"][c]["baseline_status"] == "ok"
        assert "repeated" in exp["cells"][c] and "single" in exp["cells"][c]
    assert exp["cells"]["c00"]["baseline_class"] == "identical_to_reference"
    assert p.n == 2


@pytest.mark.invariant
def test_main_effects_follow_from_the_cell_values(exp):
    for name in ("S_AUC", "W1_D_max", "peak_N1_max"):
        y = {c: exp["cells"][c]["repeated"][name] for c in CELLS}
        e = exp["contrasts"]["effects"][name]
        assert e["M"] == pytest.approx(0.5 * ((y["c10"] - y["c00"]) + (y["c11"] - y["c01"])))
        assert e["glia"] == pytest.approx(0.5 * ((y["c01"] - y["c00"]) + (y["c11"] - y["c10"])))
        assert e["interaction"] == pytest.approx(y["c11"] - y["c10"] - y["c01"] + y["c00"])


@pytest.mark.invariant
def test_raw_differences_are_always_reported_and_bands_present(exp):
    cl = exp["contrasts"]["classification"]
    assert set(cl) == set(OUTCOME_SPECS)
    for name, per in cl.items():
        for c in ("c10", "c01", "c11"):
            entry = per[c]
            if "label" in entry:  # no stable baseline
                continue
            assert set(entry) == {"0.01", "0.05", "0.1"}
            for band in entry.values():
                assert "delta" in band  # raw difference always shown (None only for censored times)


@pytest.mark.invariant
def test_identity_scenario_gives_identical_cells(ref):
    """Identity test through the whole experiment: magnitude-1 glia and M_alt = reference M reproduce c00 exactly."""
    mp, cal = ref
    r = run_2x2(mp, cal, mp.M, Scenario("G1", magnitude=1.0), make_protocol({"n": 2, "T_rec": 336.0}), FAST, AnalysisSettings())
    for c in CELLS:
        for o in ("S_AUC", "peak_N1_max", "W1_D_max", "rec_overall"):
            assert r["cells"][c]["repeated"][o] == r["cells"]["c00"]["repeated"][o]
        assert r["cells"][c]["end_repeated"]["label"] == r["cells"]["c00"]["end_repeated"]["label"]
    eff = r["contrasts"]["effects"]["S_AUC"]
    assert eff["M"] == 0.0 and eff["glia"] == 0.0 and eff["interaction"] == 0.0


@pytest.mark.invariant
def test_single_and_repeated_use_matched_horizons(exp):
    tr_s, tr_r = exp["cells"]["c00"]["traj_single"], exp["cells"]["c00"]["traj_repeated"]
    assert tr_s.t_end == pytest.approx(tr_r.t_end)
    assert tr_s.protocol.n == 1 and tr_r.protocol.n == 2


def test_effects_are_none_when_a_cell_has_no_baseline():
    assert effects_2x2(1.0, 2.0, None, 3.0)["interaction"] is None


# ---------------------------------------------------------------------------- sampling
@pytest.mark.invariant
def test_sampler_honours_ranges_scales_and_exclusions():
    ss = sampled_specs()
    assert not ({s.name for s in ss} & EXCLUDE)
    assert all(s.scale != "fixed" and s.value_class != "D" for s in ss)
    vecs = sample_vectors(300, seed=5)
    for s in ss:
        vals = np.array([v[s.name] for v in vecs])
        lo, hi = s.sample_range
        assert vals.min() >= lo - 1e-12 and vals.max() <= hi + 1e-12, s.name
    # log-scaled parameters are log-uniform: the median is the geometric mean, not the arithmetic one
    s = REGISTRY["k_G"]
    med = np.median([v["k_G"] for v in vecs])
    assert med == pytest.approx(math.sqrt(s.sample_range[0] * s.sample_range[1]), rel=0.1)


@pytest.mark.invariant
def test_a_S_zero_lower_bound_uses_log1p_transform():
    s = REGISTRY["a_S"]
    assert unit_to_value(0.0, s) == pytest.approx(0.0)
    assert unit_to_value(1.0, s) == pytest.approx(20.0)
    assert unit_to_value(1.0, s, surge=True) == pytest.approx(100.0)
    assert 0.0 < unit_to_value(0.5, s) < 10.0 * 1.0  # skewed toward small values on the log1p scale


@pytest.mark.invariant
def test_sampling_is_reproducible_and_seed_dependent():
    a, b, c = sample_vectors(20, 7), sample_vectors(20, 7), sample_vectors(20, 8)
    assert a == b and a != c


@pytest.mark.invariant
def test_classification_counts_sum_and_reasons_reported():
    vecs = sample_vectors(400, seed=3)
    classes = [classify_sample(v) for v in vecs]
    assert len(classes) == 400
    labels = {c.label for c in classes}
    assert labels <= {"valid_quiescent", "valid_non_quiescent", "rejected_calibration", "rejected_params"}
    for c in classes:
        if c.label.startswith("rejected"):
            assert c.reasons  # never silently dropped
    assert "valid_quiescent" in labels and "rejected_calibration" in labels


@pytest.mark.invariant
def test_known_invalid_vector_is_rejected_for_the_stated_reason():
    c = classify_sample({"f_conv": 0.9, "k_Ad": 30.0, "k_E": 2.0, "eps_M": 0.0})
    assert c.label == "rejected_calibration" and "xi" in c.reasons
    c = classify_sample({"r7": 3.0, "C_S": 0.1})
    assert c.label == "rejected_calibration" and "C_S" in c.reasons


@pytest.mark.invariant
def test_prcc_recovers_a_known_monotone_relation_and_ignores_noise():
    rng = np.random.default_rng(0)
    X = rng.uniform(size=(400, 4))
    y = X[:, 0] ** 3 - 2.0 * X[:, 1] + 0.01 * rng.normal(size=400)  # monotone in x0 (+), x1 (-)
    r = prcc(X, y)
    assert r[0] > 0.8 and r[1] < -0.8
    assert abs(r[2]) < 0.2 and abs(r[3]) < 0.2
    y2 = y.copy()
    y2[:20] = np.nan  # non-finite rows are dropped
    assert np.all(np.isfinite(prcc(X, y2)))
    assert np.all(np.isnan(prcc(X[:3], y[:3])))  # too few rows


# ---------------------------------------------------------------------------- convergence logic
@pytest.mark.invariant
def test_compare_flat_flags_censoring_mismatch_and_uses_relative_error():
    a = {k: 1.0 for k in OUTCOME_SPECS}
    b = dict(a)
    assert compare_flat(a, b)["acceptable"]
    b["S_AUC"] = 1.0005  # 5e-4 relative: below the 1e-3 acceptance
    assert compare_flat(b, a)["acceptable"]
    b["S_AUC"] = 1.01
    c = compare_flat(b, a)
    assert not c["acceptable"] and c["worst_outcome"] == "S_AUC"
    d = dict(a)
    d["rec_overall"] = None
    cm = compare_flat(d, a)
    assert not cm["acceptable"] and "rec_overall" in cm["censor_mismatch"]
    assert ACCEPT_REL == 1e-3


def test_coarse_tolerance_meets_outcome_acceptance_on_a_real_run(ref):
    mp, cal = ref
    b0 = cal.baseline()
    p = make_protocol({"n": 2, "T_rec": 336.0})
    tight = run_flat(mp, cal.derived, b0, b0, p, SolverSettings(rtol=1e-10, atol=1e-12))
    for rtol in (1e-4, 1e-6):
        r = run_flat(mp, cal.derived, b0, b0, p, solver_for("Radau", rtol))
        assert compare_flat(r["flat"], tight["flat"])["acceptable"], rtol


# ---------------------------------------------------------------------------- reproducibility
def test_reference_five_pulse_hash_matches_the_preserved_record(ref):
    rec_path = ROOT / "experiments" / "Reference_five_pulse_persistent_state.json"
    if not rec_path.exists():
        pytest.skip("preserved record not yet generated (run scripts/run_experiments.py)")
    rec = json.loads(rec_path.read_text())
    mp, cal = ref
    tr = simulate(mp, cal.derived, cal.baseline(), make_protocol({"n": 5, "T_rec": 168.0}), SolverSettings())
    assert tr.hash_rounded() == rec["hash_rounded"]  # portable (rounded) hash
    for k, v in rec["end_state"].items():
        assert tr.X[-1][list(rec["end_state"]).index(k)] == pytest.approx(v, rel=1e-6, abs=1e-9)
    assert rec["name"] == "Reference_five_pulse_persistent_state"
    assert "NOT evidence" in rec["note"]

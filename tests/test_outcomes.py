"""Task 7 tests: outcome definitions.

Synthetic trajectories with known analytic answers test the recovery, censoring, floor and
ratio-restriction logic independently of the ODE model. Tests marked `emergent` record the
frozen Reference behaviour; they are regression records, not biological claims.
"""

import dataclasses
import math

import numpy as np
import pytest

from neuroadapt_model.baseline import calibrate_reference
from neuroadapt_model.outcomes import (
    OUTCOME_SPECS,
    classify_difference,
    compare_repeated_single,
    compute_outcomes,
    effects_2x2,
    flatten,
    window_samples,
)
from neuroadapt_model.params import AnalysisSettings, SolverSettings, make_model_params, make_protocol
from neuroadapt_model.protocol import build_segments, single_input_protocol
from neuroadapt_model.simulate import SegmentSolution, Trajectory, simulate
from neuroadapt_model.state import IDX, N_STATES


@pytest.fixture(scope="module")
def ref():
    mp = make_model_params()
    cal = calibrate_reference(mp)
    return mp, cal, cal.baseline()


class FakeSol:
    """Vectorised analytic stand-in for scipy's OdeSolution."""

    def __init__(self, fn):
        self.fn = fn

    def __call__(self, t):
        a = np.asarray(t, dtype=float)
        if a.ndim == 0:
            return self.fn(a[None])[:, 0]
        return self.fn(a)


def synthetic(ref, devs, protocol):
    """Trajectory whose states are baseline + analytic deviations devs[var](t)."""
    mp, cal, b = ref
    base = np.array(b.x)

    def fn(t):
        X = np.tile(base[:, None], (1, t.size))
        for var, f in devs.items():
            X[IDX[var]] += f(t)
        return X

    parts = []
    for seg in build_segments(protocol):
        tt = np.linspace(seg.t0, seg.t1, 5)
        parts.append(SegmentSolution(seg, tt, fn(tt), FakeSol(fn), 0))
    return Trajectory(parts, protocol.A, mp, cal.derived, b, SolverSettings(), protocol)


def proto(**kw):
    base = {"n": 1, "lead_in": 24.0, "T_int": 24.0, "tau_p": 0.5, "T_rec": 168.0}
    base.update(kw)
    return make_protocol(base)


def ramp_then_decay(amp, tau, p):
    """0 before the pulse, rising linearly during it, then amp*exp(-(t-t_L)/tau)."""
    t0, tL = p.t0, p.t_last_end

    def f(t):
        up = np.clip((t - t0) / (tL - t0), 0.0, 1.0) * amp
        return np.where(t < tL, up, amp * np.exp(-(t - tL) / tau))

    return f


# ---------------------------------------------------------------------------------------
# Recovery
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_exponential_recovery_time_matches_analytic(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 10.0, p)}, p)
    out = compute_outcomes(tr, b, b)
    r = out["recovery_primary"]["per_variable"]["S"]
    # tolerance = max(0.05 * s_x, floor) with s_x = peak excursion 1.0 -> 0.05
    assert r["censored"] is False and r["unperturbed"] is False
    assert r["s_x"] == pytest.approx(1.0, rel=1e-6) and r["tol"] == pytest.approx(0.05)
    assert r["t_rec"] == pytest.approx(-10.0 * math.log(0.05), abs=2e-3)
    ov = out["recovery_primary"]["overall"]
    assert ov["limiting_variable"] == "S" and ov["t_rec"] == pytest.approx(r["t_rec"], abs=2e-3)
    for f_key, expect in (("0.01", -10 * math.log(0.01)), ("0.1", -10 * math.log(0.1))):
        rr = out["recovery"]["peak_excursion"][f_key]["per_variable"]["S"]
        assert rr["t_rec"] == pytest.approx(expect, abs=2e-3)


@pytest.mark.invariant
def test_unperturbed_variables_are_flagged_and_zero(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 10.0, p)}, p)
    per = compute_outcomes(tr, b, b)["recovery_primary"]["per_variable"]
    for v in ("G", "U", "W1", "W2", "Mr", "Cy"):
        assert per[v]["unperturbed"] is True and per[v]["t_rec"] == 0.0


@pytest.mark.invariant
def test_non_monotone_recovery_requires_the_confirmation_interval(ref):
    mp, cal, b = ref
    p = proto()
    tL = p.t_last_end

    def dev(t):
        base = np.where(t < tL, np.clip((t - p.t0) / (tL - p.t0), 0, 1), np.exp(-(t - tL) / 10.0))
        bump = np.where(t > tL, 0.3 * np.exp(-(((t - tL) - 45.0) / 2.0) ** 2), 0.0)
        return base + bump

    tr = synthetic(ref, {"S": dev}, p)
    got = compute_outcomes(tr, b, b)["recovery_primary"]["per_variable"]["S"]
    # independent brute force on a very fine grid: earliest t with no violation in [t, t+24]
    tt = np.arange(tL, tr.t_end + 1e-9, 0.002)
    d = np.abs(dev(tt))
    tol = max(0.05 * d.max(), 1e-3)
    viol = d > tol
    n = int(round(24.0 / 0.002))
    cs = np.concatenate([[0], np.cumsum(viol)])
    first = next(i for i in range(0, len(tt) - n) if cs[i + n + 1] - cs[i] == 0)
    assert got["t_rec"] == pytest.approx(tt[first] - tL, abs=0.06)
    assert got["t_rec"] > 30.0  # NOT the early (unconfirmed) crossing near 30 h


@pytest.mark.invariant
def test_never_recovered_is_right_censored_not_nan_not_trec(ref):
    mp, cal, b = ref
    p = proto()
    tL = p.t_last_end
    tr = synthetic(ref, {"S": lambda t: np.where(t < tL, np.clip((t - p.t0) / (tL - p.t0), 0, 1), 1.0)}, p)
    out = compute_outcomes(tr, b, b)
    r = out["recovery_primary"]["per_variable"]["S"]
    assert r["censored"] is True and r["t_rec"] is None
    assert r["remaining_fraction"] == pytest.approx(1.0)
    assert r["lower_bound"] == pytest.approx(p.T_rec - 24.0)
    ov = out["recovery_primary"]["overall"]
    assert ov["censored"] is True and ov["t_rec"] is None and "S" in ov["unrecovered"]
    assert flatten(out)["rec_overall"] is None  # never NaN, never T_rec


@pytest.mark.invariant
def test_confirmation_interval_longer_than_window_cannot_confirm(ref):
    mp, cal, b = ref
    p = proto(T_rec=48.0)
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 3.0, p)}, p)
    an = dataclasses.replace(AnalysisSettings(), T_conf=60.0)
    out = compute_outcomes(tr, b, b, an)
    assert out["recovery_primary"]["per_variable"]["S"]["censored"] is True


@pytest.mark.invariant
def test_residual_fraction_not_computed_below_floor(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 10.0, p), "G": lambda t: 1e-5 * np.ones_like(t)}, p)
    res = compute_outcomes(tr, b, b)["residual"]
    assert res["G"]["fraction_of_peak_excursion"] is None
    assert "not computed" in res["G"]["fraction_note"]
    assert res["S"]["fraction_of_peak_excursion"] is not None
    assert res["S"]["fraction_note"] is None


@pytest.mark.invariant
def test_stress_and_synaptic_definitions_on_known_signals(ref):
    mp, cal, b = ref
    p = proto()
    tL = p.t_last_end
    tr = synthetic(ref, {
        "S": lambda t: np.where((t > 30) & (t < 40), 2.0, 0.0),
        "W1": lambda t: np.where(t > 50, -0.2, 0.0) + np.where((t > 30) & (t < 40), 0.1, 0.0),
        "W2": lambda t: -0.3 * np.ones_like(t) * (t > 60),
    }, p)
    out = compute_outcomes(tr, b, b)
    assert out["S_peak"] == pytest.approx(2.0)
    assert out["S_AUC"] == pytest.approx(2.0 * 10.0, rel=0.02)
    w1, w2 = out["synaptic"]["W1"], out["synaptic"]["W2"]
    assert w1["D_pos"] == pytest.approx(0.1) and w1["D_neg"] == pytest.approx(0.2)
    assert w1["D_max"] == pytest.approx(0.2) and w1["signed_at_max"] == pytest.approx(-0.2)
    assert w2["D_neg"] == pytest.approx(0.3) and w2["D_pos"] == pytest.approx(0.0)
    assert w2["at_end"] == pytest.approx(-0.3)


@pytest.mark.invariant
def test_positive_excursion_ignores_negative_deviations(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": lambda t: -0.5 * np.ones_like(t)}, p)  # below baseline everywhere
    out = compute_outcomes(tr, b, b)
    assert out["S_peak"] == 0.0 and out["S_AUC"] == 0.0
    assert out["S_res"] == pytest.approx(-0.5)  # signed residual still reported


# ---------------------------------------------------------------------------------------
# Classification, ratios, 2x2 effects
# ---------------------------------------------------------------------------------------
@pytest.mark.invariant
def test_classify_difference_bands_and_labels(ref):
    mp = ref[0]
    an = AnalysisSettings()
    # S_peak has convention worse_if_higher, y_ref = 10 -> band(5%) = 0.5
    c = classify_difference("S_peak", 10.4, 10.0, mp, an, f_band=0.05)
    assert c["label"] == "neutral" and c["delta"] == pytest.approx(0.4)
    assert classify_difference("S_peak", 10.6, 10.0, mp, an, f_band=0.05)["label"] == "worse"
    assert classify_difference("S_peak", 9.4, 10.0, mp, an, f_band=0.05)["label"] == "better"
    # the three neutral bands
    labels = [classify_difference("S_peak", 10.3, 10.0, mp, an, f_band=f)["label"] for f in (0.01, 0.05, 0.10)]
    assert labels == ["worse", "neutral", "neutral"]
    # peak firing has NO better/worse convention
    assert classify_difference("peak_N1_max", 0.8, 0.5, mp, an)["label"] == "higher"
    assert classify_difference("peak_N1_max", 0.3, 0.5, mp, an)["label"] == "lower"
    # near-zero reference: the absolute floor, not the relative band, decides
    c0 = classify_difference("S_peak", 0.0004, 0.0, mp, an)
    assert c0["label"] == "neutral" and c0["relative"] is None
    assert classify_difference("S_peak", 0.05, 0.0, mp, an)["label"] == "worse"


@pytest.mark.invariant
def test_signed_outcomes_report_differences_not_percentages(ref):
    mp = ref[0]
    c = classify_difference("W1_end", 0.88, 1.0 - 0.02, mp)
    assert "relative" not in c and c["kind"] == "signed"
    assert c["delta"] == pytest.approx(-0.10, abs=1e-12)
    # band uses a characteristic scale (W_max - W_min = 1.7), never |y_ref| alone
    assert c["band"] == pytest.approx(0.05 * max(abs(0.98), mp.W_max - mp.W_min))


@pytest.mark.invariant
def test_time_outcomes_handle_censoring_without_nan(ref):
    mp = ref[0]
    assert classify_difference("rec_overall", None, 20.0, mp)["label"].startswith("worse")
    assert classify_difference("rec_overall", 20.0, None, mp)["label"].startswith("better")
    c = classify_difference("rec_overall", None, None, mp)
    assert c["delta"] is None and "censored" in c["label"]
    assert classify_difference("rec_overall", 30.0, 20.0, mp)["label"] == "worse"


@pytest.mark.invariant
def test_every_flat_outcome_has_a_spec(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 10.0, p)}, p)
    flat = flatten(compute_outcomes(tr, b, b))
    assert set(flat) == set(OUTCOME_SPECS)


@pytest.mark.invariant
def test_effects_2x2_algebra():
    add = effects_2x2(1.0, 1.5, 2.0, 2.5)  # purely additive: M +0.5, glia +1.0
    assert add["M"] == pytest.approx(0.5) and add["glia"] == pytest.approx(1.0)
    assert add["interaction"] == pytest.approx(0.0)
    inter = effects_2x2(1.0, 1.0, 1.0, 3.0)
    assert inter["interaction"] == pytest.approx(2.0) and inter["M"] == pytest.approx(1.0)
    assert inter["simple"]["M|ref_glia"] == 0.0 and inter["simple"]["M|alt_glia"] == 2.0
    none = effects_2x2(1.0, None, 2.0, 3.0)
    assert none["M"] is None and none["interaction"] is None and none["note"]


def _fake_out(peak1, peakn, auc, n, w_end, rec):
    return {
        "n_pulses": n, "S_AUC": auc,
        "peak": {i: {"max": pk} for i, pk in (("N1", peakn), ("N2", peakn))},
        "synaptic": {w: {"at_end": w_end, "D_max": abs(w_end)} for w in ("W1", "W2")},
        "recovery_primary": {"overall": {"t_rec": rec}},
    }


def test_repeated_vs_single_ratio_restrictions(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 3.0, p)}, p)  # recovers well within T_int
    one = _fake_out(0.5, 0.5, 2.0, 1, -0.1, 10.0)
    five = _fake_out(0.5, 0.4, 12.0, 5, -0.3, 40.0)
    c = compare_repeated_single(five, one, tr, b)
    assert c["peaks"]["N1"]["ratio"] == pytest.approx(0.4 / 0.5)
    assert c["S_AUC"]["additivity_index"] == pytest.approx(12.0 / (5 * 2.0))
    assert c["S_AUC"]["single_recovered_within_T_int"] is True
    assert "ratio" not in c["signed"]["W1"]  # signed: differences only
    assert c["signed"]["W1"]["signed_difference_at_end"] == pytest.approx(-0.2)
    assert c["recovery"]["overall"]["ratio"] == pytest.approx(4.0)
    # single-pulse peak below the floor -> ratio undefined
    tiny = _fake_out(0.0, 0.0, 2.0, 1, -0.1, 10.0)
    assert compare_repeated_single(five, tiny, tr, b)["peaks"]["N1"]["ratio"] is None
    # S_AUC(1) below floor -> additivity index undefined
    assert compare_repeated_single(five, _fake_out(0.5, 0.5, 1e-4, 1, -0.1, 10.0), tr, b)["S_AUC"]["additivity_index"] is None
    # censored recovery -> no numeric comparison
    cens = _fake_out(0.5, 0.4, 12.0, 5, -0.3, None)
    assert compare_repeated_single(cens, one, tr, b)["recovery"]["overall"]["difference"] is None


def test_additivity_index_undefined_when_single_not_recovered_within_T_int(ref):
    mp, cal, b = ref
    p = proto()
    tr = synthetic(ref, {"S": ramp_then_decay(1.0, 200.0, p)}, p)  # still elevated at the next pulse
    one = _fake_out(0.5, 0.5, 2.0, 1, -0.1, None)
    five = _fake_out(0.5, 0.4, 12.0, 5, -0.3, None)
    c = compare_repeated_single(five, one, tr, b)
    assert c["S_AUC"]["single_recovered_within_T_int"] is False
    assert c["S_AUC"]["additivity_index"] is None and c["S_AUC"]["note"]


# ---------------------------------------------------------------------------------------
# Real simulations
# ---------------------------------------------------------------------------------------
def test_peak_response_is_at_least_the_node_maximum_and_nonnegative(ref):
    mp, cal, b = ref
    tr = simulate(mp, cal.derived, b, make_protocol({"n": 2, "T_rec": 72.0}))
    out = compute_outcomes(tr, b, b)
    node_max = float(np.max(np.maximum(tr.series("N1") - b.N1, 0.0)))
    assert out["peak"]["N1"]["max"] >= node_max - 1e-12
    assert out["peak"]["N1"]["max"] - node_max < 5e-2
    assert all(v >= 0 for v in out["peak"]["N1"]["per_pulse"])
    t, X, e = window_samples(tr, 0.0, tr.t_end, 0.05)
    assert np.all(np.diff(t) >= 0)  # time is non-decreasing (duplicates only at switches)


@pytest.mark.emergent
def test_reference_five_pulse_persistent_state_is_recorded_as_censored(ref):
    """Regression record of the frozen Reference behaviour (NOT a biological claim).

    Reference_five_pulse_persistent_state: with the frozen exploratory defaults, five identical
    pulses leave the Reference in a stressed state, so recovery is right-censored.
    """
    mp, cal, b = ref
    tr = simulate(mp, cal.derived, b, make_protocol())
    out = compute_outcomes(tr, b, b)
    ov = out["recovery_primary"]["overall"]
    assert ov["censored"] is True and ov["t_rec"] is None
    assert out["recovery_primary"]["per_variable"]["S"]["censored"] is True
    assert out["S_res"] > 30.0


@pytest.mark.emergent
def test_reference_single_pulse_recovers_and_is_recorded(ref):
    mp, cal, b = ref
    p = single_input_protocol(make_protocol())
    out = compute_outcomes(simulate(mp, cal.derived, b, p), b, b)
    assert out["recovery_primary"]["overall"]["censored"] is False
    assert out["recovery_primary"]["overall"]["t_rec"] > 0

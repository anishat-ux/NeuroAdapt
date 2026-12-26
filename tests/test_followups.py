"""Stage 3 follow-up tests: frozen sources, protocols, and the follow-up analyses (added task by task)."""
import hashlib, json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def test_frozen_sources_are_unchanged():
    """No equation, calibration, or default may change during the follow-up investigations."""
    for line in (ROOT / "docs" / "frozen_source_hashes.txt").read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        h, name = line.split()
        path = ROOT / name if "/" in name else ROOT / "src" / "neuroadapt_model" / name
        assert _sha(path) == h, f"{name} changed"


def test_protocol_values_unchanged():
    d = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    assert d["Experiment_A"] == {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.1, "T_rec": 336.0}
    sec = {k: v for k, v in d["Experiment_A_secondary"].items() if k != "note"}
    assert sec == {"n": 4, "A": 2.0, "T_int": 24.0, "tau_p": 0.25, "T_rec": 336.0}
    b = {k: v for k, v in d["Experiment_B"].items() if k != "note"}
    assert b == {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5, "T_rec": 168.0}


def test_preserved_persistent_record_hashes():
    rec = json.loads((ROOT / "experiments" / "Reference_five_pulse_persistent_state.json").read_text())
    assert rec["hash_exact"].startswith("d6c80b17e58d9d08")
    assert rec["hash_rounded"].startswith("b22df7c663b49ddc")


# ----------------------------------------------------------------------------- Task 1
def test_protocol_floor_report_matches_direct_outcomes_and_flags_small_stress():
    import csv
    from neuroadapt_model.baseline import calibrate_reference
    from neuroadapt_model.outcomes import compute_outcomes, flatten
    from neuroadapt_model.params import AnalysisSettings, SolverSettings, make_model_params, make_protocol
    from neuroadapt_model.simulate import simulate

    mp = make_model_params()
    cal = calibrate_reference(mp)
    b0 = cal.baseline()
    an = AnalysisSettings()
    solver = SolverSettings(rtol=1e-6, atol=1e-8)
    rows = list(csv.DictReader(open(ROOT / "experiments" / "protocol_floor_report.csv")))
    pdoc = json.loads((ROOT / "experiments" / "experiment_protocols.json").read_text())
    pA = make_protocol({k: v for k, v in pdoc["Experiment_A"].items()})
    fl = flatten(compute_outcomes(simulate(mp, cal.derived, b0, pA, solver), b0, b0, an), an)
    got = {r["outcome"]: float(r["reference_value"]) for r in rows if r["protocol"] == "A"}
    assert got["S_peak"] == pytest.approx(fl["S_peak"], rel=1e-9)
    assert got["S_AUC"] == pytest.approx(fl["S_AUC"], rel=1e-9)
    # the flagged fact: A's S_peak is only a few times the floor
    assert 1.0 < fl["S_peak"] / an.outcome_floors["S_peak"] < 5.0
    report = (ROOT / "experiments" / "protocol_floor_report.md").read_text()
    assert "FLAG" in report and "Unchanged: True" in report
    assert "provisionally accepted" in pdoc["status_note"]


# ----------------------------------------------------------------------------- Task 2 (dopamine audit)
def _ref():
    from neuroadapt_model.baseline import calibrate_reference
    from neuroadapt_model.params import make_model_params
    mp = make_model_params()
    return mp, calibrate_reference(mp)


def test_drive_decomposition_terms_sum_to_the_drive_and_counterfactuals_are_consistent():
    import numpy as np
    from neuroadapt_model.audit import drive_terms
    from neuroadapt_model.algebra import algebraics
    mp, cal = _ref()
    b = cal.baseline()
    rng = np.random.default_rng(1)
    for _ in range(100):
        x = np.array(cal.x0) * (1 + 0.3 * rng.uniform(-1, 1, 12))
        x[0] = 1 + rng.uniform(0, 2)  # D
        x[1] = 1 + rng.uniform(0, 3)  # G
        x[4] = 0.5 + rng.uniform(0, 1)
        x[8:10] = rng.uniform(0.7, 1.3, 2)
        for eps in (0.0, 1.0):
            d = drive_terms(x, eps, mp, cal.derived, b)
            a = algebraics(x, eps, mp, cal.derived, b.N1, b.N2)
            for pool, I, N in (("D1", a.I1, a.N1), ("D2", a.I2, a.N2)):
                r = d[pool]
                assert r["T_tonic"] + r["T_cue"] + r["T_DA"] + r["T_amb"] == pytest.approx(I, rel=1e-10, abs=1e-12)
                assert r["N"] == pytest.approx(N, rel=1e-12)
                assert r["N_without_ambient"] == pytest.approx(
                    1 / (1 + np.exp(-mp.kappa_N * (I - r["T_amb"] - (cal.derived.theta1 if pool == "D1" else cal.derived.theta2)
                                                    - mp.eps_A1 * a.a1 + (0 if pool == "D1" else mp.eps_A2A * a.a2a_n)))))
            if eps == 0.0:
                assert d["D1"]["T_cue"] == 0.0 and d["D2"]["T_cue"] == 0.0
            if abs(a.d_tilde) == 0.0:
                assert d["D1"]["T_DA"] == pytest.approx(0.0, abs=1e-12)
            # D1 gain is non-negative, D2 divisor effect is non-positive
            assert d["D1"]["T_DA"] >= -1e-12 and d["D2"]["T_DA"] <= 1e-12


def test_ablation_helpers_leave_equations_and_calibration_unchanged():
    from neuroadapt_model.audit import ABLATIONS, check_calibration_invariant, make_variant
    for name, ch in ABLATIONS.items():
        mp_v, amp = make_variant(ch)
        assert check_calibration_invariant(mp_v), name
    mp_v, amp = make_variant({"__A": 0.0})
    assert amp == 0.0 and mp_v == _ref()[0]  # amplitude lives in the protocol, not the model params


def test_A_zero_and_c_cue_zero_limiting_cases():
    from neuroadapt_model.audit import run_variant_protocol
    pB = {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5, "T_rec": 168.0}
    r0 = run_variant_protocol({"__A": 0.0}, pB, with_alpha=False, n_scan=False)
    assert r0["end"] == "persistent"          # cue alone still crosses (emergent record, not biology)
    rc = run_variant_protocol({"c_cue": 0.0}, pB, with_alpha=False, n_scan=False)
    assert rc["end"] == "recovered"           # dopamine alone does not
    rn = run_variant_protocol({"c_cue": 0.0, "__A": 0.0}, pB, with_alpha=False, n_scan=False)
    assert rn["end"] == "recovered" and rn["flat"]["S_peak"] == 0.0 and rn["flat"]["W1_D_max"] == pytest.approx(0.0, abs=1e-9)
    assert rn["flat"]["G_peak"] == pytest.approx(0.0, abs=1e-9)
    # with rho_A = 0 the calcium pathway is a dead end: w_D = 0 changes no outcome
    base = run_variant_protocol({}, pB, with_alpha=False, n_scan=False)
    wd = run_variant_protocol({"w_D": 0.0}, pB, with_alpha=False, n_scan=False)
    # Ca is a dead end, but its fast dynamics change the adaptive step sequence: agreement is at the solver
    # tolerance (rtol 1e-6), not bit-for-bit. A real coupling would change outcomes by far more than 1e-5.
    for k in ("G_peak", "S_peak", "S_AUC", "W1_D_max", "peak_N1_max"):
        assert wd["flat"][k] == pytest.approx(base["flat"][k], rel=1e-5, abs=1e-9)


@pytest.mark.emergent
def test_dopamine_effect_runs_through_lower_activity_not_adenosine_regression_record():
    """Record of the audit: in the frozen Reference, dopamine lowers mean Nbar (D2 divisor), cutting the activity-driven
    stress integral; in pulse 1 it does NOT lower glutamate (slightly higher). Not a biological claim."""
    from neuroadapt_model.audit import mechanism_check
    m = mechanism_check({"n": 2, "T_int": 24.0, "tau_p": 0.25, "T_rec": 50.0})
    d2, d0 = m[2.0], m[0.0]
    assert d2[0]["Nbar_mean"] < d0[0]["Nbar_mean"]
    assert d2[0]["int_stress_activity"] < 0.5 * d0[0]["int_stress_activity"]
    assert d2[0]["G_peak"] > d0[0]["G_peak"]            # no direct protective effect on glutamate in pulse 1
    assert d2[1]["U_onset"] > d0[1]["U_onset"]          # slower uptake loss with dopamine


# --------------------------------------------------------------------------- Task 3: M_bias magnitude (Decision 3)
def test_mbias_M0_reproduces_c00_exactly_and_report_is_consistent():
    d = json.loads((ROOT / "experiments" / "mbias_magnitude_full.json").read_text())
    Ms = sorted(e["M"] for e in d)
    assert Ms == [-0.5, -0.25, -0.1, 0.0, 0.1, 0.25, 0.5]
    e0 = [e for e in d if e["M"] == 0.0][0]
    assert e0["baseline"]["class"] == "identical_to_reference"
    for pn, per in e0["protocols"].items():
        assert per["c10"]["repeated"] == per["c00"]["repeated"], pn
    txt = (ROOT / "experiments" / "mbias_magnitude_report.md").read_text()
    assert "relative tolerance 1e-9): **True**" in txt
    assert "hypothetical mathematical perturbation" in txt


@pytest.mark.parametrize("M", [-0.25, 0.1, 0.25])
def test_mbias_baselines_are_equilibria_within_bounds(M):
    import numpy as np
    from neuroadapt_model.baseline import calibrate_reference
    from neuroadapt_model.equilibria import make_f
    from neuroadapt_model.params import make_model_params
    from neuroadapt_model.scenarios import build_condition
    mp = make_model_params()
    cal = calibrate_reference(mp)
    c = build_condition(mp, cal, "c10", M=M)
    assert c.baseline_result.status == "ok"
    x = np.asarray(c.baseline.x)
    assert np.all(np.isfinite(x)) and np.all(x >= -1e-12)
    f = make_f(c.mp, cal.derived, c.baseline.N1, c.baseline.N2)
    assert np.max(np.abs(f(x))) < 1e-8


def test_mbias_report_asserts_no_direction():
    txt = (ROOT / "experiments" / "mbias_magnitude_report.md").read_text()
    assert "No direction (better or worse) is asserted" in txt


# --------------------------------------------------------------------------- Task 4: transformed Sobol (Decision 4)
def _map_many(n, seed):
    import numpy as np
    from neuroadapt_model.sobol import map_unit, problem_names
    U = np.random.default_rng(seed).random((n, len(problem_names())))
    return [map_unit(u) for u in U]


def test_transformation_satisfies_constraints_and_labels_empty_intervals():
    from neuroadapt_model.sobol import C_HI, F_LO
    ds = _map_many(2000, 7)
    labels = {"valid_quiescent", "valid_non_quiescent", "rejected_empty_interval_f", "rejected_empty_interval_C_S",
              "rejected_params", "rejected_calibration"}
    nv = 0
    for d in ds:
        assert d.label in labels and (d.label.startswith("valid") or d.reasons)
        if d.label.startswith("valid"):
            nv += 1
            mp, cal = d.mp, d.cal
            assert mp.f_conv * mp.k_Ad / (mp.k_E * (1 + mp.eps_M * cal.Mp0)) <= 1 + 1e-12
            assert mp.C_S >= cal.Cy0 - 1e-12 and 0.1 <= mp.C_S <= 2.0 and 0.2 <= mp.f_conv <= 0.9
        elif d.label == "rejected_empty_interval_f":
            assert d.f_max < F_LO
        elif d.label == "rejected_empty_interval_C_S":
            assert d.C_lo > C_HI
    assert nv > 1000


def test_map_unit_is_deterministic_and_feasibility_counts_add_up():
    a, b = _map_many(50, 11), _map_many(50, 11)
    assert [x.label for x in a] == [x.label for x in b]
    assert [x.values for x in a] == [x.values for x in b]
    s = json.loads((ROOT / "experiments" / "sobol_feasibility.json").read_text())
    assert sum(s["counts"].values()) == s["n_mc"]
    for v in s["saltelli"].values():
        assert sum(v["counts"].values()) == v["rows"]
    # pre-specified rule: >2 % invalid => no Sobol indices
    assert (s["invalid_frac"] > s["threshold"]) == (not s["sobol_indices_computed"])
    txt = (ROOT / "experiments" / "sobol_report.md").read_text()
    assert "WITHIN THE TRANSFORMED ADMISSIBLE SPACE" in txt


def test_salib_wrapper_reproduces_ishigami():
    import numpy as np
    from neuroadapt_model.sobol import salib_problem, sobol_analyze, sobol_sample
    prob = salib_problem(["x1", "x2", "x3"], [(-np.pi, np.pi)] * 3)
    X = sobol_sample(prob, 4096, seed=1)
    Y = np.sin(X[:, 0]) + 7 * np.sin(X[:, 1]) ** 2 + 0.1 * X[:, 2] ** 4 * np.sin(X[:, 0])
    r = sobol_analyze(prob, Y, num_resamples=50, seed=1)
    assert np.allclose(r["S1"], [0.314, 0.442, 0.0], atol=0.05)
    assert np.allclose(r["ST"], [0.558, 0.442, 0.244], atol=0.05)

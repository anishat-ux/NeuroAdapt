"""Checkpoint 3: independent experiment execution and persistent, append-only result storage."""
import csv
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import engine_bridge as eb  # noqa: E402
from app.core import experiment_store as ES  # noqa: E402
from app.core import profiles as PR  # noqa: E402


@pytest.fixture()
def store(tmp_path):
    return tmp_path / "experiments"


@pytest.fixture(scope="module")
def batch(tmp_path_factory):
    d = tmp_path_factory.mktemp("batch") / "experiments"
    return d, ES.run_all_primary(store_dir=d)


def _files_digest(d: Path) -> dict:
    return {f.name: f.read_bytes() for f in sorted(d.iterdir())}


# ------------------------------------------------------------------------------ five primary runs
def test_run_all_saves_five_independent_primary_experiments(batch):
    d, exps = batch
    assert [e.meta["profile"]["key"] for e in exps] == list(PR.PRIMARY_KEYS)
    assert len({e.id for e in exps}) == 5 and len({e.meta["batch_id"] for e in exps}) == 1
    for e in exps:
        assert e.ok and e.meta["comparison_group"] == "primary" and (d / e.id / ES.META_FILE).exists()
        assert (d / e.id / ES.SERIES_FILE).exists()


def test_all_five_primary_experiments_use_the_identical_a_secondary_protocol(batch):
    _, exps = batch
    proto = dict(eb.protocol_by_key("A-secondary").values)
    for e in exps:
        assert e.meta["protocol_snapshot"]["key"] == "A-secondary" and e.meta["protocol_snapshot"]["values"] == proto
        assert e.meta["request"]["protocol"] == proto and e.meta["record"]["protocol"]["n"] == proto["n"]
    assert len({json.dumps(e.meta["record"]["protocol"], sort_keys=True) for e in exps}) == 1


def test_unparameterized_profiles_give_reference_identical_trajectories_and_say_so(batch):
    _, exps = batch
    hashes = {e.meta["record"]["trajectory_hash_exact"] for e in exps}
    assert len(hashes) == 1                                            # identical: no value differs from the Reference
    for e in exps[1:]:
        assert e.meta["profile"]["parameterized"] is False and e.meta["profile_snapshot"]["changed_vs_reference"] == {}
        assert "NOT YET PARAMETERIZED" in e.meta["profile_snapshot"]["status_note"]


def test_saved_reference_reproduces_the_recorded_trajectory_hash(batch):
    _, exps = batch
    rec = json.loads((ROOT / "experiments" / "reproducibility_hashes.json").read_text())["runs"]["Experiment_A_secondary"]
    assert exps[0].meta["record"]["trajectory_hash_exact"] == rec["hash_exact"]
    assert exps[0].meta["record"]["trajectory_hash_rounded"] == rec["hash_rounded"]


def test_frozen_reference_is_unchanged_after_running_all_five(batch):
    assert all(eb.frozen_status().values()) and eb.load_engine().config_hash == eb.FROZEN_CONFIG_HASH
    assert dict(PR.load_reference().values) == PR.reference_values()


# ------------------------------------------------------------------------------ snapshots and isolation
def test_each_experiment_stores_a_complete_parameter_and_protocol_snapshot(batch):
    _, exps = batch
    m = exps[2].meta
    snap = m["profile_snapshot"]
    assert set(snap["parameter_values"]) == set(PR.MODEL_PARAMS) and snap["M_bias"] == 0.0
    assert snap["reference_config_hash"] == eb.FROZEN_CONFIG_HASH and snap["candidate_directions"]
    for k in ("id", "run_started_utc", "run_finished_utc", "model_version", "outcomes", "recovery", "end_class", "pulses",
              "baseline", "record", "series_sha256", "series_columns"):
        assert k in m, k
    mv = m["model_version"]
    assert mv["config_hash"] == eb.FROZEN_CONFIG_HASH and mv["frozen_files_match"] and mv["engine_version"]
    assert "commit" in mv["git"] and m["deterministic"] is True and m["random_seed"] is None


def test_changing_a_profile_after_a_run_never_changes_the_saved_experiment(store):
    p = PR.custom_brain().with_values({"k_X7": 1.0})
    e1 = ES.run_experiment(p, store_dir=store)
    before = _files_digest(store / e1.id)
    p2 = p.with_values({"k_X7": 1.5})
    e2 = ES.run_experiment(p2, store_dir=store)
    assert _files_digest(store / e1.id) == before
    assert ES.load_experiment(e1.id, store).meta["profile_snapshot"]["parameter_values"]["k_X7"] == 1.0
    assert e2.meta["profile_snapshot"]["parameter_values"]["k_X7"] == 1.5
    assert e1.meta["record"]["trajectory_hash_exact"] != e2.meta["record"]["trajectory_hash_exact"]


def test_one_experiments_parameters_cannot_reach_another(store):
    mdd = PR.load_primary("mdd_inspired").with_values({"V_G": 50.0})
    e_mdd = ES.run_experiment(mdd, unsaved_modifications=True, store_dir=store)
    e_scz = ES.run_experiment(PR.load_primary("scz_inspired"), store_dir=store)
    assert e_mdd.meta["request"]["overrides"] == {"V_G": 50.0} and e_scz.meta["request"]["overrides"] == {}
    assert e_scz.meta["profile_snapshot"]["parameter_values"]["V_G"] == 60.0
    assert e_mdd.meta["comparison_group"] == "exploratory" and e_scz.meta["comparison_group"] == "primary"
    assert PR.load_primary("mdd_inspired").values["V_G"] == 60.0            # the saved preset is untouched


@pytest.mark.parametrize("make, proto, unsaved, group", [
    (lambda: PR.load_reference(), "A-secondary", False, "primary"),
    (lambda: PR.load_primary("bd_inspired"), "A-secondary", False, "primary"),
    (lambda: PR.load_primary("bd_inspired"), "A-secondary", True, "exploratory"),
    (lambda: PR.load_primary("bd_inspired"), "B", False, "exploratory"),
    (lambda: PR.custom_brain(), "A-secondary", False, "exploratory"),
])
def test_comparison_group_rules(make, proto, unsaved, group):
    assert ES.comparison_group(make(), proto, unsaved)[0] == group


# ------------------------------------------------------------------------------ persistence, append-only
def test_rerun_never_overwrites_an_earlier_result(store):
    e1 = ES.run_experiment(PR.load_reference(), store_dir=store)
    before = _files_digest(store / e1.id)
    e2 = ES.run_experiment(PR.load_reference(), store_dir=store)
    assert e1.id != e2.id and _files_digest(store / e1.id) == before
    rows, problems = ES.list_experiments(store)
    assert [r["id"] for r in rows] == [e2.id, e1.id] and problems == []
    assert e1.meta["record"]["trajectory_hash_exact"] == e2.meta["record"]["trajectory_hash_exact"]


def test_existing_experiment_id_is_refused(store):
    e = ES.run_experiment(PR.load_reference(), store_dir=store)
    with pytest.raises(ES.StoreError, match="never overwritten"):
        ES._commit(e.id, dict(e.meta), None, store)


def test_saved_files_are_read_only_and_tampering_is_detected(store):
    e = ES.run_experiment(PR.load_reference(), store_dir=store)
    f = store / e.id / ES.SERIES_FILE
    assert not os.access(f, os.W_OK) or os.geteuid() == 0
    f.chmod(0o644)
    f.write_text(f.read_text().replace("0.0", "0.5", 1))
    with pytest.raises(ES.StoreError, match="changed since it was saved"):
        ES.load_experiment(e.id, store)


def test_results_reload_in_a_fresh_process_after_restart(store):
    e = ES.run_experiment(PR.load_primary("adhd_inspired"), store_dir=store)
    code = (f"import sys; sys.path.insert(0, {str(ROOT)!r}); from pathlib import Path; from app.core import experiment_store as ES;"
            f"x = ES.load_experiment({e.id!r}, Path({str(store)!r})); r = x.result;"
            "print(x.meta['profile']['key'], r.ok, r.series['S'].size, repr(float(r.series['S'].max())), x.meta['record']['trajectory_hash_exact'])")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=120, cwd=ROOT)
    assert out.returncode == 0, out.stderr
    key, ok, n, smax, h = out.stdout.split()
    assert key == "adhd_inspired" and ok == "True" and int(n) == e.result.series["S"].size
    assert float(smax) == float(e.result.series["S"].max()) and h == e.meta["record"]["trajectory_hash_exact"]


def test_store_directory_is_git_ignored():
    if shutil.which("git") is None:
        pytest.skip("git not available")
    r = subprocess.run(["git", "check-ignore", "-q", "results/experiments/x/experiment.json"], cwd=ROOT)
    assert r.returncode == 0


def test_damaged_entry_is_reported_not_hidden(store):
    e = ES.run_experiment(PR.load_reference(), store_dir=store)
    (store / "broken_entry").mkdir()
    rows, problems = ES.list_experiments(store)
    assert [r["id"] for r in rows] == [e.id] and len(problems) == 1 and "broken_entry" in problems[0]


# ------------------------------------------------------------------------------ graph data
def test_saved_series_are_bit_identical_to_the_live_run_and_reproduce_the_graphs(store):
    from app.ui import plots as P
    live = eb.run(PR.load_reference().request())
    saved = ES.run_experiment(PR.load_reference(), store_dir=store).result
    assert set(saved.series) == set(ES.SERIES_COLUMNS)
    for k in ES.SERIES_COLUMNS:
        assert np.array_equal(saved.series[k], live.series[k]), k
    assert saved.pulses == [tuple(p) for p in live.pulses] and saved.baseline == live.baseline
    f_live, _ = P.group_figure(live, ["D", "N1", "N2", "W1", "W2", "S"])
    f_saved, _ = P.group_figure(saved, ["D", "N1", "N2", "W1", "W2", "S"])
    assert f_live.to_json() == f_saved.to_json()
    r_live, _ = P.recovery_figure(live)
    r_saved, _ = P.recovery_figure(saved)
    assert r_live.to_json() == r_saved.to_json()


# ------------------------------------------------------------------------------ recovery representation
def test_censored_recovery_is_stored_as_censored_never_as_zero(store):
    e = ES.run_experiment(PR.load_reference(), "B", store_dir=store)        # protocol B: persistent state
    m = e.meta
    assert m["comparison_group"] == "exploratory" and m["end_class"]["label"] == "persistent"
    ov = m["recovery"]["overall"]
    assert ov["censored"] is True and ov["t_rec"] is None and m["outcomes"]["rec_overall"] is None
    assert ES.recovery_status(ov) == ("censored", None) and ES.describe_recovery(ov).startswith("censored")
    assert all(v["t_rec"] is None and v["censored"] for v in m["recovery"]["per_variable"].values())
    z = zipfile.ZipFile(io.BytesIO(ES.export_zip([e.id], store)))
    row = list(csv.DictReader(io.StringIO(z.read("summary.csv").decode())))[0]
    assert row["recovery_status"] == "censored" and row["recovery_time_h"] == "" and row["rec_overall"] == ""


@pytest.mark.parametrize("d, expected", [
    ({"t_rec": 12.5, "censored": False, "unperturbed": False}, ("recovered", 12.5)),
    ({"t_rec": None, "censored": True}, ("censored", None)),
    ({"t_rec": None, "censored": False, "unperturbed": True}, ("unperturbed", None)),
    ({"t_rec": None, "censored": False}, ("not available", None)),
    (None, ("not available", None)), ({}, ("not available", None)),
])
def test_recovery_status_never_reports_zero_for_unobserved_recovery(d, expected):
    assert ES.recovery_status(d) == expected


def test_failed_run_is_saved_as_failed_with_its_errors(store):
    def failing(req):
        return eb.RunResult(ok=False, request=req, errors=["solver failed (test)"])
    e = ES.run_experiment(PR.custom_brain(), store_dir=store, runner=failing)
    assert e.meta["status"] == "failed" and e.meta["errors"] == ["solver failed (test)"] and e.meta["series_file"] is None
    assert not (store / e.id / ES.SERIES_FILE).exists() and ES.list_experiments(store)[0][0]["status"] == "failed"


# ------------------------------------------------------------------------------ export
def test_export_contains_the_stored_files_unchanged_and_a_summary(batch):
    d, exps = batch
    ids = [e.id for e in exps]
    z = zipfile.ZipFile(io.BytesIO(ES.export_zip(ids, d)))
    for i in ids:
        assert z.read(f"{i}/{ES.META_FILE}") == (d / i / ES.META_FILE).read_bytes()
        assert z.read(f"{i}/{ES.SERIES_FILE}") == (d / i / ES.SERIES_FILE).read_bytes()
    rows = list(csv.DictReader(io.StringIO(z.read("summary.csv").decode())))
    assert [r["id"] for r in rows] == ids and all(r["comparison_group"] == "primary" for r in rows)
    assert all(r["recovery_status"] == "recovered" and float(r["recovery_time_h"]) > 0 for r in rows)
    assert "README.txt" in z.namelist()


# ------------------------------------------------------------------------------ page
@pytest.fixture()
def page(store, monkeypatch):
    monkeypatch.setattr(ES, "STORE_DIR", store)                            # never write into the real results/
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=180).run()
    at.switch_page("views/saved_experiments.py").run()
    assert not at.exception, at.exception
    return at


def test_page_runs_one_profile_and_all_five_and_lists_them(page, store):
    [b for b in page.button if b.label == "Run this profile and save"][0].click().run()
    assert not page.exception and len(ES.list_experiments(store)[0]) == 1
    [b for b in page.button if b.label.startswith("Run all five primary profiles")][0].click().run()
    rows, _ = ES.list_experiments(store)
    # Run-all saves five independent primary records (one + five = six primary) and, after the redesign,
    # navigates to the Compare Experiments page where the "Saved 5 primary experiments" confirmation is shown.
    assert not page.exception and len(rows) == 6 and sum(r["group"] == "primary" for r in rows) == 6
    confirmation = any("Saved 5 primary experiments" in s.value for s in page.success) or \
        page.session_state.get("se_run_msg", (None, ""))[1].startswith("Saved 5 primary experiments")
    assert confirmation
    assert not (ROOT / "results" / "experiments").exists() or all(
        r["id"] not in os.listdir(ROOT / "results" / "experiments") for r in rows)


def test_page_marks_an_exploratory_protocol_run(page, store):
    page.radio(key="se_run_mode").set_value("exploratory").run()
    page.selectbox(key="se_run_proto").set_value("B").run()
    assert any("exploratory" in i.value for i in page.info)
    [b for b in page.button if b.label == "Run this profile and save"][0].click().run()
    rows, _ = ES.list_experiments(store)
    assert rows[0]["group"] == "exploratory" and rows[0]["protocol"] == "B" and rows[0]["recovery"].startswith("censored")

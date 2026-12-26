"""Stage 4 Task 1: application-to-engine integration tests."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import engine_bridge as eb  # noqa: E402


def test_bridge_uses_frozen_engine():
    assert all(eb.frozen_status().values())
    assert eb.load_engine().config_hash == eb.FROZEN_CONFIG_HASH


def test_protocol_hierarchy_and_values():
    ps = eb.named_protocols()
    assert [p.key for p in ps] == ["A-secondary", "A", "B"]
    assert ps[0].values == {"n": 4, "A": 2.0, "T_int": 24.0, "tau_p": 0.25, "T_rec": 336.0}
    assert ps[1].values == {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.1, "T_rec": 336.0}
    assert ps[2].values == {"n": 5, "A": 2.0, "T_int": 24.0, "tau_p": 0.5, "T_rec": 168.0}


@pytest.mark.parametrize("key,label,s_peak,rec", [
    ("A-secondary", "recovered", 0.1077, 217.7),
    ("A", "recovered", 0.002313, 129.6),
    ("B", "persistent", 36.76, None),
])
def test_named_runs_reproduce_documented_reference_results(key, label, s_peak, rec):
    r = eb.run(eb.RunRequest.from_named(key))
    assert r.ok, r.errors
    assert r.end_class["label"] == label
    assert r.outcomes["S_peak"] == pytest.approx(s_peak, rel=2e-3)
    if rec is None:
        assert r.outcomes["rec_overall"] is None
    else:
        assert r.outcomes["rec_overall"] == pytest.approx(rec, abs=0.1)
    s = r.series
    assert set(eb.ALGEBRAIC_OUTPUTS) <= set(s) and all(np.all(np.isfinite(s[k])) for k in s)
    assert np.all(np.diff(s["t"]) > 0) and len(r.pulses) == dict(r.request.protocol)["n"]


def test_B_reproduces_preserved_persistent_record_exactly():
    rec = json.loads(eb.PRESERVED_RECORD_PATH.read_text())
    r = eb.run(eb.RunRequest.from_named("B", classify=False))
    assert r.record["trajectory_hash_exact"] == rec["hash_exact"]
    assert r.record["trajectory_hash_rounded"] == rec["hash_rounded"]


def test_record_contains_configuration_and_protocol():
    r = eb.run(eb.RunRequest.from_named("A-secondary", classify=False))
    for k in ("config_hash", "protocol", "solver", "M_bias", "engine_version", "trajectory_hash_exact"):
        assert k in r.record
    assert r.record["protocol"]["tau_p"] == 0.25


@pytest.mark.parametrize("req", [
    eb.RunRequest(protocol=(("tau_p", -1.0),)),
    eb.RunRequest(protocol=(("bogus", 1.0),)),
    eb.RunRequest(protocol=(), sample_dt=0.0),
    eb.RunRequest.from_named("A", M=2.0, classify=False),  # no low baseline: reported, not raised
])
def test_invalid_requests_are_reported_not_raised(req):
    r = eb.run(req)
    assert not r.ok and r.errors and not r.series


def test_hypothetical_M_bias_is_labelled():
    r = eb.run(eb.RunRequest.from_named("A", M=0.25, classify=False))
    assert r.ok and "Hypothetical" in r.record["condition"]


def test_app_code_contains_no_model_equations():
    """The app must call the engine, not re-implement it."""
    for p in (ROOT / "app").rglob("*.py"):
        t = p.read_text()
        assert "neuroadapt_model.equations" not in t and "def rhs" not in t, p


def test_streamlit_pages_render_without_exceptions():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=120).run()
    assert not at.exception, at.exception
    assert any("End state" in m.label for m in at.metric)
    for page in ("views/explore.py", "views/experiment.py", "views/model_notes.py"):
        at.switch_page(page).run()
        assert not at.exception, (page, at.exception)

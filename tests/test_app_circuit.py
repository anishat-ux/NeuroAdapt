"""Stage 4 Task 4: circuit-animation tests (payload mapping, cursor sync, pause/reset, conditions, bad data, perf)."""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import circuit as K  # noqa: E402
from app.core import controls as C  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import playback as PB  # noqa: E402
from app.ui import circuit_view as CVW  # noqa: E402
from app.ui import theme as T  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")


@pytest.fixture(scope="module")
def runs():
    alt_req = eb.RunRequest.from_named("A-secondary", overrides=tuple(C.preset_values("G1").items()))
    return eb.run(alt_req.reference()), eb.run(alt_req), alt_req


# ------------------------------------------------------------------------------ catalogue / mapping
def test_every_visual_property_maps_to_a_real_engine_variable():
    from app.core.variables import BY_NAME
    for p in K.PROPS:
        assert p.var in BY_NAME, p.var
        assert p.kind in ("fraction", "model", "shared")
    want = {"D", "N1", "N2", "W1", "W2", "G", "U", "Ca", "Nu", "Ad", "Mr", "Cy", "S", "R"}
    assert want <= {p.var for p in K.PROPS}


def test_mapping_ranges_follow_model_bounds(runs):
    ref, alt, _ = runs
    rng = K.mapping_ranges([ref, alt])
    A = float(dict(ref.request.protocol)["A"])
    assert rng["dopamine"] == [1.0, 1.0 + A]
    assert rng["syn1"] == [REGISTRY["W_min"].default, REGISTRY["W_max"].default]
    assert rng["uptake"] == [0.0, REGISTRY["U_max"].default]
    assert rng["calcium"] == [0.0, REGISTRY["phi_Ca"].default]
    assert rng["n1"] == [0.0, 1.0] and rng["a1"] == [0.0, 1.0]
    lo, hi = rng["stress"]  # shared across both conditions
    smax = max(np.nanmax(ref.series["S"]), np.nanmax(alt.series["S"]))
    assert hi == pytest.approx(smax) and lo == 0.0


def test_levels_match_the_documented_mapping_exactly(runs):
    ref, alt, _ = runs
    pl = K.build_payload(ref, alt)
    for ci, res in ((0, ref), (1, alt)):
        lv = K.levels(pl, ci)
        for p in K.PROPS:
            lo, hi = dict((q["id"], q["range"]) for q in pl["props"])[p.id]
            expect = np.clip((np.asarray(res.series[p.var], float) - lo) / (hi - lo), 0, 1)
            np.testing.assert_allclose(lv[p.id], expect, rtol=0, atol=0)
            assert np.nanmin(lv[p.id]) >= 0 and np.nanmax(lv[p.id]) <= 1


# ------------------------------------------------------------------------------ cursor sync + playback
def test_payload_time_grid_equals_the_plot_grid(runs):
    ref, alt, _ = runs
    pl = K.build_payload(ref, alt)
    np.testing.assert_array_equal(np.array(pl["t"]), ref.series["t"])  # same index = same sample as Plotly
    assert pl["eps"] == K._clean(ref.series["eps"])
    assert pl["pulses"] == [list(p) for p in ref.pulses] and pl["n_pulses"] == dict(ref.request.protocol)["n"]


def test_playback_helpers_shared_with_explore():
    assert PB.TICK_S == 0.35
    assert PB.start_index(9, 10) == 0 and PB.start_index(4, 10) == 4
    i, more = PB.advance(0, 100, PB.frame_step(100))
    assert i > 0 and more


# ------------------------------------------------------------------------------ conditions
def test_reference_only_disables_the_altered_panel(runs):
    ref, _, _ = runs
    pl = K.build_payload(ref, None)
    assert pl["conditions"][0]["ok"] and not pl["conditions"][1]["ok"]
    # empty altered panel carries an actionable message telling the user how to populate it
    reason = pl["conditions"][1]["reason"].lower()
    assert "hypothetical altered condition" in reason and "run" in reason


def test_both_conditions_present_and_distinct(runs):
    ref, alt, _ = runs
    pl = K.build_payload(ref, alt)
    assert [c["key"] for c in pl["conditions"]] == ["ref", "alt"]
    assert pl["conditions"][0]["end_state"] == "recovered"
    assert pl["conditions"][1]["end_state"] == "persistent"
    assert "altered" in pl["conditions"][1]["condition"].lower()


# ------------------------------------------------------------------------------ bad / missing data
def test_missing_reference_is_unavailable():
    bad = eb.RunResult(ok=False, request=eb.RunRequest.from_named("A"), errors=["no baseline"])
    pl = K.build_payload(bad)
    assert pl["status"] == "unavailable" and "no baseline" in pl["reason"]


def test_failed_altered_condition_is_reported(runs):
    ref, _, _ = runs
    pl = K.build_payload(ref, None, altered_error="Not simulated: no stable baseline")
    assert pl["conditions"][0]["ok"] and not pl["conditions"][1]["ok"]
    assert "no stable baseline" in pl["conditions"][1]["reason"]


def test_mismatched_time_grid_disables_altered_panel(runs):
    ref, alt, _ = runs
    import copy
    alt2 = copy.copy(alt)
    alt2.series = dict(alt.series)
    alt2.series["t"] = np.asarray(alt.series["t"])[:-5]
    pl = K.build_payload(ref, alt2)
    assert pl["conditions"][0]["ok"] and not pl["conditions"][1]["ok"]
    assert any("time grid" in m for m in pl["issues"])


# ------------------------------------------------------------------------------ performance
def test_payload_builds_quickly_and_is_json_serializable(runs):
    ref, alt, _ = runs
    t0 = time.perf_counter()
    pl = K.build_payload(ref, alt)
    dt = time.perf_counter() - t0
    s = json.dumps(pl)
    assert dt < 1.0 and len(s) < 6_000_000  # a full two-condition trajectory, well under a few MB
    assert len(pl["t"]) == len(ref.series["t"])


# ------------------------------------------------------------------------------ component wrapper handshake
def test_component_args_send_payload_once_then_only_the_cursor(runs):
    ref, alt, _ = runs
    pl = K.build_payload(ref, alt)
    first = CVW.component_args(pl, cursor=10, playing=True, tick_ms=350, have_hash=None)
    assert first["payload"] is pl and first["hash"] == pl["hash"]
    assert first["colors"] == dict(T.FAMILY_COLORS)
    again = CVW.component_args(pl, cursor=20, playing=False, tick_ms=350, have_hash=pl["hash"])
    assert again["payload"] is None and again["cursor"] == 20 and again["playing"] is False


# ------------------------------------------------------------------------------ JS unit tests (pure core)
def test_javascript_core_unit_tests_pass():
    import shutil
    node = shutil.which("node")
    if not node:
        pytest.skip("node not available")
    r = subprocess.run([node, str(ROOT / "tests" / "js" / "test_circuit_core.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "tests passed" in r.stdout


def test_no_model_equations_in_the_javascript():
    js = (ROOT / "app" / "components" / "circuit" / "index.html").read_text() \
        + (ROOT / "app" / "components" / "circuit" / "circuit_core.js").read_text()
    for token in ("sigmoid", "Math.exp", "dS/dt", "k_Ad", "tau_", "kappa", "/dt"):
        assert token not in js, token


# ------------------------------------------------------------------------------ page renders with the component
def test_explore_page_renders_with_circuit_enabled():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=180).run()
    at.switch_page("views/explore.py").run()
    assert not at.exception, at.exception
    assert at.session_state["ex_show_circuit"] is True
    at.sidebar.radio[0].set_value("Hypothetical altered condition").run()
    [b for b in at.button if b.label == "G1"][0].click().run()
    [b for b in at.button if "Run simulation" in b.label][0].click().run()
    assert not at.exception, at.exception

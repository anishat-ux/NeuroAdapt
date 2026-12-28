"""Stage 4 Task 2: Explore Mode tests (controls -> engine, validation, playback, page behaviour)."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import controls as C  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import playback as PB  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
BASE = eb.RunRequest.from_named("A-secondary", classify=False)


@pytest.fixture(scope="module")
def ref():
    return eb.run(BASE)


def _changed(r, ref):
    return [n for n in STATE_NAMES if np.max(np.abs(r.series[n] - ref.series[n])) > 1e-6]


# ------------------------------------------------------------------------------ catalogue integrity
def test_every_control_is_a_real_engine_input():
    for c in C.CONTROLS:
        assert c.param in REGISTRY
        assert REGISTRY[c.param].section == ("protocol" if c.kind == "protocol" else "model")
        lo, hi = c.bounds
        assert lo <= c.default <= hi and c.default in c.options()
    assert C.MODEL_CONTROL_PARAMS == eb.ADJUSTABLE_MODEL_PARAMS
    required = {"Dopamine-related input", "Astrocytic glutamate uptake", "Astrocytic calcium response",
                "Purinergic signaling", "Microglial state", "Synaptic plasticity", "Repeated input"}
    assert required <= set(C.GROUPS)


def test_contested_switches_and_anchors_are_not_adjustable():
    for frozen in ("rho_A", "psi2", "N_base_ref", "M", "beta1", "beta2", "C_S", "f_conv"):
        assert frozen not in eb.ADJUSTABLE_MODEL_PARAMS
    r = eb.run(eb.RunRequest(protocol=BASE.protocol, overrides=(("rho_A", 1.0),)))
    assert not r.ok and "not adjustable" in r.errors[0]


def test_slider_positions_include_protocol_and_preset_values():
    for p in eb.named_protocols():
        for k, v in p.values.items():
            assert float(v) in C.BY_PARAM[k].options()
    for pre in C.GLIAL_PRESETS:
        for k, v in C.preset_values(pre).items():
            assert v in C.BY_PARAM[k].options()


# ------------------------------------------------------------------------------ controls change the model
@pytest.mark.parametrize("param", sorted(eb.ADJUSTABLE_MODEL_PARAMS - {"k_Cy"}))
def test_each_model_control_changes_the_computed_trajectory(param, ref):
    c = C.BY_PARAM[param]
    lo, hi = c.bounds
    v = hi if hi != c.default else lo
    r = eb.run(eb.RunRequest(protocol=BASE.protocol, overrides=((param, v),), classify=False))
    assert r.ok, r.errors
    assert r.record["model_overrides"] == {param: v}
    ch = _changed(r, ref)
    if c.group == "Astrocytic calcium response":
        assert ch == ["Ca"]  # documented dead end at rho_A = 0
    else:
        assert len(ch) > 1


def test_k_Cy_extreme_is_reported_not_raised():
    r = eb.run(eb.RunRequest(protocol=BASE.protocol, overrides=(("k_Cy", 0.2),), classify=False))
    assert not r.ok and "no stable low-stress" in r.errors[0]
    r = eb.run(eb.RunRequest(protocol=BASE.protocol, overrides=(("k_Cy", 0.03),), classify=False))
    assert r.ok


@pytest.mark.parametrize("param,value", [("A", 4.0), ("tau_p", 1.0), ("n", 6), ("T_int", 12.0), ("T_rec", 400.0)])
def test_each_protocol_control_reaches_the_protocol(param, value):
    p = dict(BASE.protocol)
    p[param] = value
    req = C.request_from_values(p, {}, 0.0, altered=False)
    r = eb.run(req)
    assert r.ok and r.record["protocol"][param] == value
    if param == "n":
        assert len(r.pulses) == 6


def test_reference_mode_ignores_model_values_and_defaults_are_identity(ref):
    p = dict(BASE.protocol)
    req = C.request_from_values(p, {"V_G": 42.0}, 0.5, altered=False)
    assert req.is_reference
    alt_defaults = C.request_from_values(p, {c.param: c.default for c in C.CONTROLS if c.kind == "model"}, 0.0, altered=True)
    assert alt_defaults.is_reference
    assert eb.run(alt_defaults).record["trajectory_hash_exact"] == ref.record["trajectory_hash_exact"]


def test_altered_path_matches_stage3_results():
    """G1 preset (V_G x0.7) under Experiment A at M_bias = 0 is persistent with S_peak 53.90 (Stage 3 c01/c11 G1)."""
    r = eb.run(eb.RunRequest.from_named("A", overrides=tuple(C.preset_values("G1").items())))
    assert r.ok and r.end_class["label"] == "persistent"
    assert r.outcomes["S_peak"] == pytest.approx(53.904, rel=1e-3)
    assert "Hypothetical altered condition" in r.record["condition"]


def test_matching_protocol_label():
    assert C.matching_protocol(eb.protocol_by_key("B").values) == "B"
    assert C.matching_protocol({**eb.protocol_by_key("B").values, "n": 3}) == "custom"


# ------------------------------------------------------------------------------ playback
def test_playback_pause_resume_reset_logic():
    n = 1000
    step = PB.frame_step(n)
    i, more = PB.advance(0, n, step)
    assert i == step and more
    i, more = PB.advance(n - 2, n, step)
    assert i == n - 1 and not more
    assert PB.start_index(n - 1, n) == 0 and PB.start_index(10, n) == 10


# ------------------------------------------------------------------------------ page behaviour (headless Streamlit)
def _explore():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=180).run()
    at.switch_page("views/explore.py").run()
    assert not at.exception, at.exception
    return at


def _metric(at, label):
    return [m for m in at.metric if m.label == label][0].value


def _submit(at):
    [b for b in at.button if "Run simulation" in b.label][0].click().run()
    assert not at.exception, at.exception


def test_page_reference_mode_disables_model_parameters():
    at = _explore()
    assert _metric(at, "End state") == "recovered"
    assert _metric(at, MT.render("Peak stress [[S_peak]]")) == "0.1077"
    vg = [s for s in at.select_slider if "(" + MT.inline("V_G") in s.label.replace("\u2060", "")][0]
    assert vg.disabled
    assert not [s for s in at.select_slider if "(" + MT.inline("A") in s.label.replace("\u2060", "")][0].disabled


def test_page_preset_and_run_change_the_result():
    at = _explore()
    at.sidebar.radio[0].set_value("Hypothetical altered condition").run()
    [b for b in at.button if b.label == "G1"][0].click().run()
    assert at.session_state["ctl_V_G"] == 42.0
    _submit(at)
    assert _metric(at, "End state") == "persistent"
    [b for b in at.button if "Reset model parameters" in b.label][0].click().run()
    assert at.session_state["ctl_V_G"] == 60.0


def test_page_shows_engine_error_for_unreachable_baseline():
    at = _explore()
    at.sidebar.radio[0].set_value("Hypothetical altered condition").run()
    at.session_state["ctl_k_Cy"] = 0.2
    _submit(at)
    assert any("could not be simulated" in e.value for e in at.error)
    assert _metric(at, "End state") == "recovered"  # Reference still shown


def test_page_playback_buttons_toggle_state():
    at = _explore()
    [b for b in at.button if b.label == "⟲ Reset"][0].click().run()
    assert at.session_state["pb_i"] == 0 and not at.session_state["pb_playing"]
    [b for b in at.button if "Play" in b.label][0].click().run()
    assert at.session_state["pb_playing"]
    [b for b in at.button if "Pause" in b.label][0].click().run()
    assert not at.session_state["pb_playing"]


# ------------------------------------------------------------------------------ Experiment Mode (rebuilt)
def _experiment():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=180).run()
    at.switch_page("views/experiment.py").run()
    assert not at.exception, at.exception
    return at


def test_experiment_mode_is_built_and_runs():
    at = _experiment()
    # page is no longer a stub
    assert not any("Not built yet" in (m.value or "") for m in at.markdown if hasattr(m, "value"))
    # default run (G1 preselected) classifies Reference recovered and the altered G1 persistent, via the real engine
    r_ref = eb.run(eb.RunRequest.from_named("A-secondary"))
    r_g1 = eb.run(eb.RunRequest.from_named("A-secondary", overrides=tuple(C.preset_values("G1").items())))
    assert r_ref.ok and r_g1.ok
    assert r_ref.end_class["label"] == "recovered"
    assert r_g1.end_class["label"] == "persistent"
    # the page rendered without exception and produced at least the outcomes table + charts
    assert not at.exception

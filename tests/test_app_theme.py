"""Light / Dark theme: palettes, Plotly templates, circuit palette, session-state persistence across pages and reruns."""
import sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import streamlit as st  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.ui import plots as P  # noqa: E402
from app.ui import theme as T  # noqa: E402
APP = str(ROOT / "app" / "streamlit_app.py")
def _lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def _contrast(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)
@pytest.fixture
def light():
    st.session_state[T.STATE_KEY] = "light"
    yield
    st.session_state[T.STATE_KEY] = "dark"
# --------------------------------------------------------------------------- palettes and templates
def test_both_palettes_define_the_same_keys_and_family_colours():
    assert set(T.PALETTES["dark"]) == set(T.PALETTES["light"])
    assert set(T.FAMILY["dark"]) == set(T.FAMILY["light"])
    for m in T.MODES:
        assert len(set(T.FAMILY[m].values())) == len(T.FAMILY[m])  # every family distinguishable
        assert T.PALETTES[m]["REFERENCE"] not in T.FAMILY[m].values()  # Reference grey is never a variable colour
def test_light_is_not_an_inversion_of_dark():
    for k in ("BG", "PANEL", "TEXT", "ACCENT"):
        assert T.PALETTES["light"][k] != T.PALETTES["dark"][k]
    assert T.FAMILY["light"] != T.FAMILY["dark"]
@pytest.mark.parametrize("mode", T.MODES)
def test_text_and_data_colours_have_readable_contrast(mode):
    p = T.PALETTES[mode]
    assert _contrast(p["TEXT"], p["BG"]) >= 7
    assert _contrast(p["MUTED"], p["BG"]) >= 4.5 and _contrast(p["MUTED"], p["PANEL"]) >= 4.5
    assert _contrast(p["TECH"], p["BG"]) >= 4.5
    assert _contrast(p["ACCENT_TEXT"], p["BG"]) >= 4.5
    assert _contrast(p["REFERENCE"], p["PLOT_BG"]) >= 4.5
    assert _contrast(p["PULSE_TEXT"], p["PANEL"]) >= 4.5
    for fam, c in T.FAMILY[mode].items():
        assert _contrast(c, p["PLOT_BG"]) >= 3.0, (mode, fam)  # graph lines stay distinguishable from the plot area
def test_plotly_templates_registered_and_follow_the_mode(light):
    import plotly.io as pio
    assert T.TEMPLATE == "neuroadapt_light"
    assert pio.templates["neuroadapt_light"].layout.paper_bgcolor == T.PALETTES["light"]["PANEL"]
    assert pio.templates["neuroadapt_dark"].layout.paper_bgcolor == T.PALETTES["dark"]["PANEL"]
def test_default_mode_is_dark_outside_a_session():
    st.session_state.pop(T.STATE_KEY, None)
    assert T.mode() == "dark" and T.TEMPLATE == "neuroadapt_dark" and T.REFERENCE == T.PALETTES["dark"]["REFERENCE"]
def test_css_is_built_once_from_variables_for_each_mode():
    d, l = T.build_css("dark"), T.build_css("light")
    assert "color-scheme: dark" in d and "color-scheme: light" in l
    assert T.PALETTES["dark"]["BG"] in d and T.PALETTES["light"]["BG"] in l
    assert d.split(":root", 1)[1].split("}", 1)[1] == l.split(":root", 1)[1].split("}", 1)[1]  # identical rules, only variables differ
# --------------------------------------------------------------------------- figures and circuit follow the mode
def test_figures_use_the_active_modes_colours(light):
    r = eb.run(eb.RunRequest.from_named("A-secondary", classify=False))
    a = eb.run(eb.RunRequest.from_named("A-secondary", overrides=(("V_G", 42.0),), classify=False))
    fig, _ = P.group_figure(a, ["G"], reference=r)
    ref, alt = fig.data[0], fig.data[1]
    assert ref.line.dash == "dash" and ref.line.color == T.PALETTES["light"]["REFERENCE"]
    assert alt.line.dash is None and alt.line.color == T.FAMILY["light"]["glutamate"]
    assert fig.layout.template.layout.paper_bgcolor == T.PALETTES["light"]["PANEL"]
    pulse_text = [an.font.color for an in fig.layout.annotations if an.name == "pulse"]
    assert pulse_text and set(pulse_text) == {T.PALETTES["light"]["PULSE_TEXT"]}
def test_circuit_component_receives_the_active_palette(light):
    from app.core import circuit as K
    from app.ui import circuit_view as CVW
    r = eb.run(eb.RunRequest.from_named("A-secondary"))
    args = CVW.component_args(K.build_payload(r, None), cursor=0, playing=False, tick_ms=350, have_hash=None)
    assert args["theme"]["bg"] == T.PALETTES["light"]["BG"] and args["colors"] == T.FAMILY["light"]
    st.session_state[T.STATE_KEY] = "dark"
    args = CVW.component_args(K.build_payload(r, None), cursor=0, playing=False, tick_ms=350, have_hash=None)
    assert args["theme"]["bg"] == T.PALETTES["dark"]["BG"]
def test_no_view_hardcodes_a_colour():
    import re
    for f in list((ROOT / "app" / "views").glob("*.py")) + [ROOT / "app" / "ui" / "plots.py", ROOT / "app" / "ui" / "param_ui.py"]:
        assert not re.search(r"#[0-9A-Fa-f]{6}\b", f.read_text()), f.name
# --------------------------------------------------------------------------- toggle, persistence (AppTest)
def _app():
    from streamlit.testing.v1 import AppTest
    return AppTest.from_file(APP, default_timeout=240).run()
def test_toggle_switches_and_persists_across_pages_and_reruns():
    at = _app()
    assert at.session_state[T.STATE_KEY] == "dark"
    toggle = at.sidebar.segmented_control[0]
    assert len(toggle.options) == 2
    toggle.set_value(toggle.options[1]).run()
    assert at.session_state[T.STATE_KEY] == "light"
    css = [m.value for m in at.markdown if "<style>" in (m.value or "")]
    assert css and "color-scheme: light" in css[-1]
    for page in ("views/explore.py", "views/experiment.py", "views/visualize.py", "views/tutorial.py",
                 "views/modules.py", "views/model_notes.py", "views/home.py"):
        at.switch_page(page).run()
        assert not at.exception, (page, at.exception)
        assert at.session_state[T.STATE_KEY] == "light", page
        assert at.sidebar.segmented_control[0].value.endswith("Light"), page  # the toggle shows the same state everywhere
def test_theme_survives_a_simulation_run_and_can_return_to_dark():
    at = _app()
    t = at.sidebar.segmented_control[0]
    t.set_value(t.options[1]).run()
    at.switch_page("views/explore.py").run()
    [b for b in at.button if "Run simulation" in b.label][0].click().run()
    assert not at.exception and at.session_state[T.STATE_KEY] == "light"
    t = at.sidebar.segmented_control[0]
    t.set_value(t.options[0]).run()
    assert at.session_state[T.STATE_KEY] == "dark"
    assert "color-scheme: dark" in [m.value for m in at.markdown if "<style>" in (m.value or "")][-1]
def test_theme_link_parameter_sets_the_initial_mode():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240)
    at.query_params["theme"] = "light"
    at.run()
    assert at.session_state[T.STATE_KEY] == "light"
def test_slider_help_icon_is_readable_in_light_and_unchanged_in_dark():
    assert T.PALETTES["dark"]["HELP_ICON"] == "rgba(214, 226, 238, 0.6)"  # exactly what Streamlit drew in Dark before
    assert _contrast(T.PALETTES["light"]["HELP_ICON"], T.PALETTES["light"]["SIDEBAR"]) >= 4.5
    assert "--na-help-icon" in T.build_css("light") and "stTooltipIcon" in T.build_css("dark")

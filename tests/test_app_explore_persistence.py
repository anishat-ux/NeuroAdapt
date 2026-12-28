"""Explore keeps its inputs when the user leaves the page and comes back (and when the theme is switched).
Streamlit drops the value of a keyed widget whenever the page that owns it is not rendered; Explore restores its inputs from
a small shadow copy (see `_restore` / `_save` in app/views/explore.py). Nothing here touches the model or its defaults."""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core import controls as C  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app" / "streamlit_app.py")
OTHER_PAGES = ("views/modules.py", "views/experiment.py", "views/visualize.py", "views/home.py")
def _app():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    at.switch_page("views/explore.py").run()
    assert not at.exception, at.exception
    return at
def _slider(at, sym):
    pat = re.compile(re.escape("(" + MT.inline(sym)) + r"[,)]")
    hits = [s for s in at.select_slider if pat.search(s.label.replace("\u2060", ""))]   # U+2060 only keeps punctuation attached
    assert len(hits) == 1, (sym, [s.label for s in at.select_slider])
    return hits[0]
def _values(at):
    """Every Explore input as the page currently shows it: symbol -> slider value (+ condition radio, protocol preset)."""
    out = {c.param: _slider(at, c.param).value for c in C.CONTROLS}
    out["M"] = _slider(at, "M").value
    out["condition"] = at.sidebar.radio[0].value
    out["preset"] = at.session_state["ex_proto"]
    return out
def _submit(at):
    [b for b in at.button if "Run simulation" in b.label][0].click().run()
    assert not at.exception, at.exception
def _banner(at):
    return any("Inputs changed" in (i.value or "") for i in at.info)
def _metric(at, label):
    return [m for m in at.metric if m.label == label][0].value
def _go(at, page):
    at.switch_page(page).run()
    assert not at.exception, (page, at.exception)
def _modified_run(at):
    """Switch to the altered condition, change several protocol inputs and model parameters, press Run."""
    at.sidebar.radio[0].set_value("Hypothetical altered condition").run()
    pick = lambda p, off: C.BY_PARAM[p].options()[C.BY_PARAM[p].options().index(C.BY_PARAM[p].default) + off]
    chosen = {"A": 3.0, "n": 3.0, "T_int": pick("T_int", 3), "V_G": 42.0, "phi_Ca": pick("phi_Ca", 2), "k_Ad": pick("k_Ad", -2)}
    for sym, v in chosen.items():
        _slider(at, sym).set_value(v)
    _submit(at)
    for sym, v in chosen.items():
        assert _slider(at, sym).value == v, sym  # the run itself accepted every change
    return chosen
def test_modified_inputs_survive_leaving_and_returning_to_explore():
    at = _app()
    chosen = _modified_run(at)
    before, req, endstate, speak = _values(at), at.session_state["ex_req"], _metric(at, "End state"), _metric(at, MT.render("Peak stress [[S_peak]]"))
    assert not _banner(at)
    for page in OTHER_PAGES:
        _go(at, page)
        _go(at, "views/explore.py")
        assert _values(at) == before, page                       # nothing reset to a default or to the minimum
        for sym, v in chosen.items():
            assert _slider(at, sym).value == v, (page, sym)
        assert not _banner(at), page                              # restored inputs still equal the last run
        assert at.session_state["ex_req"] == req, page            # and no run was triggered by navigating
        assert (_metric(at, "End state"), _metric(at, MT.render("Peak stress [[S_peak]]"))) == (endstate, speak), page
def test_default_inputs_are_still_shown_as_defaults_after_a_round_trip():
    at = _app()
    before = _values(at)
    assert before["condition"].startswith("Reference") and before["A"] == C.BY_PARAM["A"].default
    _go(at, "views/modules.py")
    _go(at, "views/explore.py")
    assert _values(at) == before and not _banner(at)
def test_unrun_preset_edits_are_kept_and_still_flagged_as_not_run():
    at = _app()
    at.sidebar.radio[0].set_value("Hypothetical altered condition").run()
    req, endstate = at.session_state["ex_req"], _metric(at, "End state")
    [b for b in at.button if b.label == "G1"][0].click().run()   # edits the sliders but does not run
    assert _slider(at, "V_G").value == 42.0 and _banner(at)
    _go(at, "views/experiment.py")
    _go(at, "views/explore.py")
    assert _slider(at, "V_G").value == 42.0
    assert _banner(at)                                           # still marked "Inputs changed": the distinction is kept
    assert at.session_state["ex_req"] == req and _metric(at, "End state") == endstate  # nothing ran on its own
    _submit(at)                                                  # only the explicit run computes it
    assert at.session_state["ex_req"] != req and not _banner(at) and _metric(at, "End state") == "persistent"
def test_switching_light_dark_does_not_reset_explore_inputs():
    at = _app()
    chosen = _modified_run(at)
    before, req = _values(at), at.session_state["ex_req"]
    for idx in (1, 0, 1):                                        # Light, Dark, Light
        t = at.sidebar.segmented_control[0]
        t.set_value(t.options[idx]).run()
        assert not at.exception, at.exception
        assert _values(at) == before and not _banner(at) and at.session_state["ex_req"] == req
    _go(at, "views/modules.py")
    _go(at, "views/explore.py")
    assert _values(at) == before and not _banner(at)
    for sym, v in chosen.items():
        assert _slider(at, sym).value == v, sym

"""Phase 7 tests for the interface redesign: parameter labels/units/ranges, tutorial coverage, navigation, categories.

These complement the existing app tests (graph-data-matches-sim, stimulation markers, circuit-vs-trajectory,
reference-vs-altered) in test_app_visualize.py / test_app_circuit.py / test_app_explore.py.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import controls as C  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import param_guide as PG  # noqa: E402
from app.ui import param_ui as PU  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
ADJUSTABLE = set(eb.ADJUSTABLE_MODEL_PARAMS) | set(C.PROTOCOL_CONTROL_PARAMS) | {"M"}


# --------------------------------------------------------------- parameter guide: mapping, units, ranges
def test_guide_covers_exactly_the_adjustable_parameters():
    assert set(PG.GUIDE) == ADJUSTABLE


def test_guide_symbol_is_a_real_registry_key_and_facts_match_registry():
    for p, g in PG.GUIDE.items():
        assert p in REGISTRY, p
        assert g.symbol == p
        s = REGISTRY[p]
        # unit matches the registry (normalized) -> labels cannot invent units
        ru = s.unit
        assert g.unit == ("dimensionless" if ru in ("-", "", None) else ru), p
        # default and bounds come live from the registry
        assert g.default == float(s.default)
        lo, hi = s.sample_range
        assert g.bounds == (float(lo), float(hi))
        assert lo <= g.default <= hi


def test_model_controls_map_to_model_section_protocol_to_protocol():
    for c in C.CONTROLS:
        s = REGISTRY[c.param]
        assert s.section == ("model" if c.kind == "model" else "protocol"), c.param


def test_categories_are_only_the_five_model_categories_and_cover_all_params():
    assert len(PG.CATEGORIES) == 5
    bycat = PG.by_category()
    covered = {g.param for gs in bycat.values() for g in gs}
    assert covered == ADJUSTABLE
    assert all(cat in PG.CATEGORIES for cat in bycat)


def test_increase_decrease_and_equation_present_for_every_parameter():
    for p, g in PG.GUIDE.items():
        assert g.increase.strip() and g.decrease.strip()
        assert g.equation.strip() and g.represents.strip()


def test_evidence_status_is_read_not_invented_and_never_claims_calibration():
    for p in PG.GUIDE:
        s = PG.evidence_status(p)
        assert s  # non-empty
        assert "calibrated" not in s.lower() or "not" in s.lower()
    # abstract bias knob carries no biological interpretation and keeps its 'challenged' assessment
    assert "challenged" in PG.evidence_status("M")
    assert "biological" not in PG.GUIDE["M"].represents.lower() or "NOT" in PG.GUIDE["M"].represents
    # params with no evidence row are honestly marked, not given a fabricated status
    for p in ("eta2", "k_Cy", "k_E", "k_off", "tau_Ca", "T_rec"):
        if p in PG.GUIDE:
            assert "no dedicated evidence" in PG.evidence_status(p)


def test_tooltip_and_explanation_include_required_fields():
    g = PG.GUIDE["V_G"]
    tip = PU.tooltip("V_G")
    for token in (g.name, g.symbol, MT.unit(g.unit)):  # the unit is typeset ($\mathrm{h}^{-1}$), not the plain "1/h"
        assert token in tip
    assert "Increasing" in tip and "Decreasing" in tip and "Status" in tip
    assert PU.slider_label("V_G").startswith(g.name)


# --------------------------------------------------------------- navigation
def test_navigation_has_the_six_sections_and_pages_exist():
    src = (ROOT / "app" / "streamlit_app.py").read_text()
    for title in ("Home", "Tutorial & Guide", "Explore the Model", "Experiments",
                  "Results & Visualizations", "About the Model"):
        assert f'title="{title}"' in src, title
    for page in ("home.py", "tutorial.py", "explore.py", "experiment.py", "visualize.py", "model_notes.py"):
        assert (ROOT / "app" / "views" / page).exists(), page


# --------------------------------------------------------------- tutorial coverage
def test_tutorial_dictionary_covers_every_adjustable_variable():
    """The tutorial builds its dictionary from PG.by_category(); assert that source covers all adjustable params."""
    covered = {g.param for gs in PG.by_category().values() for g in gs}
    assert covered == ADJUSTABLE
    # the tutorial page references the dictionary generator and the circuit legend source
    tut = (ROOT / "app" / "views" / "tutorial.py").read_text()
    assert "PG.by_category()" in tut and "param_guide" in tut
    for section in ("What is NeuroAdapt", "neural circuit", "How to use", "Parameter dictionary",
                    "Understanding the graphs", "Experiment Mode", "Scientific limitations"):
        assert section in tut, section


# --------------------------------------------------------------- Phase 3: technical metadata off the main view
def test_config_hash_and_engine_version_only_under_advanced_on_home():
    home = (ROOT / "app" / "views" / "home.py").read_text()
    # both must appear only inside the Advanced information expander
    adv = home.split('with st.expander("Advanced information', 1)
    assert len(adv) == 2, "Advanced information expander missing on Home"
    before = adv[0]
    assert "config_hash" not in before and "engine_version" not in before
    assert "json.dumps(res.record" not in before  # reproducibility JSON is inside Advanced only


# --------------------------------------------------------------- pages render
def test_all_six_pages_render_without_exception():
    from streamlit.testing.v1 import AppTest
    pages = ["views/home.py", "views/tutorial.py", "views/explore.py",
             "views/experiment.py", "views/visualize.py", "views/model_notes.py"]
    for pg in pages:
        at = AppTest.from_file(APP, default_timeout=240).run()
        at.switch_page(pg).run()
        assert not at.exception, (pg, at.exception)
        assert not at.error, (pg, [e.value for e in at.error])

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
def test_navigation_has_two_groups_with_expected_pages():
    """After the redesign the navigation is two grouped menus (EXPERIMENT, LEARN & UNDERSTAND),
    rendered at the top, with Model Modules no longer a user-facing page."""
    src = (ROOT / "app" / "streamlit_app.py").read_text()
    assert '"Experiment"' in src and '"Learn & Understand"' in src
    assert 'position="top"' in src
    for title in ("Experiment Dashboard", "Configure & Run Experiments", "Five Brain Profiles",
                  "Saved Results", "Compare Experiments",
                  "Explore the Model", "Tutorial", "User Guide", "Neuroscience & Model Concepts"):
        assert f'title="{title}"' in src, title
    for page in ("home.py", "experiment.py", "five_brain_profiles.py", "saved_results.py",
                 "compare_experiments.py", "explore.py", "tutorial.py", "user_guide.py", "concepts.py"):
        assert (ROOT / "app" / "views" / page).exists(), page


def test_model_modules_is_not_a_user_facing_page_but_functionality_is_preserved():
    """Model Modules is removed from navigation; its content is relocated into Neuroscience &
    Model Concepts, and the underlying model code is untouched."""
    src = (ROOT / "app" / "streamlit_app.py").read_text()
    # no visible "Model Modules" menu entry: the modules page is only registered hidden (as a section)
    assert 'title="Model Modules"' not in src                 # the exact visible title is gone
    assert 'title="Model Modules (section)"' in src and 'visibility="hidden"' in src
    # the module view still exists and exposes a render() the concepts page embeds as a tab
    from app.views import modules as VMOD
    from app.core import modules as M
    assert hasattr(VMOD, "render")
    assert len(M.MODULES) >= 1  # underlying scientific module definitions remain


# --------------------------------------------------------------- educational coverage
def test_parameter_guide_covers_every_adjustable_variable():
    """The verified parameter guide (the source the educational pages build from) covers all adjustable params."""
    covered = {g.param for gs in PG.by_category().values() for g in gs}
    assert covered == ADJUSTABLE


def test_user_guide_and_explore_document_the_parameters_from_the_guide():
    """After the redesign the parameter reference lives in the User Guide and Explore, built from PG."""
    ug = (ROOT / "app" / "views" / "user_guide.py").read_text()
    exp = (ROOT / "app" / "views" / "explore.py").read_text()
    assert "param_guide" in ug and "PG.GUIDE" in ug          # User Guide builds its parameter table from the guide
    assert "PG.by_category()" in exp                          # Explore's "17 settings" section is generated from the guide


def test_tutorial_is_a_stepwise_workflow_walkthrough():
    """The Tutorial is now a practical step-by-step walkthrough matching the redesigned interface."""
    tut = (ROOT / "app" / "views" / "tutorial.py").read_text()
    for marker in ("Five Brain Profiles", "Run this profile and save", "Run all five",
                   "Saved Results", "Compare Experiments", "Custom Brain"):
        assert marker in tut, marker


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
def test_all_navigation_pages_render_without_exception():
    from streamlit.testing.v1 import AppTest
    pages = ["views/home.py", "views/experiment.py", "views/five_brain_profiles.py",
             "views/saved_results.py", "views/compare_experiments.py",
             "views/explore.py", "views/tutorial.py", "views/user_guide.py", "views/concepts.py"]
    for pg in pages:
        at = AppTest.from_file(APP, default_timeout=240).run()
        at.switch_page(pg).run()
        assert not at.exception, (pg, at.exception)
        assert not at.error, (pg, [e.value for e in at.error])


# --------------------------------------------------------------- five-profile discoverability
def test_five_brain_profiles_page_is_registered_in_the_experiment_group():
    """The five-profile workflow is reachable from the EXPERIMENT navigation group."""
    src = (ROOT / "app" / "streamlit_app.py").read_text()
    assert 'title="Five Brain Profiles"' in src
    assert (ROOT / "app" / "views" / "five_brain_profiles.py").exists()
    # shared workspace still defines the reusable render() the EXPERIMENT pages call
    from app.views import saved_experiments as SE
    assert hasattr(SE, "render")


def _all_text(at):
    chunks = []
    for attr in ("markdown", "info", "caption", "subheader", "header", "title"):
        for el in getattr(at, attr):
            chunks.append(str(getattr(el, "value", "")))
    return " ".join(chunks).lower()


def test_all_five_primary_profiles_appear_in_the_user_facing_selector():
    """Through the real entry point, the Five Brain Profiles page's Profile dropdown must list
    all five primary profiles (plus Custom Brain), sourced from PR."""
    from streamlit.testing.v1 import AppTest
    from app.core import profiles as PR
    at = AppTest.from_file(APP, default_timeout=240).run()
    at.switch_page("views/five_brain_profiles.py").run()
    assert not at.exception, at.exception
    sel = next((s for s in at.selectbox if s.key == "se_profile"), None)
    assert sel is not None, "Profile selectbox not found"
    opts = list(sel.options)
    for k in PR.PRIMARY_KEYS:
        assert PR.load_primary(k).name in opts, k
    assert any("Custom Brain" in o for o in opts)


def test_dashboard_and_explore_point_to_the_five_profile_workflow():
    """Discoverability: the Experiment Dashboard and Explore both direct users to Five Brain Profiles."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    home = _all_text(at)
    assert "five brain profiles" in home

    at2 = AppTest.from_file(APP, default_timeout=240).run()
    at2.switch_page("views/explore.py").run()
    assert not at2.exception, at2.exception
    ex = _all_text(at2)
    assert "five brain profiles" in ex

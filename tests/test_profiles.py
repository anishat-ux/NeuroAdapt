"""Checkpoint 2: experimental profiles, Custom Brain, slider grouping, configuration isolation and parameter snapshots."""
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import controls as C  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import profiles as PR  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402

DISORDER = ("bd_inspired", "mdd_inspired", "scz_inspired", "adhd_inspired")


@pytest.fixture()
def tmp_profiles(tmp_path):
    """A copy of profiles/ so save tests never touch the real files."""
    base = tmp_path / "profiles"
    shutil.copytree(PR.PROFILE_DIR, base)
    return base


# ------------------------------------------------------------------------------ 1. frozen Reference unchanged
def test_frozen_reference_configuration_is_unchanged():
    assert all(eb.frozen_status().values())
    assert eb.load_engine().config_hash == eb.FROZEN_CONFIG_HASH


def test_reference_profile_reads_values_from_the_frozen_config_not_from_its_file():
    doc = json.loads((PR.PROFILE_DIR / "primary" / "reference.json").read_text())
    assert "parameter_values" not in doc and doc["config_hash"] == eb.FROZEN_CONFIG_HASH
    ref = PR.load_reference()
    mp = eb.load_engine().mp
    assert dict(ref.values) == {p: float(getattr(mp, p)) for p in PR.MODEL_PARAMS}
    assert ref.M_bias == 0.0 and ref.kind == "reference" and not ref.editable and ref.request().is_reference


def test_reference_loading_fails_if_the_recorded_config_hash_differs(tmp_profiles):
    f = tmp_profiles / "primary" / "reference.json"
    doc = json.loads(f.read_text()); doc["config_hash"] = "0" * 64; f.write_text(json.dumps(doc))
    with pytest.raises(PR.ProfileError):
        PR.load_reference(tmp_profiles)


# ------------------------------------------------------------------------------ 2. five profiles load independently
def test_all_five_primary_profiles_load_with_the_required_fields():
    ps = PR.load_primary_all()
    assert [p.key for p in ps] == list(PR.PRIMARY_KEYS)
    for p in ps:
        d = p.to_dict()
        for f in ("name", "description", "parameter_values", "evidence_status", "hypothetical", "clinically_validated"):
            assert f in d, (p.key, f)
        assert d["clinically_validated"] is False and len(d["parameter_values"]) == 16


def test_disorder_profiles_are_hypothetical_unparameterized_and_equal_the_reference():
    ref = PR.load_reference()
    for k in DISORDER:
        p = PR.load_primary(k)
        assert p.kind == "primary" and p.hypothetical and not p.parameterized
        assert dict(p.values) == dict(ref.values) and p.M_bias == 0.0 and p.changed_vs_reference() == {}
        assert "not a model of diagnosed individuals" in p.description.lower() and "not clinically validated" in p.description
        assert "NOT YET PARAMETERIZED" in p.status_note and "biological equivalence" in p.status_note
        assert p.parameter_settings == () and p.parameterization_status.startswith("unparameterized")


def test_candidate_directions_are_recorded_exactly_and_not_applied():
    c = {k: [dict(x) for x in PR.load_primary(k).candidate_directions] for k in DISORDER}
    assert [(x["parameter"], x["direction"], x["applied"], x["magnitude"]) for x in c["mdd_inspired"]] == [("V_G", "reduce", False, None)]
    assert [(x["parameter"], x["direction"], x["applied"]) for x in c["scz_inspired"]] == [("V_G", "reduce", False)]
    assert c["mdd_inspired"][0]["evidence_strength_in_review"].startswith("strong")
    assert c["scz_inspired"][0]["evidence_strength_in_review"].startswith("moderate")
    assert c["bd_inspired"] == [] and c["adhd_inspired"] == []
    assert "mixed evidence" in PR.load_primary("bd_inspired").evidence_status
    assert "insufficient evidence" in PR.load_primary("adhd_inspired").evidence_status
    for x in c["mdd_inspired"] + c["scz_inspired"]:
        assert "not independently" in x["citation_status"] and x["limitations"]


def test_m_bias_is_zero_in_primary_profiles_and_adjustable_only_in_custom_brain():
    for p in PR.load_primary_all():
        assert p.M_bias == 0.0 and not p.allows_m_bias
        with pytest.raises(PR.ProfileError):
            p.with_values(M_bias=0.25)
    cb = PR.custom_brain()
    assert cb.allows_m_bias and cb.with_values(M_bias=0.25).M_bias == 0.25 and cb.kind == "custom"


# ------------------------------------------------------------------------------ 3. same protocol for all five
def test_all_five_primary_requests_use_the_identical_locked_protocol():
    reqs = [p.request() for p in PR.load_primary_all()]
    proto = dict(eb.protocol_by_key("A-secondary").values)
    assert PR.PRIMARY_PROTOCOL == "A-secondary"
    for r in reqs:
        assert r.protocol_label == "A-secondary" and dict(r.protocol) == proto and r.M == 0.0
    assert len({r.protocol for r in reqs}) == 1


def test_unparameterized_profiles_send_no_overrides():
    for k in DISORDER:
        assert PR.load_primary(k).request().overrides == ()


# ------------------------------------------------------------------------------ 4. isolation and snapshots
def test_profiles_are_immutable_and_edits_never_reach_another_profile():
    mdd, scz = PR.load_primary("mdd_inspired"), PR.load_primary("scz_inspired")
    with pytest.raises(TypeError):
        mdd.values["V_G"] = 30.0                                       # read-only mapping
    edited = mdd.with_values({"V_G": 42.0})
    assert edited.values["V_G"] == 42.0 and mdd.values["V_G"] == 60.0 and scz.values["V_G"] == 60.0
    assert PR.load_primary("mdd_inspired").values["V_G"] == 60.0       # the saved file is untouched
    assert PR.load_reference().values["V_G"] == 60.0
    assert edited.request().overrides == (("V_G", 42.0),) and scz.request().overrides == ()


def test_snapshot_is_complete_and_independent_of_later_changes():
    p = PR.custom_brain().with_values({"k_X7": 1.0}, M_bias=0.1)
    snap = p.snapshot()
    assert set(snap["parameter_values"]) == set(PR.MODEL_PARAMS) and snap["M_bias"] == 0.1
    assert snap["changed_vs_reference"] == {"k_X7": {"reference": 0.5, "profile": 1.0}, "M": {"reference": 0.0, "profile": 0.1}}
    assert snap["reference_config_hash"] == eb.FROZEN_CONFIG_HASH and len(snap["profile_content_hash"]) == 64
    p.with_values({"k_X7": 2.0})                                       # a later edit
    snap["parameter_values"]["k_X7"] = 99.0                            # mutating the snapshot
    assert p.values["k_X7"] == 1.0 and p.snapshot()["parameter_values"]["k_X7"] == 1.0


def test_content_hash_reflects_only_simulation_relevant_values():
    a, b = PR.load_primary("mdd_inspired"), PR.load_primary("adhd_inspired")
    assert a.content_hash() == b.content_hash() == PR.load_reference().content_hash()
    assert a.with_values({"V_G": 50.0}).content_hash() != a.content_hash()


# ------------------------------------------------------------------------------ validation
@pytest.mark.parametrize("values, msg", [({"V_G": 500.0}, "outside"), ({"V_G": float("nan")}, "finite"),
                                         ({"k_G": 5.0}, "frozen"), ({"bogus": 1.0}, "unknown")])
def test_invalid_values_are_rejected(values, msg):
    with pytest.raises(PR.ProfileError, match=msg):
        PR.custom_brain().with_values(values)


def test_bounds_are_the_existing_slider_bounds():
    for p in PR.MODEL_PARAMS:
        assert PR.bounds(p) == C.BY_PARAM[p].bounds == tuple(float(x) for x in REGISTRY[p].sample_range)


# ------------------------------------------------------------------------------ slider groups
def test_slider_categories_cover_exactly_the_adjustable_set_with_purinergic_separate():
    groups = dict(PR.CATEGORIES)
    assert set(PR.MODEL_PARAMS) == set(eb.ADJUSTABLE_MODEL_PARAMS) and len(PR.MODEL_PARAMS) == 16
    assert groups["Purinergic signaling"] == ("a_N", "k_E", "k_Ad", "r7")
    assert set(groups) == {"Astrocytic parameters", "Purinergic signaling", "Microglial parameters", "Synaptic plasticity"}
    assert not any("neuron" in g.lower() for g in groups)              # no empty neuronal group
    assert len(eb.ADJUSTABLE_MODEL_PARAMS) == 16 and "k_G" not in PR.MODEL_PARAMS


# ------------------------------------------------------------------------------ saving rules
def test_reference_can_never_be_saved(tmp_profiles):
    with pytest.raises(PR.ProfileError, match="locked"):
        PR.save_primary(PR.load_reference(tmp_profiles), confirm_overwrite=True, base=tmp_profiles)


def test_preset_overwrite_needs_confirmation_and_keeps_history(tmp_profiles):
    mdd = PR.load_primary("mdd_inspired", tmp_profiles).with_values({"V_G": 50.0})
    with pytest.raises(PR.ProfileError, match="confirmation"):
        PR.save_primary(mdd, base=tmp_profiles)
    assert PR.load_primary("mdd_inspired", tmp_profiles).values["V_G"] == 60.0
    PR.save_primary(mdd, confirm_overwrite=True, base=tmp_profiles)
    assert PR.load_primary("mdd_inspired", tmp_profiles).values["V_G"] == 50.0
    hist = list((tmp_profiles / "primary" / "history").glob("mdd_inspired_*.json"))
    assert len(hist) == 1 and json.loads(hist[0].read_text())["parameter_values"]["V_G"] == 60.0
    assert PR.load_primary("scz_inspired", tmp_profiles).values["V_G"] == 60.0      # other presets untouched
    assert PR.load_primary("mdd_inspired").values["V_G"] == 60.0                    # real repository file untouched


def test_custom_profiles_save_reload_and_never_overwrite_silently(tmp_profiles):
    p = PR.custom_brain().with_values({"s_M": 0.8}, M_bias=-0.2)
    saved = PR.save_custom(p, "Low sensing test", base=tmp_profiles)
    back = PR.load_custom(saved.key, tmp_profiles)
    assert back.values["s_M"] == 0.8 and back.M_bias == -0.2 and back.kind == "custom" and back.key == "low_sensing_test"
    with pytest.raises(PR.ProfileError, match="already exists"):
        PR.save_custom(p.with_values({"s_M": 0.5}), "Low sensing test", base=tmp_profiles)
    assert PR.load_custom("low_sensing_test", tmp_profiles).values["s_M"] == 0.8
    assert [c.key for c in PR.list_custom(tmp_profiles)] == ["low_sensing_test"]


@pytest.mark.parametrize("name", ["MDD test", "bipolar run", "Schizophrenia-like", "ADHD", "depressive model", "reference"])
def test_custom_names_cannot_claim_a_diagnosis_or_a_primary_name(tmp_profiles, name):
    with pytest.raises(PR.ProfileError):
        PR.save_custom(PR.custom_brain(), name, base=tmp_profiles)


def test_custom_profile_saved_from_a_disorder_preset_keeps_m_bias_zero(tmp_profiles):
    new = PR.save_custom(PR.load_primary("bd_inspired", tmp_profiles).with_values({"V_G": 40.0}), "uptake check", base=tmp_profiles)
    assert new.M_bias == 0.0 and new.meta["derived_from"] == "bd_inspired" and new.values["V_G"] == 40.0


# ------------------------------------------------------------------------------ page behaviour
@pytest.fixture()
def page():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=180).run()
    at.switch_page("views/saved_experiments.py").run()
    assert not at.exception, at.exception
    return at


def test_reference_sliders_are_locked(page):
    sl = list(page.select_slider)
    assert len(sl) == 17 and all(s.disabled for s in sl)
    assert any("Reference is locked" in m.value for m in page.info)


def test_disorder_profile_sliders_are_adjustable_modified_flag_and_reset(page):
    page.selectbox(key="se_profile").set_value("mdd_inspired").run()
    sl = {s.key.split("::")[-1]: s for s in page.select_slider}
    assert sum(not s.disabled for s in sl.values()) == 16 and sl["M"].disabled
    opts = C.BY_PARAM["V_G"].options()
    sl["V_G"].set_value(opts[1]).run()
    assert any("Modified" in w.value for w in page.warning)
    assert PR.load_primary("mdd_inspired").values["V_G"] == 60.0       # moving a slider saves nothing
    [b for b in page.button if b.label == "Reset to saved values"][0].click().run()
    assert any("Matches the saved values" in s.value for s in page.success)
    assert not page.exception


def test_slider_states_are_kept_per_profile(page):
    page.selectbox(key="se_profile").set_value("mdd_inspired").run()
    [s for s in page.select_slider if s.key.endswith("::V_G")][0].set_value(C.BY_PARAM["V_G"].options()[1]).run()
    page.selectbox(key="se_profile").set_value("scz_inspired").run()
    assert [s for s in page.select_slider if s.key.endswith("::V_G")][0].value == 60.0
    assert not any("Modified" in w.value for w in page.warning)


def test_custom_brain_enables_m_bias_and_page_states_not_parameterized(page):
    page.selectbox(key="se_profile").set_value(PR.CUSTOM_BRAIN_KEY).run()
    sl = {s.key.split("::")[-1]: s for s in page.select_slider}
    assert not sl["M"].disabled and all(not s.disabled for s in sl.values())
    assert any("not yet been parameterized" in w.value and "biological equivalence" in w.value for w in page.warning)


# ------------------------------------------------------------------------------ applied-value metadata
def test_candidate_directions_separate_finding_from_direction_and_carry_no_value():
    for k in ("mdd_inspired", "scz_inspired"):
        c = dict(PR.load_primary(k).candidate_directions[0])
        assert c["finding"] and c["direction"] == "reduce" and c["applied"] is False and c["magnitude"] is None
        assert "value" not in c and "value_basis" not in c


def test_a_changed_value_is_recorded_as_an_exploratory_assumption_not_as_evidence():
    mdd = PR.load_primary("mdd_inspired").with_values({"V_G": 50.0})
    c = dict(mdd.setting("V_G"))
    assert c["value"] == 50.0 and c["reference_value"] == 60.0 and c["actual_direction"] == "reduce"
    assert c["proposed_direction"] == "reduce" and c["finding"].startswith("Reduced EAAT1")   # linked to the hypothesis ...
    assert c["value_basis"] == "exploratory_assumption" and c["confidence"] == "unassessed"   # ... but NOT evidence-based
    assert c["sources"] == () and mdd.parameterized and "exploratory assumption: V_G" in mdd.parameterization_status
    assert mdd.status_note.startswith("PARAMETERIZED") and "does not make a numerical value evidence-based" in mdd.status_note


def test_evidence_based_classes_need_justification_source_and_confidence():
    mdd = PR.load_primary("mdd_inspired").with_values({"V_G": 50.0})
    with pytest.raises(PR.ProfileError, match="justification"):
        mdd.with_setting_metadata("V_G", value_basis="literature_derived")
    with pytest.raises(PR.ProfileError, match="source"):
        mdd.with_setting_metadata("V_G", value_basis="literature_derived", justification="scaled from a reported effect")
    with pytest.raises(PR.ProfileError, match="confidence"):
        mdd.with_setting_metadata("V_G", value_basis="literature_derived", justification="x", sources=["Paper 2020"])
    ok = mdd.with_setting_metadata("V_G", value_basis="literature_derived", justification="x", sources=["Paper 2020"],
                                   confidence="low", limitations=["indirect"])
    assert ok.setting("V_G")["value_basis"] == "literature_derived" and ok.setting("V_G")["sources"] == ("Paper 2020",)
    with pytest.raises(PR.ProfileError, match="justification"):
        mdd.with_setting_metadata("V_G", value_basis="estimated")
    assert mdd.with_setting_metadata("V_G", value_basis="estimated", justification="sensitivity scan").setting("V_G")["value_basis"] == "estimated"
    with pytest.raises(PR.ProfileError, match="cannot set"):
        mdd.with_setting_metadata("V_G", value=10.0)                      # the value cannot be changed through metadata


def test_value_against_the_proposed_direction_is_refused():
    with pytest.raises(PR.ProfileError, match="opposite direction"):
        PR.load_primary("mdd_inspired").with_values({"V_G": 80.0})


def test_records_follow_the_values():
    mdd = PR.load_primary("mdd_inspired").with_values({"V_G": 50.0}).with_setting_metadata(
        "V_G", value_basis="estimated", justification="scan", confidence="low")
    assert mdd.with_values({"K_G": 1.0}).setting("V_G")["value_basis"] == "estimated"   # unchanged value keeps its record
    assert mdd.with_values({"V_G": 40.0}).setting("V_G")["value_basis"] == "exploratory_assumption"  # new value: fresh record
    back = mdd.with_values({"V_G": 60.0})
    assert back.parameter_settings == () and not back.parameterized


def test_saved_preset_metadata_reflects_the_saved_values(tmp_profiles):
    mdd = PR.load_primary("mdd_inspired", tmp_profiles).with_values({"V_G": 50.0})
    PR.save_primary(mdd, confirm_overwrite=True, base=tmp_profiles)
    doc = json.loads((tmp_profiles / "primary" / "mdd_inspired.json").read_text())
    assert doc["parameterized"] is True and doc["status_note"].startswith("PARAMETERIZED")
    assert "NOT YET" not in json.dumps(doc) and doc["parameter_settings"][0]["value_basis"] == "exploratory_assumption"
    assert PR.load_primary("mdd_inspired", tmp_profiles).setting("V_G")["value"] == 50.0


def test_derived_status_in_a_file_is_never_trusted(tmp_profiles):
    f = tmp_profiles / "primary" / "bd_inspired.json"
    doc = json.loads(f.read_text()); doc["parameterized"] = True; doc["parameterization_status"] = "fully validated"
    f.write_text(json.dumps(doc))
    p = PR.load_primary("bd_inspired", tmp_profiles)
    assert not p.parameterized and p.parameterization_status.startswith("unparameterized")


def test_a_file_with_a_changed_value_but_no_record_is_rejected(tmp_profiles):
    f = tmp_profiles / "primary" / "adhd_inspired.json"
    doc = json.loads(f.read_text()); doc["parameter_values"]["V_G"] = 50.0; f.write_text(json.dumps(doc))
    with pytest.raises(PR.ProfileError, match="missing: V_G"):
        PR.load_primary("adhd_inspired", tmp_profiles)


def test_custom_brain_m_bias_change_is_recorded():
    cb = PR.custom_brain().with_values(M_bias=0.2)
    assert cb.setting("M")["value"] == 0.2 and cb.setting("M")["value_basis"] == "exploratory_assumption"


def test_page_offers_basis_fields_and_blocks_an_unsupported_evidence_claim(page):
    page.selectbox(key="se_profile").set_value("mdd_inspired").run()
    [s for s in page.select_slider if s.key.endswith("::V_G")][0].set_value(C.BY_PARAM["V_G"].options()[1]).run()
    basis = [s for s in page.selectbox if s.key.endswith("::V_G::value_basis")][0]
    assert basis.value == "exploratory_assumption"
    basis.set_value("literature_derived").run()
    assert any("Cannot save" in e.value and "justification" in e.value for e in page.error)
    assert not page.exception

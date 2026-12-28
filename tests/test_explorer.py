"""Section D (Explore a mechanism): the data in `app/core/explorer.py`, the shared comparison component, the Explore handoff and the
page section. Every fact shown must come from the existing registries; the Reference must stay the Reference; a parameter change
must be either the live comparison (two engine runs) or an explicit handoff to Explore that does not run until the user asks."""
import re
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from app.core import architecture as AR  # noqa: E402
from app.core import controls as C  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import equation_terms as ET  # noqa: E402
from app.core import explorer as EXP  # noqa: E402
from app.core import interactions as I  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import mechanisms as X  # noqa: E402
from app.core import modules as MOD  # noqa: E402
from app.core import param_guide as PG  # noqa: E402
from app.ui import explorer_section as ES  # noqa: E402
from app.ui import module_comparison as MC  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
NAMES = [n for n, _ in EXP.options()]


# ------------------------------------------------------------------------------ the quantities offered
def test_all_38_quantities_are_offered_once_grouped_by_mechanism():
    assert len(NAMES) == len(set(NAMES)) == 38 and set(NAMES) == set(STATE_NAMES) | set(AR.ALGEBRAIC_NAMES)
    for n, group in EXP.options():
        assert group.startswith(f"{AR.MECH_OF_VARIABLE[n]} \u00b7 ")
    labels = [ES._label(n) for n in NAMES]
    for lab in labels:                                                                 # dropdown text cannot typeset math
        assert "$" not in lab and "\\" not in lab and not re.search(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", lab), lab
    assert len(set(labels)) == 38


@pytest.mark.parametrize("name", NAMES)
def test_card_is_the_registries_and_the_variable_card(name):
    c = EXP.card(name)
    base = AR.variable_card(name)
    for k in ("reference_value", "definition", "equation_id", "terms", "mechanism", "evidence", "standings", "incoming", "outgoing"):
        assert c[k] == base[k], k
    assert c["kind_label"].startswith("State variable") == (name in STATE_NAMES)
    if name in AR.HUB_VARIABLES:
        assert "neuronal-activity mediator" in c["kind_label"] and "not a state variable" in c["kind_label"]
    m = AR.BY_NUMBER[c["mechanism"]]
    assert c["limitations"] == X.ABSTRACTIONS[m.key] and c["cannot_conclude"] == X.CANNOT_CONCLUDE[m.key]
    assert c["plottable"] == (name in set(STATE_NAMES) | set(eb.ALGEBRAIC_OUTPUTS))
    assert all(s.level != "established" for s in c["standings"])
    if name in STATE_NAMES:
        assert [t["id"] for t in c["term_rows"]] == [t.id for t in ET.terms_of(EQUATION_OF_STATE[name])]
        for t in c["term_rows"]:
            assert t["latex"] == ET.TERMS[t["id"]].latex and t["active"] == ET.TERMS[t["id"]].active
        assert c["inputs"] is None
    else:
        assert c["term_rows"] == [] and c["definition"] == MT.RELATIONS[name]
    assert [r["id"] for r in c["read_by_terms"]] == AR.uses(name)["terms"]


# ------------------------------------------------------------------------------ parameters: written in the shown mathematics
@pytest.mark.parametrize("name", NAMES)
def test_parameters_are_exactly_those_written_in_the_shown_mathematics(name):
    if name in STATE_NAMES:
        eq = EQUATION_OF_STATE[name]
        tex = [MT.EQUATIONS[eq]] + list(MT.EQUATION_HELPERS.get(eq, {}).values())
    else:
        tex = [MT.RELATIONS[name]] + list(MT.RELATION_HELPERS.get(name, {}).values())
    written = {s for t in tex for s in MT.symbols_in(t.split("=", 1)[1]) if s in REGISTRY}
    assert set(EXP.direct_parameters(name)) == written
    for r in EXP.parameter_rows(name):
        p = r["param"]
        assert r["reference"] == (None if REGISTRY[p].default is None else float(REGISTRY[p].default))
        g = PG.GUIDE.get(p)
        assert r["increase"] == (g.increase if g else "") and r["name"] == (g.name if g else REGISTRY[p].description)
        assert r["explore"] == AR.explore_info(p)
        assert (r["slider"] is not None) == (p in C.BY_PARAM or p == "M")


def test_computed_quantity_inputs_are_read_from_their_relation():
    assert EXP.definition_inputs("x7") == {"states": ("Nu",), "computed": (), "parameters": ("r7", "K_12"), "constants": (), "input": ()}
    assert EXP.definition_inputs("u")["input"] == ("eps",) and set(EXP.definition_inputs("u")["parameters"]) == {"mu_g", "M", "c_cue", "mu_c"}
    assert EXP.definition_inputs("N1")["constants"] == ("theta1",) and set(EXP.definition_inputs("N1")["computed"]) == {"I1", "a1"}
    for n in AR.ALGEBRAIC_NAMES:
        inp = EXP.definition_inputs(n)
        assert all(s in STATE_NAMES for s in inp["states"]) and all(s in AR.ALGEBRAIC_NAMES for s in inp["computed"])
        assert n not in inp["computed"]


# ------------------------------------------------------------------------------ handoff to Explore
def test_handoff_is_validated_against_the_slider_catalogue():
    for p in list(C.BY_PARAM) + ["M"]:
        spec = EXP.slider_spec(p)
        v = next(x for x in spec["options"] if x != spec["reference"])
        h = EXP.explore_handoff(p, v)
        assert h["key"] == ("ctl_M" if p == "M" else f"ctl_{p}") and h["value"] == v
        assert h["altered"] == (p == "M" or C.BY_PARAM[p].kind == "model")
    for p in AR.SWITCH_PARAMETERS + ("tau_D", "K_A2A_m"):
        with pytest.raises(ValueError):
            EXP.explore_handoff(p, 0.5)
    with pytest.raises(ValueError):
        EXP.explore_handoff("V_G", 61.2345)                                            # not a slider option
    assert EXP.slider_spec("V_G")["reference"] == float(REGISTRY["V_G"].default)


def _app():
    from streamlit.testing.v1 import AppTest
    return AppTest.from_file(APP, default_timeout=300).run()


def test_explore_applies_the_handoff_without_running_it_or_touching_the_reference():
    at = _app()
    spec = EXP.slider_spec("V_G")
    v = next(x for x in spec["options"] if x < spec["reference"])
    at.session_state[EXP.HANDOFF_KEY] = {"param": "V_G", "value": v}
    at.switch_page("views/explore.py").run()
    assert not at.exception, at.exception
    assert at.session_state["ctl_V_G"] == v and at.session_state["ex_altered"] is True
    assert EXP.HANDOFF_KEY not in at.session_state                                     # one-shot
    req = at.session_state["ex_req"]
    assert req.is_reference and req.overrides == ()                                    # nothing with the new value has been run
    infos = " ".join(i.value for i in at.info)
    assert "Opened from" in infos and "Nothing has been simulated yet" in infos and "The Reference is unchanged" in infos
    assert "Inputs changed" in infos                                                   # the usual 'press Run' banner
    [b for b in at.button if "Run simulation" in b.label][0].click().run()
    req = at.session_state["ex_req"]
    assert not req.is_reference and dict(req.overrides) == {"V_G": v}
    assert req.reference().overrides == () and req.reference().M == 0.0                # the Reference companion stays frozen


def test_handoff_of_a_protocol_value_stays_a_protocol_change():
    at = _app()
    spec = EXP.slider_spec("A")
    v = next(x for x in spec["options"] if x != spec["reference"])
    at.session_state[EXP.HANDOFF_KEY] = {"param": "A", "value": v}
    at.switch_page("views/explore.py").run()
    assert not at.exception and at.session_state["ctl_A"] == v and not at.session_state["ex_altered"]


def test_an_invalid_handoff_is_ignored():
    at = _app()
    at.session_state[EXP.HANDOFF_KEY] = {"param": "rho_A", "value": 1.0}
    at.switch_page("views/explore.py").run()
    assert not at.exception and "Opened from" not in " ".join(i.value for i in at.info)
    assert EXP.HANDOFF_KEY not in at.session_state


# ------------------------------------------------------------------------------ the comparison (relocated, shared)
def test_comparison_component_is_shared_by_both_pages():
    src_mod = (ROOT / "app" / "views" / "modules.py").read_text()
    src_es = (ROOT / "app" / "ui" / "explorer_section.py").read_text()
    assert "MC.render(mod, prefix=\"mod_\")" in src_mod and "MC.render(" in src_es
    assert "planned_changes" not in src_mod and "group_figure" not in src_mod              # no second copy left on the Modules page
    assert set(EXP.comparable_modules()) == {m.key for m in MOD.MODULES if m.params}
    for n in NAMES:
        assert EXP.default_module(n) in EXP.comparable_modules()


def test_comparison_runs_the_engine_twice_and_reproduces_the_modules_logic():
    mod = MOD.BY_KEY["Astrocytic glutamate uptake"]
    ch = MOD.planned_changes(mod, "A-secondary", "decrease", 1.5)
    ref_req, mod_req = MOD.build_requests(mod, "A-secondary", ch)
    assert ref_req == eb.RunRequest.from_named("A-secondary") and ref_req.is_reference
    assert dict(mod_req.overrides) == {c.param: c.modified for c in ch if c.modified != c.reference}
    ref, alt = eb.run(ref_req), eb.run(mod_req)
    v = MOD.verdict(mod, MOD.variable_differences(ref, alt), MOD.outcome_differences(ref, alt))
    assert "G" in v["changed"]


def test_section_d_comparison_renders_for_every_module_without_stopping_the_page():
    at = _app()
    at.switch_page("views/architecture.py").run()
    for k in EXP.comparable_modules():
        at.session_state["sec_d_module_Nu"] = k
        at.run()
        assert not at.exception, (k, at.exception)
    labels = [s.label for s in at.subheader] + [m.value for m in at.markdown]
    assert any("6 · Trajectories" in x for x in labels)                                 # the component did not stop the page early


def test_modules_page_keeps_its_comparison_and_keys():
    at = _app()
    at.switch_page("views/modules.py").run()
    assert not at.exception
    for k in ("mod_proto", "mod_dir", "mod_ratio"):
        assert k in at.session_state
    md = " ".join(m.value for m in at.markdown)
    assert "Reference vs modified comparison" in md and "Both runs are computed by the actual simulation engine" in md


# ------------------------------------------------------------------------------ the page section
def _page(name=None):
    at = _app()
    at.switch_page("views/architecture.py").run()
    if name:
        at.selectbox(key="sec_d_var").set_value(name).run()
    return at


def _content(at):
    out = []
    started = False
    for m in at.markdown:
        if 'id="section-d"' in m.value:
            started = True
        if started and not m.value.lstrip().startswith("<style>"):
            out.append(m.value)
    return out


@pytest.mark.parametrize("name", NAMES)
def test_section_d_renders_every_quantity_with_its_own_mathematics(name):
    at = _page(name)
    assert not at.exception, at.exception
    md = " ".join(_content(at))
    c = EXP.card(name)
    assert ("$$" + MT.full_equation(c["equation_id"]) + "$$") in md.replace("$$ ", "$$").replace(" $$", "$$") if name in STATE_NAMES \
        else ("$$" + MT.full_relation(name) + "$$") in md
    assert "Established biological knowledge: **none**" in md
    assert "Reference value" in md and f"#mech-{c['mechanism']}" in md
    for t in c["term_rows"]:
        assert f"${t['latex']}$" in md
    for r in c["parameter_rows"]:
        assert r["symbol"] in md
    for v in _content(at):
        plain = re.sub(r"<[^>]+>", " ", re.sub(r"\$\$.+?\$\$|\$.+?\$", " ", v, flags=re.S))
        assert "`" not in v and not re.search(r"\bE\d{1,2}:[a-z_A-Z]+\b", v)
        assert not re.search(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", plain.replace("arch_cmp", "")), (name, plain[:120])


def test_section_d_separates_reference_from_parameter_changes_and_disclaims_biology():
    at = _page("Nu")
    md = " ".join(_content(at)) + " ".join(c.value for c in at.caption) + " ".join(w.value for w in at.warning)
    assert "**Reference values** are the frozen configuration and never change here" in md
    assert "Neither shows that the same change would have the same effect in biology" in md
    assert ES.EFFECT_CAPTION in md and "not a biological effect" in md
    assert "Exploratory sensitivity analysis" in md and "not an experimentally validated biological activation or inhibition" in md
    assert "Nothing is simulated until you press **Run simulation** there" in md
    assert "This is the Reference value" in md                                          # no handoff button until a value is chosen
    assert not [b for b in at.button if b.label == "Open Explore with this value"]
    at.session_state["sec_d_value_Nu_a_N"] = next(x for x in EXP.slider_spec("a_N")["options"] if x != EXP.slider_spec("a_N")["reference"])
    at.run()
    assert [b for b in at.button if b.label == "Open Explore with this value"]


def test_computed_quantity_shows_mediation_note_and_inputs():
    at = _page("N1")
    caps = " ".join(c.value for c in at.caption)
    md = " ".join(_content(at))
    assert AR.MEDIATION_NOTE in caps and "It has no state of its own" in md
    assert "part of the neuronal-activity mediator (not a state variable)" in md


def test_status_words_match_sections_a_and_c():
    at = _page("W2")
    md = " ".join(_content(at))
    for old in ("present in the Reference", "active in the Reference", "disabled under Reference defaults"):
        assert old not in md
    assert "enabled" in md and "disabled in the Reference" in md                        # E10 potentiation is disabled (psi2 = 0)


def test_section_d_leaves_sections_a_b_c_in_place():
    md = " ".join(m.value for m in _page().markdown)
    for anchor in ('id="section-a"', "B \u00b7 Mechanisms", 'id="section-c"', 'id="section-d"'):
        assert anchor in md
    assert md.index('id="section-c"') < md.index('id="section-d"')


def test_section_d_does_not_say_below_for_section_b_content():
    md = " ".join(_content(_page("W2")))
    assert "(see the switches below)" not in md and "(see [Section B: switches](#mech-9))" in md

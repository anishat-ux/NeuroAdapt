"""Data layer of the Model Architecture & Mechanisms page (`app/core/architecture.py`, `tests/verification.py`).
Nothing here touches the UI. The layer must (1) partition the model completely, (2) take equations, terms, dependencies and
evidence from the existing registries without copying them, (3) never describe evidence more strongly than the evidence registry
does, (4) have every dependency, disabled reason and Reference value confirmed against the frozen engine, and (5) back every
"not represented" statement with a document or an engine fact."""
import dataclasses
import json
import math
import re
import sys
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from app.core import architecture as AR  # noqa: E402
from app.core import controls as C  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import equation_terms as ET  # noqa: E402
from app.core import evidence as EV  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
import verification as VF  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import check_params, make_protocol, replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402


# ------------------------------------------------------------------------------ partition of the model
def test_nine_mechanisms_in_the_proposed_order():
    assert [m.number for m in AR.MECHANISMS] == list(range(1, 10))
    assert [m.title for m in AR.MECHANISMS] == [
        "Dopamine input", "Neuronal activity", "Glutamate release and uptake", "Astrocytic calcium", "Purinergic signaling",
        "Microglia and cytokines", "Plasticity", "Stress and repair", "Disabled and abstract model switches"]
    assert len({m.key for m in AR.MECHANISMS}) == 9


def test_every_state_and_algebraic_quantity_belongs_to_exactly_one_mechanism_and_one_component():
    owned = [v for m in AR.MECHANISMS for v in m.variables]
    assert sorted(owned) == sorted(list(STATE_NAMES) + list(AR.ALGEBRAIC_NAMES)) and len(owned) == len(set(owned)) == 38
    assert len(STATE_NAMES) == 12 and len(AR.ALGEBRAIC_NAMES) == 26
    assert AR.BY_NUMBER[9].variables == ()
    comp = [v for c in AR.COMPONENTS for v in c.members]
    assert sorted(comp) == sorted(owned) and len(comp) == len(set(comp))
    assert {c.kind for c in AR.COMPONENTS} <= {"input", "neuronal_population", "astrocyte", "microglia", "extracellular_signal",
                                              "abstract_index"}


def test_mechanisms_own_every_equation_and_every_term_exactly_once():
    eqs = [e for m in AR.MECHANISMS for e in m.equations]
    assert sorted(eqs, key=lambda e: int(e[1:])) == [f"E{i}" for i in range(1, 13)]
    assert all(e in MT.EQUATIONS for e in eqs)
    terms = [t.id for m in AR.MECHANISMS[:8] for t in m.terms]
    assert sorted(terms) == sorted(ET.TERMS) and len(terms) == 37
    assert {t.id for t in AR.BY_NUMBER[9].terms} == {"E4:astro_release_rhoA", "E6:activation", "E9:potentiation", "E9:depression",
                                                     "E10:potentiation", "E10:depression"}
    for m in AR.MECHANISMS:
        assert all(r in MT.RELATIONS for r in m.relations)


def test_mechanism_parameters_are_registry_parameters_and_cover_every_model_parameter():
    seen = set()
    for m in AR.MECHANISMS:
        assert set(m.parameters) <= set(REGISTRY), m.title
        seen |= set(m.parameters)
    # parameters that appear only in the measurement/analysis layer rather than in an equation are the only ones allowed to be absent
    absent = set(REGISTRY) - seen
    in_equations = {p for t in ET.TERMS.values() for p in t.parameters}
    assert not (absent & in_equations), absent & in_equations
    assert {"A", "tau_p", "n", "T_int", "T_rec"} <= set(AR.BY_NUMBER[1].parameters)


def test_authored_text_uses_only_known_symbols_and_is_stable_under_rendering():
    texts = [m.represents for m in AR.MECHANISMS] + [c.summary for c in AR.COMPONENTS] + [o.text for o in AR.OMISSIONS]
    texts += list(AR.IMPLEMENTATION_NOTES)
    for t in texts:
        assert t.strip()
        for tok in re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", t):
            assert MT.known(tok), (tok, t[:60])
        assert MT.render(MT.render(t, block=False), block=False) == MT.render(t, block=False)


# ------------------------------------------------------------------------------ dependency graph vs the engine
def test_graph_reproduces_the_numerical_jacobian_structure():
    s = AR.verification_summary()
    assert s["agrees"] and (s["links"], s["active"]) == (38, 34) and (s["numerical_structural"], s["numerical_active"]) == (38, 34)
    assert s["inactive"] == [("Ad", "Mr"), ("Ca", "Nu"), ("Cy", "W1"), ("Cy", "W2")]
    assert VF.dependency_summary()["silenced"] == s["inactive"]


def test_stored_dependency_artifact_is_what_the_engine_measures_now():
    stored = json.loads(VF.ARTIFACT.read_text())
    assert stored == VF.artifact(), "run: .venv/bin/python tests/verification.py --write"
    assert AR.verification_summary()["artifact_matches_config"]


def test_every_link_names_the_exact_engine_terms_responsible():
    for L in AR.graph()["links"]:
        assert L["terms"] and set(L["terms"]) <= set(ET.TERMS)
        for tid in L["terms"]:
            t = ET.TERMS[tid]
            assert t.destination == L["destination"] and L["source"] in t.sources
        assert L["active"] == bool(L["active_terms"]) and set(L["active_terms"]) | set(L["inactive_terms"]) == set(L["terms"])


def test_each_disabled_link_is_explained_by_its_switch_and_the_switch_really_enables_it():
    eng = eb.load_engine()
    by_switch = {}
    for L in AR.graph()["links"]:
        assert len(L["reasons"]) == len(L["inactive_terms"])      # a link may be active through one term and still list an inactive one
        if L["active"]:
            continue
        assert L["reasons"] and len(L["reasons"]) == len(L["inactive_terms"])
        for sw in L["switches"]:
            assert float(REGISTRY[sw].default) == 0.0
            assert any(f"[[{sw}]]" in r and REGISTRY[sw].description in r for r in L["reasons"]), (L["source"], sw)
            by_switch.setdefault(sw, set()).add((L["source"], L["destination"]))
    assert set(by_switch) == set(AR.SWITCH_PARAMETERS)
    off = set(VF.dependency_pairs(False))
    appeared = set()
    for sw in AR.SWITCH_PARAMETERS:                     # turn ONE switch on: only links that name it appear, and together they cover all
        mp = replace_params(eng.mp, **{sw: VF.SWITCHES_ON[sw]})
        new = set(VF.pairs_for(mp)) - off
        assert new <= by_switch.get(sw, set()), sw
        appeared |= new
    assert appeared == {p for ps in by_switch.values() for p in ps}


def test_pathways_partition_the_links_and_use_mechanism_names():
    pw = AR.pathways()
    flat = [L for ls in pw.values() for L in ls]
    assert len(flat) == len(AR.graph()["links"]) == 38
    titles = {m.title for m in AR.MECHANISMS}
    for name in pw:
        assert {p.strip() for p in name.split("\u2192")} <= titles
    for L in flat:
        assert L["pathway"] in pw


def test_input_links_are_exactly_the_terms_that_contain_the_protocol_input():
    inp = {t for d in AR.graph()["input_links"] for t in d["terms"]}
    assert inp == {t.id for t in ET.TERMS.values() if t.driven_by_input}
    eng = eb.load_engine()
    _, base, pts = VF.sample_states()
    changed = set()
    for x, _ in pts:
        a = rhs(list(x), 0.0, 2.0, replace_params(eng.mp, **VF.SWITCHES_ON), eng.cal.derived, base.N1, base.N2)
        b = rhs(list(x), 1.0, 2.0, replace_params(eng.mp, **VF.SWITCHES_ON), eng.cal.derived, base.N1, base.N2)
        changed |= {STATE_NAMES[i] for i in range(12) if abs(a[i] - b[i]) > 1e-12}
    assert changed == {d["destination"] for d in AR.graph()["input_links"]}


def test_upstream_and_downstream_are_consistent_with_the_graph():
    for m in AR.MECHANISMS:
        for src, links in m.upstream.items():
            assert all(AR.MECH_OF_VARIABLE[L["destination"]] == m.number for L in links)
        for dst, links in m.downstream.items():
            assert all(AR.MECH_OF_VARIABLE[L["source"]] == m.number for L in links)
    # neuronal activity has no state: it takes part through its algebraic quantities
    assert AR.BY_NUMBER[2].passes_through and not AR.BY_NUMBER[2].upstream
    assert {L["source"] for L in AR.BY_NUMBER[2].passes_through} >= {"D"}


def test_component_links_come_from_the_same_graph():
    cl = AR.component_links()
    assert cl and all(AR.COMPONENT_OF[a] != AR.COMPONENT_OF[b] for c in cl for a, b in c["variables"])
    assert sum(len(c["variables"]) for c in cl) <= 38


# ------------------------------------------------------------------------------ evidence and epistemic standing
def _row(**kw):
    base = {"id": "X", "evidence_type": "directly_measured", "literature_assessment": "weakly_supported",
            "source_status": "recalled_unverified"}
    base.update(kw)
    return base


def test_standing_rules_never_exceed_the_registry():
    assert AR.standing(_row()).level == "proposed_mechanism"
    assert AR.standing(_row(literature_assessment="supported")).level == "proposed_mechanism"      # unverified citation: not established
    assert AR.standing(_row(literature_assessment="supported", source_status="verified_from_supplied_text")).level == "established"
    assert AR.standing(_row(evidence_type="indirectly_supported", literature_assessment="supported",
                            source_status="verified_from_supplied_text")).level == "proposed_mechanism"
    for a in ("contested", "challenged", "insufficient_evidence"):
        assert AR.standing(_row(literature_assessment=a)).level == "exploratory_hypothesis"
    assert AR.standing(_row(evidence_type="contested")).level == "exploratory_hypothesis"
    assert AR.standing(_row(literature_assessment="no_change")).level == "model_assumption"
    assert "recalled, not verified" in AR.standing(_row()).label


def test_no_registry_entry_is_presented_as_established():
    s = AR.registry_summary()
    assert s["entries"] == 27 and s["levels"]["established"] == [] and s["citations_verified"] == 0
    assert s["values_exploratory"] == 27 and s["values_empirically_supported"] == 0
    assert sum(len(v) for v in s["levels"].values()) == 27
    for r in EV.rows():
        st = AR.standing(r)
        assert st.level != "established" and "established" not in st.label.lower().replace("established biological knowledge", "")
        assert st.assessment == r["literature_assessment"] and st.evidence_type == r["evidence_type"]
    assert set(s["levels"]["exploratory_hypothesis"]) >= {"E02", "E03", "E07", "E14", "E18", "E20", "E21", "E22", "E23", "E24", "E25", "E27"}


def test_every_registry_row_is_linked_to_a_mechanism_or_declared_cross_cutting():
    linked = {r["id"] for m in AR.MECHANISMS for r in m.evidence}
    assert set(r["id"] for r in EV.rows()) - linked == set(AR.CROSS_CUTTING_EVIDENCE)
    by_id = {r["id"]: r for r in EV.rows()}
    for m in AR.MECHANISMS:
        for r in m.evidence:
            assert r is by_id[r["id"]] or r == by_id[r["id"]]        # verbatim registry rows, never rewritten
        assert sum(m.standing_counts.values()) == len(m.evidence)
    assert {r["id"] for r in AR.BY_NUMBER[9].evidence} == {"E05", "E07", "E14", "E18", "E19", "E22"}


def test_limitations_quote_the_registry_verbatim():
    for m in AR.MECHANISMS:
        lim = " ".join(m.limitations)
        for r in m.evidence:
            if r["what_it_cannot_justify"]:
                assert r["what_it_cannot_justify"] in lim
            if r["key_challenge"]:
                assert r["key_challenge"] in lim


# ------------------------------------------------------------------------------ what the model does not represent
def test_every_omission_has_a_source_that_exists_and_a_guarded_negative_claim():
    review = (ROOT / "docs" / "literature_review.md").read_text()
    corpus = " ".join([s.description for s in REGISTRY.values()] + [v.label + " " + v.meaning for v in AR.V.VARS]).lower()
    assert {o.kind for o in AR.OMISSIONS} == {"documented_omission", "by_construction"}
    for o in AR.OMISSIONS:
        assert o.source.strip()
        if o.kind == "documented_omission":
            path, sect = re.match(r"(docs/\S+) section (\d+\.\d+|\d+)", o.source).groups()
            assert (ROOT / path).exists()
            assert re.search(rf"^#+ {re.escape(sect)}\b", review, re.M), o.source
        for g in o.guard_terms:
            assert g not in corpus, f"'{g}' occurs in a variable or parameter description, so the omission '{o.key}' is wrong"
    assert len(AR.OMISSIONS) == len(AR.OMISSION_BY_KEY)


def test_omission_claims_that_can_be_checked_against_the_equations():
    assert {t.engine_term for t in ET.terms_of("E6")} == {"activation", "decay"}          # passive decay only: no resolution term
    eng = eb.load_engine()
    _, base, pts = VF.sample_states()
    mp = replace_params(eng.mp, **VF.SWITCHES_ON)
    iCy, iMr = STATE_NAMES.index("Cy"), STATE_NAMES.index("Mr")
    for x, eps in pts:
        x2 = list(x)
        x2[iCy] = x2[iCy] * 1.01 + 1e-3
        d = rhs(x2, eps, 2.0, mp, eng.cal.derived, base.N1, base.N2)[iMr] - rhs(list(x), eps, 2.0, mp, eng.cal.derived, base.N1, base.N2)[iMr]
        assert d >= -1e-12                                                                # cytokines never reduce reactivity
    assert len(STATE_NAMES) == 12 and len(MT.EQUATIONS) == 12


# ------------------------------------------------------------------------------ switches
def test_switch_parameters_are_exactly_the_zero_default_parameters_that_gate_terms():
    gating = {t.switch for t in ET.TERMS.values() if t.switch} | {sw for t in ET.TERMS.values() for _, sw in t.disabled_sources}
    assert gating == set(AR.SWITCH_PARAMETERS)
    for p in AR.SWITCH_PARAMETERS + ("M",):
        assert float(REGISTRY[p].default) == 0.0
    cards = {c["param"]: c for c in AR.switch_cards()}
    assert list(cards) == list(AR.SWITCH_PARAMETERS) + ["M"]
    assert {t for c in cards.values() for t in c["terms_off"]} == {"E4:astro_release_rhoA", "E10:potentiation"}
    assess = {p: {s.assessment for s in cards[p]["standings"]} for p in cards}
    assert "contested" in assess["rho_A"] and assess["gamma_A2A"] == {"contested"} and assess["psi2"] == {"contested"}
    assert assess["M"] == {"challenged"} and assess["iota_C"] == {"weakly_supported"}
    assert cards["M"]["kind"] == "abstract bias" and cards["M"]["relation"] == MT.RELATIONS["u"]
    for c in cards.values():
        assert c["evidence"] and all(s.level != "established" for s in c["standings"])
    off = {(L["source"], L["destination"]) for L in AR.graph()["links"] if not L["active"]}
    assert {p for c in cards.values() for p in c["links_silenced"]} == off


def test_explore_links_match_the_slider_catalogue():
    adjustable = {p for p in REGISTRY if AR.explore_info(p)["adjustable"]}
    assert adjustable == set(C.BY_PARAM) | {"M"}
    for p in AR.SWITCH_PARAMETERS:
        info = AR.explore_info(p)
        assert not info["adjustable"] and info["reason"]
    assert AR.explore_info("V_G")["kind"] == "model" and AR.explore_info("A")["kind"] == "protocol"


# ------------------------------------------------------------------------------ variable explorer
def test_every_variable_has_a_complete_card():
    for name in AR.variable_names():
        c = AR.variable_card(name)
        assert math.isfinite(c["reference_value"]) and c["symbol"].startswith("$") and c["definition"], name
        assert c["mechanism"] == AR.MECH_OF_VARIABLE[name] and c["component"] == AR.COMPONENT_OF[name]
        assert c["unit"] and c["label"] and c["meaning"], name
        for p in c["parameters"]:
            assert p in REGISTRY
        assert all(s.level != "established" for s in c["standings"])
        if c["kind"] == "state":
            assert c["equation_id"] == EQUATION_OF_STATE[name] and c["terms"] == [t.id for t in ET.terms_of(c["equation_id"])]
            assert c["definition"] == MT.equation_of(name)
            assert {L["destination"] for L in c["incoming"]} <= {name} and {L["source"] for L in c["outgoing"]} <= {name}
        else:
            assert c["definition"] == MT.RELATIONS[name] and c["equation_id"] is None


def test_state_cards_list_every_incoming_and_outgoing_link_exactly_once():
    n_in = n_out = 0
    for s in STATE_NAMES:
        c = AR.variable_card(s)
        n_in += len(c["incoming"])
        n_out += len(c["outgoing"])
    assert n_in == n_out == 38


def test_reference_values_are_the_engines_and_the_documented_ones():
    eng = eb.load_engine()
    b = eng.cal.baseline()
    for i, s in enumerate(STATE_NAMES):
        assert AR.reference_value(s) == float(b.x[i])
    assert AR.reference_value("D") == pytest.approx(1.0) and AR.reference_value("N1") == pytest.approx(0.2, abs=1e-6)
    assert AR.reference_value("N2") == pytest.approx(0.2, abs=1e-6)
    rec = json.loads((ROOT / "experiments" / "reproducibility_hashes.json").read_text())["reference_baseline"]
    for k, name in (("Mr0", "Mr"), ("Cy0", "Cy"), ("Mp0", "Mp"), ("N1", "N1"), ("N2", "N2")):
        assert AR.reference_value(name) == pytest.approx(rec[k], rel=1e-9), name


def test_uses_lists_where_a_variable_is_read():
    u = AR.uses("Cy")
    assert "E7:clearance" in u["terms"] and "c_hat" in u["relations"]
    assert {"E4:activity_release", "E11:activity"} <= set(AR.uses("Nbar")["terms"])
    assert {"P1", "Q1"} <= set(AR.uses("e1")["relations"]) and AR.uses("e1")["terms"] == []


# ------------------------------------------------------------------------------ foundations
def test_foundations_reflect_the_frozen_configuration_without_duplicating_equations():
    f = AR.foundations()
    assert f["equations"] == {f"E{i}": MT.EQUATIONS[f"E{i}"] for i in range(1, 13)}
    assert f["relations"] == MT.RELATIONS and f["positive_part"] == MT.POSITIVE_PART
    assert len(f["parameters"]) == len(REGISTRY) == 80
    assert [s["name"] for s in f["states"]] == list(STATE_NAMES)
    b = eb.load_engine().cal.baseline()
    assert [s["initial"] for s in f["states"]] == [float(v) for v in b.x]
    rec = json.loads((ROOT / "experiments" / "reproducibility_hashes.json").read_text())
    assert f["solver"]["method"] == rec["solver"]["method"] and f["solver"]["rtol"] == rec["solver"]["rtol"] \
        and f["solver"]["atol"] == rec["solver"]["atol"]
    assert f["config_hash"] == f["frozen_config_hash"] == rec["config_hash"] == eb.FROZEN_CONFIG_HASH
    assert f["derived_constants"] == pytest.approx(rec["derived_constants"], rel=1e-12)
    assert all(f["frozen_files"].values()) and len(f["reproducibility"]["runs"]) >= 5
    assert f["smoothing_epsilon"] == pytest.approx(0.01) and f["implementation_notes"]
    p = next(x for x in f["parameters"] if x["name"] == "V_G")
    assert p["default"] == REGISTRY["V_G"].default and p["explore"]["adjustable"]


def test_architecture_module_does_not_retype_any_equation():
    src = (ROOT / "app" / "core" / "architecture.py").read_text()
    for tex in list(MT.EQUATIONS.values()) + list(MT.RELATIONS.values()) + [t.latex for t in ET.TERMS.values()]:
        assert tex not in src


def test_documented_numerical_constraints_are_enforced_by_the_engine():
    eng = eb.load_engine()
    proto = make_protocol(None)
    assert not [v for v in check_params(eng.mp, proto) if v.severity == "error"]
    def codes(mp=eng.mp, overrides=None):
        return {v.code for v in check_params(mp, make_protocol(overrides)) if v.severity == "error"}
    assert "range" in codes(replace_params(eng.mp, V_G=1e9))
    assert "T_int" in codes(overrides={"T_int": 0.3})
    assert "T_rec" in codes(overrides={"T_rec": 20.0}) or "T_rec_min" in codes(overrides={"T_rec": 20.0})
    assert codes(overrides={"n": 0}) and "K_A2A" in codes(replace_params(eng.mp, K_A2A=eng.mp.K_A1 * 0.5))
    assert "Gamma" in codes(replace_params(eng.mp, gamma_A2A=-5.0)) or "Gamma" in codes(replace_params(eng.mp, gamma_A2A=5.0))
    assert {k for k, _ in AR.NUMERICAL_CONSTRAINTS} == {"range", "T_int", "T_rec", "n", "K_A2A", "Gamma"}


def test_data_layer_leaves_the_engine_untouched():
    assert all(eb.frozen_status().values())
    a = AR.graph()
    assert AR.graph() is a

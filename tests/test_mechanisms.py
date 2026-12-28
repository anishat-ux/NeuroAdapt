"""Section B (Mechanisms): the data behind the nine mechanism sections (`app/core/mechanisms.py`) and the page that shows them.
Every equation, term, parameter and connection shown must map back to the existing registries and, where the engine can say, to the
engine; authored prose must carry no citations, numbers or invented findings; evidence must keep the registry's own classification."""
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
from app.core import equation_terms as ET  # noqa: E402
from app.core import evidence as EV  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import mechanisms as X  # noqa: E402
from app.core import param_guide as PG  # noqa: E402
import verification as VF  # noqa: E402
from latex_eval import context, evaluate  # noqa: E402
from neuroadapt_model.algebra import algebraics  # noqa: E402
from neuroadapt_model.equations import rhs, rhs_terms  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402
from test_app_math import _check_tex  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
KEYS = [m.key for m in AR.MECHANISMS]
ENG, BASE, PTS = VF.sample_states()
FROZEN, ON = VF.reference_model(False), VF.reference_model(True)


# ------------------------------------------------------------------------------ structure and authored text
def test_every_mechanism_has_all_seven_kinds_of_content():
    for table in (X.BACKGROUND, X.ABSTRACTIONS, X.CANNOT_CONCLUDE, X.MECH_OMISSIONS, X.MECH_GROUPS):
        assert list(table) == KEYS
    for k in KEYS:
        assert X.BACKGROUND[k] and X.ABSTRACTIONS[k] and X.CANNOT_CONCLUDE[k]
        assert AR.BY_KEY[k].represents
    assert all(g in AR.GROUP_BY_KEY for gs in X.MECH_GROUPS.values() for g in gs)
    assert all(o in AR.OMISSION_BY_KEY for os_ in X.MECH_OMISSIONS.values() for o in os_)
    for k in KEYS:
        for g in X.MECH_GROUPS[k]:                       # the diagram panels named for a mechanism really hold its variables
            assert any(AR.GROUP_OF[v] == g for v in AR.BY_KEY[k].variables) or k == "switches", (k, g)


def test_term_titles_cover_the_37_terms_and_expose_no_identifier():
    assert set(X.TERM_TITLES) == set(ET.TERMS)
    for tid, title in X.TERM_TITLES.items():
        assert title and "_" not in title and ":" not in title and not re.search(r"\b(rhoA|aAd0|kT|a0)\b", title), title
    assert len(set(X.TERM_TITLES.values())) == 37


def test_background_makes_no_findings_citations_or_numbers():
    authors = {re.split(r"[ ,]", r["citation"].strip())[0].lower() for r in EV.rows()} - {"not", ""}
    for k, statements in X.BACKGROUND.items():
        assert 1 <= len(statements) <= 2
        for s in statements:
            assert s.endswith(".") and not re.search(r"(?<![A-Za-z0-9])\d+(\.\d+)?(?![A-Za-z0-9])", s), s      # receptor names (D1, P2Y12) may contain digits; quantities may not
            low = s.lower()
            assert not re.search(r"et al|pmid|doi|\b(19|20)\d\d\b|prove|demonstrat|established|has been shown|were shown|confirm", low), s
            assert not any(a in low.split() for a in authors if len(a) > 3), s
    assert "not findings of this project" in X.BACKGROUND_CAPTION and "unverified" in X.BACKGROUND_CAPTION


def test_authored_text_uses_known_symbols_and_wellformed_math():
    texts = [s for d in (X.BACKGROUND, X.ABSTRACTIONS, X.CANNOT_CONCLUDE) for v in d.values() for s in v]
    texts += [X.BACKGROUND_CAPTION] + list(X.PROTOCOL_ROLE.values())
    for t in texts:
        for tok in re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", t):
            assert MT.known(tok), (tok, t[:50])
        for m in re.finditer(r"\$(.+?)\$", MT.render(t, block=False)):
            _check_tex(m.group(1), "mechanisms")
        assert MT.render(MT.render(t, block=False), block=False) == MT.render(t, block=False)


# ------------------------------------------------------------------------------ equations and terms map to the registries
def test_equations_relations_and_terms_are_the_registries_own():
    seen_eq = []
    for k in KEYS:
        m = AR.BY_KEY[k]
        assert [b["id"] for b in X.equation_blocks(k)] == list(m.equations)
        for b in X.equation_blocks(k):
            assert b["latex"] == MT.full_equation(b["id"])
            assert MT.EQUATIONS[b["id"]] in b["latex"]
        seen_eq += list(m.equations)
        assert [b["latex"] for b in X.relation_blocks(k)] == [MT.full_relation(a) for a in m.relations]
        rows = X.term_rows(k)
        assert [r["id"] for r in rows] == [t.id for t in m.terms]
        for r in rows:
            assert r["latex"] == ET.TERMS[r["id"]].latex and r["title"] == X.TERM_TITLES[r["id"]]
            assert r["active"] == ET.TERMS[r["id"]].active
    assert sorted(seen_eq, key=lambda e: int(e[1:])) == [f"E{i}" for i in range(1, 13)]
    assert sum(len(X.term_rows(k)) for k in KEYS[:8]) == 37


@pytest.mark.parametrize("variant", ["frozen", "switches on"])
def test_displayed_terms_of_each_equation_sum_to_the_engines_right_hand_side(variant):
    mp = FROZEN if variant == "frozen" else ON
    shown = {}
    for k in KEYS[:8]:
        for r in X.term_rows(k):
            shown.setdefault(r["equation"], []).append(r["latex"])
    assert sorted(shown, key=lambda e: int(e[1:])) == [f"E{i}" for i in range(1, 13)]
    for x, eps in PTS:
        _, ctx = context(mp, ENG.cal.derived, list(x), eps, VF.A_REFERENCE, BASE.N1, BASE.N2)
        want = rhs(list(x), eps, VF.A_REFERENCE, mp, ENG.cal.derived, BASE.N1, BASE.N2)
        for eq, latexes in shown.items():
            i = STATE_NAMES.index({v: k for k, v in EQUATION_OF_STATE.items()}[eq])
            assert sum(evaluate(t, ctx, rhs_only=False) for t in latexes) == pytest.approx(want[i], rel=1e-9, abs=1e-12), (eq, variant)


def test_displayed_relations_equal_the_engines_algebraic_values():
    for x, eps in PTS:
        a, ctx = context(ON, ENG.cal.derived, list(x), eps, VF.A_REFERENCE, BASE.N1, BASE.N2)
        for k in KEYS:
            for b in X.relation_blocks(k):
                name = b["name"]
                local = dict(ctx)
                for hname, helper in MT.RELATION_HELPERS.get(name, {}).items():
                    local[hname] = evaluate(helper, local)
                assert evaluate(MT.RELATIONS[name], local) == pytest.approx(getattr(a, name), rel=1e-9, abs=1e-12), name


def test_term_status_shown_matches_the_reference_defaults():
    for k in KEYS[:8]:
        for r in X.term_rows(k):
            sw = r["switch"]
            assert (sw is None) == r["active"]
            for _, s in r["disabled_sources"]:
                assert float(REGISTRY[s].default) == 0.0
    vals = {}
    for x, eps in PTS:
        for eq, d in rhs_terms(list(x), eps, VF.A_REFERENCE, FROZEN, ENG.cal.derived, BASE.N1, BASE.N2).items():
            for n, v in d.items():
                vals[f"{eq}:{n}"] = max(vals.get(f"{eq}:{n}", 0.0), abs(v))
    for k in KEYS[:8]:
        for r in X.term_rows(k):
            assert (vals[r["id"]] > 1e-14) == r["active"], r["id"]


# ------------------------------------------------------------------------------ parameters
def _owned_latex(k):
    m = AR.BY_KEY[k]
    tex = [t.latex for t in m.terms]
    for a in m.algebraics:
        tex += [MT.RELATIONS.get(a, "").split("=", 1)[-1]] + [h.split("=", 1)[-1] for h in MT.RELATION_HELPERS.get(a, {}).values()]
    for e in m.equations:
        tex += [h.split("=", 1)[-1] for h in MT.EQUATION_HELPERS.get(e, {}).values()]
    return tex


def test_every_listed_parameter_is_written_in_the_mechanism_and_none_is_missing():
    union = set()
    for k in KEYS[:8]:
        written = {s for tex in _owned_latex(k) for s in MT.symbols_in(tex) if s in REGISTRY}
        listed = set(X.direct_parameters(k))
        protocol = set(X.PROTOCOL_PARAMETERS) if k == "dopamine_input" else set()
        assert listed == written | protocol, (k, listed ^ (written | protocol))
        union |= listed
    assert set(X.direct_parameters("switches")) == set(AR.SWITCH_PARAMETERS) | {"M"}
    in_terms = {p for t in ET.TERMS.values() for p in t.direct_parameters}
    assert in_terms <= union, in_terms - union


def test_parameter_rows_quote_the_registry_and_the_guide():
    for k in KEYS:
        for r in X.parameter_rows(k):
            p, spec = r["param"], REGISTRY[r["param"]]
            assert r["symbol"] == MT.inline(p)
            assert r["reference"] == (None if spec.default is None else float(spec.default))
            assert r["explore"] == AR.explore_info(p) and r["explore"]["adjustable"] == (p in C.BY_PARAM or p == "M")
            g = PG.GUIDE.get(p)
            assert r["increase"] == (g.increase if g else "") and r["decrease"] == (g.decrease if g else "")
            assert r["name"] == (g.name if g else spec.description)
            assert r["where"], (k, p)
            assert r["value_status"] == PG.evidence_status(p) and "exploratory" in r["value_status"]
            for eid in r["evidence_ids"]:
                assert p in EV.tokens(next(x for x in EV.rows() if x["id"] == eid)["parameter_symbols"])
    assert [r["reference_text"] for r in X.parameter_rows("purinergic") if r["param"] == "K_A2A_m"][0].startswith("not set")


def test_derived_constants_shown_are_the_calibrated_values():
    f = AR.foundations()["derived_constants"]
    for k in KEYS:
        for d in X.derived_constants(k):
            assert d["value"] == f[d["name"]]
    assert {d["name"] for d in X.derived_constants("purinergic")} == {"a_0", "a_Ad0", "xi"}


def test_each_listed_parameter_really_changes_the_mechanisms_own_terms():
    """Perturb each listed parameter in the engine: at least one displayed term (or algebraic quantity) of the mechanism moves."""
    skip = set(X.PROTOCOL_PARAMETERS) - {"A"}
    def flat(mp, x, eps, A):
        return {f"{eq}:{n}": v for eq, d in rhs_terms(list(x), eps, A, mp, ENG.cal.derived, BASE.N1, BASE.N2).items() for n, v in d.items()}
    def alg(mp, x, eps, A):
        return algebraics(list(x), eps, mp, ENG.cal.derived, BASE.N1, BASE.N2)._asdict()
    for k in KEYS[:8]:
        m = AR.BY_KEY[k]
        ids = {t.id for t in m.terms}
        for p in X.direct_parameters(k):
            if p in skip or REGISTRY[p].default is None:
                continue
            val = 2.0 if p == "A" else float(getattr(ON, p))
            moved = False
            for x, eps in PTS:
                if p == "A":
                    a0, a1 = flat(ON, x, eps, 2.0), flat(ON, x, eps, 2.2)
                    moved |= any(abs(a0[t] - a1[t]) > 1e-10 for t in ids)
                    continue
                mp2 = replace_params(ON, **{p: val * 1.3 if val else 0.3})
                a0, a1 = flat(ON, x, eps, 2.0), flat(mp2, x, eps, 2.0)
                moved |= any(abs(a0[t] - a1[t]) > 1e-10 * (1 + abs(a0[t])) for t in ids)
                b0, b1 = alg(ON, x, eps, 2.0), alg(mp2, x, eps, 2.0)
                moved |= any(abs(b0[a] - b1[a]) > 1e-10 * (1 + abs(b0[a])) for a in m.algebraics)
            assert moved, (k, p)


def test_switch_mechanism_lists_exactly_the_four_switches_and_the_bias_knob():
    assert [r["param"] for r in X.parameter_rows("switches")] == list(AR.SWITCH_PARAMETERS) + ["M"]
    assert all(float(REGISTRY[p].default) == 0.0 for p in X.direct_parameters("switches"))


# ------------------------------------------------------------------------------ status, connections, evidence
def test_reference_status_is_derived_from_the_graph():
    got = {m.number: X.reference_status(m)["kind"] for m in AR.MECHANISMS}
    assert got == {1: "active", 2: "active", 3: "active", 4: "observational", 5: "active", 6: "active", 7: "active", 8: "active", 9: "disabled"}
    assert not [p for p in VF.dependency_pairs(False) if p[0] == "Ca"]            # nothing reads Ca in the Reference (engine)
    assert [p for p in VF.dependency_pairs(True) if p[0] == "Ca"]                 # but it would, with rho_A on
    assert "terms has" in X.reference_status(AR.BY_KEY["purinergic"])["detail"].replace("1 of its terms", "terms")


def test_connection_lists_are_the_verified_links():
    links = {(L["source"], L["destination"]): L for L in AR.graph()["links"] + AR.graph()["input_links"]}
    options = {o["key"] for o in AR.connection_options()}
    for k in KEYS:
        g = X.connection_groups(k)
        for side in ("upstream", "downstream"):
            for item in g[side]:
                for s, d, act in item["links"]:
                    assert (s, d) in links and links[(s, d)]["active"] == act
        for s, d in X.mechanism_links(k):
            assert (s, d) in links
            assert X.connection_for(s, d) in options
    m5 = AR.BY_KEY["purinergic"]
    listed = {(s, d) for side in X.connection_groups("purinergic").values() for it in side for s, d, _ in it["links"]}
    assert listed == {(L["source"], L["destination"]) for L in AR.graph()["links"] + AR.graph()["input_links"]
                      if (AR.MECH_OF_VARIABLE[L["source"]] == 5) != (AR.MECH_OF_VARIABLE[L["destination"]] == 5)}
    assert {s for s, _ in X.mechanism_links("neuronal_activity")} >= {"D", "G", "Ad"}


def test_every_verified_link_is_reachable_from_some_mechanism():
    seen = {pair for k in KEYS for pair in X.mechanism_links(k)}
    assert seen == {(L["source"], L["destination"]) for L in AR.graph()["links"] + AR.graph()["input_links"]}


def test_evidence_is_the_registrys_with_nothing_upgraded():
    for k in KEYS:
        rows = X.evidence_rows(k)
        assert [i["row"] for i in rows] == AR.BY_KEY[k].evidence
        for i in rows:
            assert i["standing"].level != "established" and i["standing"].assessment == i["row"]["literature_assessment"]
        gaps = set(X.evidence_gaps(k))
        for p in X.direct_parameters(k):
            assert (p in gaps) == (not any(p in EV.tokens(r["parameter_symbols"]) for r in EV.rows()))
    assert {r["row"]["id"] for r in X.evidence_rows("switches")} == {"E05", "E07", "E14", "E18", "E19", "E22"}
    assert sum(AR.BY_KEY[k].standing_counts["established"] for k in KEYS) == 0


def test_overview_matches_the_mechanisms():
    ov = X.overview()
    assert [c["number"] for c in ov] == list(range(1, 10))
    assert sum(c["terms"] for c in ov[:8]) == 37
    for c in ov:
        m = AR.BY_NUMBER[c["number"]]
        assert c["evidence"] == len(m.evidence) and c["parameters"] == len(X.direct_parameters(m.key))
        assert c["standing"]["established"] == 0


# ------------------------------------------------------------------------------ the page
def _page():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    at.switch_page("views/architecture.py").run()
    return at


HEADINGS = ["Biological background", "What this model represents", "Mathematical implementation", "Inputs and parameters",
            "Connections to other mechanisms", "Evidence and uncertainty", "Limitations"]


def test_page_has_nine_expandable_mechanisms_each_with_the_seven_subsections():
    at = _page()
    assert not at.exception, at.exception
    labels = [e.label for e in at.expander]
    for m in AR.MECHANISMS:
        assert any(l.startswith(f"{m.number} \u00b7 {m.title}") for l in labels), m.title
    md = " ".join(m.value for m in at.markdown)
    for h in HEADINGS:
        assert md.count(h) >= 9, h
    assert md.count("Established biological knowledge: none") >= 9
    assert "B \u00b7 Mechanisms" in md and 'id="section-a"' in md
    for n in range(1, 10):
        assert f'id="mech-{n}"' in md and f"#mech-{n}" in md


def test_page_leaks_no_identifiers_code_or_unquoted_latex():
    at = _page()
    idents = set(STATE_NAMES) | set(AR.ALGEBRAIC_NAMES) | set(REGISTRY)
    for m in at.markdown:
        v = m.value
        if v.lstrip().startswith("<style>"):
            continue
        assert "`" not in v
        plain = re.sub(r"\$\$.+?\$\$|\$.+?\$", " ", v, flags=re.S)
        plain = re.sub(r"<[^>]+>", " ", plain)
        assert not re.search(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", plain), plain[:120]
        assert not re.search(r"\b(E\d{1,2}:[a-z_A-Z]+)\b", v)
        for ident in ("d_tilde", "g_tilde", "c_hat", "S_hat", "a2a_n", "rhoA", "eps_M"):
            assert ident not in plain, (ident, plain[:100])


def test_cross_link_buttons_focus_the_diagram_and_pills_open_a_connection():
    at = _page()
    at.button(key="mech_focus_purinergic_purinergic").click().run()
    assert not at.exception and at.session_state["arch_focus"] == "purinergic"
    # the callback that the link pills use
    from app.ui import mechanism_sections as MS
    at.session_state["mech_link_purinergic"] = "Ca>Nu"
    MS_conn = X.connection_for("Ca", "Nu")
    assert MS_conn == "astro>purinergic>off"


def test_switch_section_separates_reference_behaviour_from_what_each_switch_would_do():
    at = _page()
    md = " ".join(m.value for m in at.markdown)
    assert "Active Reference behaviour: none of these acts." in md
    assert md.count("If it were turned on") == 4        # one block for each of the four contested switches; M only enters the drive u
    for p in AR.SWITCH_PARAMETERS:
        assert MT.render(REGISTRY[p].description, block=False).replace("\u2060", "") in md.replace("\u2060", "")
    assert f"through {MT.inline('g_C')}" in md and f"through {MT.inline('Gamma')}" in md      # reached only through these gates
    assert MT.RELATIONS["u"] in md and "no effect on the Reference" in md


def test_cross_link_callback_opens_the_connection_in_section_a(monkeypatch):
    from app.ui import mechanism_sections as MS
    import streamlit as st
    state = {"mech_link_purinergic": "Ca>Nu", "arch_focus": "purinergic"}
    monkeypatch.setattr(st, "session_state", state, raising=False)
    MS._open_link("mech_link_purinergic")
    assert state["arch_conn"] == "astro>purinergic>off" and state["arch_link_astro>purinergic>off"] == "Ca>Nu" and state["arch_focus"] == "all"
    state2 = {}
    monkeypatch.setattr(st, "session_state", state2, raising=False)
    MS._focus_group("astro")
    assert state2 == {"arch_focus": "astro", "arch_conn": None}


def test_registry_text_is_only_retypeset_never_reworded():
    for r in EV.rows():
        for field in ("claim", "what_it_cannot_justify", "key_challenge", "citation"):
            out = X.plain_registry_text(r[field])
            assert out.replace("\u2192", "->") == r[field].replace("`", "")
            assert "`" not in out and "->" not in out


def test_no_authored_or_registry_text_renders_adjacent_math_spans():
    """`$a$$b$` is parsed as a display-math delimiter and breaks KaTeX (found in the browser check): no text may produce it."""
    texts = [t.role for t in ET.TERMS.values()] + [m.represents for m in AR.MECHANISMS] + [c.summary for c in AR.COMPONENTS]
    texts += [o.text for o in AR.OMISSIONS] + [g.summary for g in AR.DIAGRAM_GROUPS] + list(AR.IMPLEMENTATION_NOTES)
    texts += [s for d in (X.BACKGROUND, X.ABSTRACTIONS, X.CANNOT_CONCLUDE) for v in d.values() for s in v]
    texts += [AR.describe(n)[1] for n in AR.variable_names()] + [X.plain_registry_text(r[f]) for r in EV.rows() for f in ("claim", "what_it_cannot_justify", "key_challenge")]
    for t in texts:
        out = MT.render(t, block=False)
        assert not re.search(r"\$\$", re.sub(r"\\\$", "", out)), (t[:80], out[:120])


# ------------------------------------------------------------------------------ scientific-content audit guards
def test_every_switch_a_mechanism_depends_on_is_named_as_switched_off_in_its_description():
    for m in AR.MECHANISMS[:8]:
        text = m.represents + " ".join(X.ABSTRACTIONS[m.key])
        for sw in m.switches:
            assert f"[[{sw}]]" in text, (m.title, sw)
    assert "switched off in the Reference" in AR.BY_KEY["purinergic"].represents
    assert "[[rho_A]]" in AR.BY_KEY["calcium"].represents                       # Ca is observational because of this switch


def test_statements_about_the_registry_match_the_registry():
    rows = {r["id"]: r for r in EV.rows()}
    for eid in ("E02", "E03"):                                                  # 'the registry records both suppressions as contested'
        assert rows[eid]["literature_assessment"] == "contested"
    assert "state dependent" in rows["E16"]["claim"]                            # 'direction recorded as state dependent'
    assert "bidirectional" in rows["E17"]["key_challenge"]                      # 'real plasticity is bidirectional'
    for sw in AR.SWITCH_PARAMETERS:                                             # 'evidence type of all four is contested'
        assert any(r["evidence_type"] == "contested" and sw in EV.tokens(r["parameter_symbols"]) for r in EV.rows()), sw
    assert rows["E19"]["literature_assessment"] == "weakly_supported"           # '... for iota_C the assessment is weakly supported'
    assert rows["E21"]["literature_assessment"] == "insufficient_evidence" and "abstract input knobs" in rows["E21"]["key_challenge"]
    for k, text in ((("microglia", X.CANNOT_CONCLUDE["microglia"][0])),):
        assert "literature review" in text and "retrieved" in text
    review = (ROOT / "docs" / "literature_review.md").read_text()
    assert "UNSUPPORTED" in review and "no direct demonstration" in review      # backs the 'no support found' sentence


def test_authored_wording_avoids_causal_and_certain_language():
    banned = r"\b(causes?|caused|leads? to|results? in|is responsible|are responsible|proves?|proven|shows? that|demonstrates?|always|never|establish(ed|es)?)\b"
    texts = [s for d in (X.BACKGROUND, X.ABSTRACTIONS, X.CANNOT_CONCLUDE) for v in d.values() for s in v] + [m.represents for m in AR.MECHANISMS]
    for t in texts:
        low = t.lower()
        hit = re.search(banned, low)
        assert not hit or t in X.ABSTRACTIONS["dopamine_input"], (hit and hit.group(0), t[:90])
    for t in X.CANNOT_CONCLUDE.values():
        assert all(s.startswith("That ") for s in t)                            # each is a conclusion that must NOT be drawn


def test_page_describes_dependence_in_the_equations_not_biological_action():
    at = _page()
    md = " ".join(m.value for m in at.markdown)
    assert md.count("what this mechanism depends on in the equations") >= 7 and md.count("what depends on this mechanism in the equations") >= 7
    assert "what acts on this mechanism" not in md and "what it acts on" not in md
    caps = " ".join(c.value for c in at.caption)
    assert "schematic illustrations" in caps and "no morphology" in caps
    assert "eight mechanisms and the switches that are off in the Reference" in md


def test_numbers_in_math_are_never_written_with_a_minus_sign_exponent():
    assert X.number_tex(8.2287e-05) == r"8.229\times10^{-5}" and X.number_tex(62.5) == "62.5" and X.number_tex(0.25) == "0.25"
    at = _page()
    md = " ".join(m.value for m in at.markdown)
    for m in re.finditer(r"\$([^$\n|]+)\$", md):
        assert not re.search(r"\d[eE]-\d", m.group(1)), m.group(0)             # no '8.229e-05' inside math (it would render as a subtraction)


def test_buttons_use_short_names_that_fit_a_narrow_screen():
    assert set(X.GROUP_SHORT) == set(AR.GROUP_BY_KEY) and all(len(v) <= 30 for v in X.GROUP_SHORT.values())


def test_a_mechanism_without_tabulated_effects_has_no_adjustable_parameter():
    """The parameter table drops its raising/lowering columns only when nothing in it has a tabulated effect; the caption that says
    so also claims there is no Explore slider, so that must be true."""
    for k in KEYS:
        rows = X.parameter_rows(k)
        if rows and all(not r["increase"] and not r["decrease"] for r in rows):
            assert not any(r["explore"]["adjustable"] for r in rows), k
    assert [k for k in KEYS if all(not r["increase"] for r in X.parameter_rows(k))] == ["neuronal_activity", "stress"]

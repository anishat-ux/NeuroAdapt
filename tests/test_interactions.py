"""Section C (Interactions): the data in `app/core/interactions.py` and the page that shows it.
Every interaction displayed must be a link of the verified dependency graph; its classification (direct / mediated / through neuronal
activity), its Reference status, its evidence attachment and the protocol-input reach must each be re-derived here independently of the
code under test, and the numerical claims checked against the frozen engine. Wording must describe dependence, not biological action."""
import re
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from app.core import architecture as AR  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import equation_terms as ET  # noqa: E402
from app.core import evidence as EV  # noqa: E402
from app.core import interactions as I  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import mechanisms as X  # noqa: E402
from app.ui import interaction_sections as IS  # noqa: E402
from app.ui import mechanism_sections as MS  # noqa: E402
import verification as VF  # noqa: E402
from neuroadapt_model.equations import rhs_terms  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
GRAPH = {(L["source"], L["destination"]): L for L in AR.graph()["links"] + AR.graph()["input_links"]}
ENG, BASE, PTS = VF.sample_states()
FROZEN, ON = VF.reference_model(False), VF.reference_model(True)


# ------------------------------------------------------------------------------ every interaction is a verified link
def test_the_interactions_are_exactly_the_verified_links():
    pairs = [L.pair for L in I.links()]
    assert len(pairs) == len(set(pairs)) == 44 and set(pairs) == set(GRAPH)
    state_pairs = {p for p in pairs if p[0] != I.INPUT}
    assert len(state_pairs) == 38 and {p[1] for p in pairs} <= set(STATE_NAMES)
    assert state_pairs == {(s, d) for s, d in VF.dependency_pairs(True)}               # the numerical Jacobian structure, switches on
    for L in I.links():
        g = GRAPH[L.pair]
        assert list(L.terms) == g["terms"] and list(L.inactive_terms) == g["inactive_terms"] and L.active == g["active"]
        for tid in L.terms:
            t = ET.TERMS[tid]
            assert t.destination == L.destination
            assert (L.source in t.sources) if L.origin != I.INPUT else t.driven_by_input


def test_origins_and_targets_follow_the_mechanism_partition():
    assert I.STATE_MECHANISMS == (1, 3, 4, 5, 6, 7, 8) and I.TARGETS == I.STATE_MECHANISMS and I.ORIGINS == (I.INPUT,) + I.STATE_MECHANISMS
    assert 2 not in I.ORIGINS and 9 not in I.ORIGINS and I.INPUT not in STATE_NAMES
    seen = []
    for (o, t), ls in I.matrix().items():
        for L in ls:
            assert L.origin == o and L.target == t == AR.MECH_OF_VARIABLE[L.destination]
            assert (o == I.INPUT and L.source == I.INPUT) or (o == AR.MECH_OF_VARIABLE[L.source])
            seen.append(L.pair)
    assert sorted(seen) == sorted(GRAPH) and len(seen) == 44                                 # each link in exactly one cell


def test_cell_status_matches_the_reference():
    st = {(o, t): I.cell_status(ls) for (o, t), ls in I.matrix().items()}
    assert st[(4, 5)] == "disabled" and st[(6, 7)] == "disabled"                            # Ca->Nu ; Cy->W1, Cy->W2
    assert st[(5, 6)] == "mixed" and st[(I.INPUT, 7)] == "mixed" and st[(1, 7)] == "mixed"  # Ad->Mr off ; psi2 part of the W2 links
    assert st[(1, 1)] == "none" and st[(4, 4)] == "none" and st[(7, 7)] == "none"
    assert {k for k, v in st.items() if v == "disabled"} == {(4, 5), (6, 7)}
    assert sum(len(ls) for ls in I.matrix().values()) == 44


# ------------------------------------------------------------------------------ direct vs mediated, re-derived independently
def _deps(name):
    defs = [MT.RELATIONS[name]] if name in MT.RELATIONS else []
    defs += [d[name] for d in list(MT.EQUATION_HELPERS.values()) + list(MT.RELATION_HELPERS.values()) if name in d]
    return [s for tex in defs for s in MT.symbols_in(tex.split("=", 1)[1]) if s != name]


def _leaves(name, seen=None):
    """states / eps that `name` ultimately depends on, and the algebraic quantities passed on the way."""
    seen = seen if seen is not None else set()
    if name in STATE_NAMES or name == "eps":
        return {name}
    if name in seen:
        return set()
    seen.add(name)
    out = set()
    for d in _deps(name):
        out |= _leaves(d, seen)
    return out


@pytest.mark.parametrize("link", I.links(), ids=lambda L: f"{L.source}>{L.destination}")
def test_direct_mediated_and_neuronal_classification(link):
    leaf = "eps" if link.source == I.INPUT else link.source
    direct, mediators = False, set()
    for tid in link.terms:
        syms = MT.symbols_in(ET.TERMS[tid].latex)
        direct |= leaf in syms
        for a in AR.ALGEBRAIC_NAMES:                                                        # algebraic quantities read by, or beneath, the term
            reach = set()
            for s in syms:
                reach |= _closure_names(s)
            if a in reach and leaf in _leaves(a):
                mediators.add(a)
    assert link.direct == direct
    assert set(link.mediators) == mediators and link.mediated == bool(mediators)
    assert link.via_neuronal == bool(mediators & set(AR.BY_NUMBER[2].algebraics))
    assert link.route == ("both" if direct and mediators else "direct" if direct else "mediated")


def _closure_names(sym, seen=None):
    seen = seen if seen is not None else set()
    if sym in seen:
        return set()
    seen.add(sym)
    out = {sym}
    for d in _deps(sym):
        out |= _closure_names(d, seen)
    return out


def test_route_counts_are_those_of_the_graph():
    c = I.overview_counts()
    assert (c["direct_only"], c["both"], c["mediated_only"]) == (7, 2, 35) and c["direct_only"] + c["both"] + c["mediated_only"] == c["total"] == 44
    assert {L.pair for L in I.links() if L.route == "direct"} == {("U", "G"), ("Ca", "Nu"), ("Mr", "Cy"), ("G", "U"), ("Cy", "S"), ("R", "S"), (I.INPUT, "D")}
    assert c["via_neuronal"] == 20 == len(I.neuronal_mediator()["links"])


def _flat(mp, x, eps):
    return {f"{eq}:{n}": v for eq, d in rhs_terms(list(x), eps, VF.A_REFERENCE, mp, ENG.cal.derived, BASE.N1, BASE.N2).items() for n, v in d.items()}


@pytest.mark.parametrize("link", I.links(), ids=lambda L: f"{L.source}>{L.destination}")
def test_each_dependence_moves_its_responsible_terms_in_the_engine(link):
    """Mediated or direct, the source really changes the terms named: perturb it (or toggle the input) in the engine, switches on."""
    moved = False
    for x, eps in PTS:
        base = _flat(ON, x, eps)
        if link.origin == I.INPUT:
            new = _flat(ON, x, 1.0 - eps)
        else:
            x2 = list(x)
            i = STATE_NAMES.index(link.source)
            x2[i] = x2[i] * (1 + 1e-3) + 1e-4
            new = _flat(ON, x2, eps)
        moved |= any(abs(new[t] - base[t]) > 1e-9 * (1 + abs(base[t])) for t in link.terms)
    assert moved


# ------------------------------------------------------------------------------ Reference status and switches
def test_status_and_switches_match_the_reference_configuration():
    assert {L.pair for L in I.links() if not L.active} == {("Ca", "Nu"), ("Ad", "Mr"), ("Cy", "W1"), ("Cy", "W2")}
    assert {L.pair for L in I.partly_disabled_links()} == {("D", "W2"), ("G", "W2"), ("Ad", "W2"), (I.INPUT, "W2")}
    off = set(VF.dependency_pairs(False))
    for L in I.links():
        if L.origin != I.INPUT:
            assert (L.pair in off) == L.active
            assert L.switches == tuple(GRAPH[L.pair]["switches"])                           # same switches as the graph
        for sw in L.switches:
            assert float(REGISTRY[sw].default) == 0.0
    assert dict((L.pair, L.switches) for L in I.links() if not L.active) == {
        ("Ca", "Nu"): ("rho_A",), ("Ad", "Mr"): ("gamma_A2A",), ("Cy", "W1"): ("iota_C",), ("Cy", "W2"): ("iota_C", "psi2")}
    for x, eps in PTS:                                                                      # the disabled term is exactly zero at the Reference
        assert _flat(FROZEN, x, eps)["E10:potentiation"] == 0.0 and _flat(FROZEN, x, eps)["E4:astro_release_rhoA"] == 0.0
    assert any(_flat(replace_params(FROZEN, psi2=0.2), x, eps)["E10:potentiation"] != 0.0 for x, eps in PTS)


def test_switch_rows_agree_with_the_switch_cards_and_registry():
    rows = {r["param"]: r for r in I.switch_rows()}
    assert list(rows) == list(AR.SWITCH_PARAMETERS)
    cards = {c["param"]: c for c in AR.switch_cards()}
    for p, r in rows.items():
        assert r["default"] == 0.0 and r["terms_off"] == cards[p]["terms_off"] and r["standings"] == cards[p]["standings"]
        assert {L.pair for L in r["links_disabled"]} <= {L.pair for L in I.links() if not L.active}
        assert all(s.level != "established" for s in r["standings"])
    assert {L.pair for r in rows.values() for L in r["links_disabled"]} == {L.pair for L in I.links() if not L.active}
    rec = {r["id"]: r for r in EV.rows()}
    for eid in ("E07", "E14", "E18", "E19"):                                                  # 'contested' in the page text
        assert "contested" in (rec[eid]["evidence_type"], rec[eid]["literature_assessment"])


# ------------------------------------------------------------------------------ protocol input
def test_protocol_input_links_are_the_terms_that_contain_the_input_and_nothing_else():
    rows = I.input_rows()
    assert all(L.origin == I.INPUT and L.source == I.INPUT for L in rows)
    assert {L.destination for L in rows} == {"D", "G", "Nu", "W1", "W2", "S"}
    assert {t for L in rows for t in L.terms} == {t.id for t in ET.TERMS.values() if t.driven_by_input}
    changed = set()
    for x, eps in PTS:
        a, b = _flat(ON, x, 0.0), _flat(ON, x, 1.0)
        changed |= {ET.TERMS[k].destination for k in a if abs(a[k] - b[k]) > 1e-12}
    assert changed == {L.destination for L in rows}                                         # the engine agrees: nothing else reads the input directly
    assert I.link(I.INPUT, "D").route == "direct" and I.link(I.INPUT, "G").mediators == ("u", "r")


def test_reach_layers_are_structural_and_cover_the_model():
    lay = I.reach_layers()
    assert set(lay) == set(STATE_NAMES)
    assert {s for s, k in lay.items() if k == 1} == {L.destination for L in I.input_rows() if L.active}
    for L in I.links():
        if L.origin != I.INPUT and L.active and L.source in lay:
            assert lay[L.destination] <= lay[L.source] + 1
    assert [ss for _, ss in I.reach_by_step()] == [["D", "G", "Nu", "W1", "W2", "S"], ["Ca", "Ad", "Mr", "U", "R"], ["Cy"]]


def test_the_simulated_reference_run_really_departs_from_rest_in_every_state():
    r = eb.run(eb.RunRequest.from_named("A-secondary", classify=False))
    assert r.ok
    for s in STATE_NAMES:
        assert abs(r.series[s] - r.series[s][0]).max() > 1e-9, s                                # every state leaves its starting value


# ------------------------------------------------------------------------------ evidence and wording
def test_attached_evidence_is_the_registrys_and_nothing_is_upgraded():
    ids = {r["id"] for r in EV.rows()}
    for L in I.links():
        assert set(L.evidence_ids) <= ids
        for item in I.link_evidence(L):
            assert item["standing"].level != "established" and item["standing"].assessment == item["row"]["literature_assessment"]
    assert {L.pair for L in I.links() if not L.evidence_ids} == {("S", "Nu"), ("Mr", "Cy")}
    assert I.link("Cy", "W2").evidence_ids == ("E19",) and I.link(I.INPUT, "D").evidence_ids == ("E21",)
    for L in I.links():                                                                     # re-derive the rule one level deep, independently
        want = set()
        for r in EV.rows():
            eq, pp = AR._norm_tokens(r["equation_ids"]), EV.tokens(r["parameter_symbols"])
            med = set()
            for m in L.mediators:
                med |= {s for s in MT.symbols_in(MT.RELATIONS[m].split("=", 1)[1]) if s in REGISTRY}
            for tid in L.terms:
                t = ET.TERMS[tid]
                if (t.equation in eq or any(m in eq for m in L.mediators)) and pp & (set(t.direct_parameters) | med):
                    want.add(r["id"])
        assert set(L.evidence_ids) == want, L.pair
    assert I.overview_counts()["with_evidence"] == 42 and I.overview_counts()["without_evidence"] == 2


def test_neuronal_mediator_is_a_group_of_computed_quantities_not_a_state():
    nm = I.neuronal_mediator()
    assert tuple(nm["quantities"]) == AR.BY_NUMBER[2].algebraics and not set(nm["quantities"]) & set(STATE_NAMES)
    assert AR.BY_NUMBER[2].states == () and nm["targets"] == ["Nu", "W1", "W2", "S"]
    assert set(nm["origins"]) == {"D", "G", "Ad", "W1", "W2", I.INPUT}
    assert all(m in AR.ALGEBRAIC_NAMES for r in I.mediator_rows() for m in [r["name"]]) and len(I.mediator_rows()) == 26


def test_shared_signals_and_loops_are_read_from_the_graph():
    assert [(r["name"], r["mechanisms"]) for r in I.shared_signals()] == [("D", [3, 4, 5, 7, 8]), ("Ad", [3, 6, 7, 8]), ("G", [4, 5, 7, 8]), ("Cy", [3, 7, 8])]
    assert [r["name"] for r in I.convergence_points()] == ["Nu", "S", "W1", "W2"]
    assert set(I.two_way_pairs()) == {("G", "U"), ("Nu", "Ad"), ("Nu", "Mr"), ("Mr", "Cy"), ("S", "R")}


def test_authored_text_describes_dependence_not_biological_action():
    banned = r"\b(causes?|caused|leads? to|results? in|acts? on|activates?|inhibits?|stimulates?|proves?|proven|demonstrates?|shows that)\b"
    for t in IS.LIMIT_CAN + IS.LIMIT_CANNOT:
        assert not re.search(banned, t.lower()), t
        for tok in re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", t):
            assert MT.known(tok)
        assert MT.render(MT.render(t, block=False), block=False) == MT.render(t, block=False)
    assert all(not re.search(r"\$\$", re.sub(r"\\\$", "", MT.render(t, block=False))) for t in IS.LIMIT_CAN + IS.LIMIT_CANNOT)


# ------------------------------------------------------------------------------ the page
def _page(pair=None):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    at.switch_page("views/architecture.py").run()
    if pair:
        at.selectbox(key="sec_c_pair").set_value(pair).run()
    return at


def _md(at):
    return " ".join(m.value for m in at.markdown)


def test_matrix_shows_exactly_the_verified_counts_and_statuses():
    html = [m.value for m in _page().markdown if 'class="na-matrix"' in m.value]
    assert len(html) == 1
    rows = re.findall(r"<tr><th class=\"rowh\"[^>]*>(.*?)</th>(.*?)</tr>", html[0])
    assert [r[0] for r in rows] == ["Input"] + [str(m) for m in I.STATE_MECHANISMS]
    for (label, cells), o in zip(rows, I.ORIGINS):
        tds = re.findall(r'<td class="c ([a-z ]+)"[^>]*>(\d*)</td>', cells)
        assert len(tds) == 7
        for (cls, n), t in zip(tds, I.TARGETS):
            ls = I.cell(o, t)
            assert cls.split()[0] == I.cell_status(ls) and (int(n) if n else 0) == len(ls), (o, t)


def test_page_has_every_part_of_section_c_and_the_honest_evidence_line():
    at = _page()
    assert not at.exception, at.exception
    md = _md(at)
    for h in ("C \u00b7 Interactions", "Overview", "Connections between mechanisms", "Mediators and shared variables",
              "Enabled and disabled connections", "Protocol input", "What this graph can and cannot establish"):
        assert h in md, h
    assert 'id="section-c"' in md and "is not a mechanism" in md and "Established biological knowledge: **none**" in md
    assert "in the equations" in md and "It does not mean that the same interaction has been shown to occur in biology" in md
    assert "imposed on the model from outside" in md and "not a state variable" in md
    assert "Alternative configurations" in md and "The Reference is never changed by it" in md
    for name, _ in AR.STATUS_DEFINITIONS:
        assert name in md                                                                    # the three-term vocabulary is defined on the page
    infos = " ".join(i.value for i in at.info)
    assert AR.MEDIATION_NOTE in infos and "not tested by holding those quantities fixed" in md
    assert "(#mech-9)" in md and "(#mech-2)" in md
    c = I.overview_counts()
    assert f"### {c['state_links']}" in md and f"### {c['via_neuronal']}" in md
    assert "reaches 12 of the 12 state variables" in md


@pytest.mark.parametrize("o,t,n", I.pair_options(), ids=lambda v: str(v))
def test_every_pair_opens_with_its_verified_dependences_only(o, t, n):
    at = _page(I.pair_key(o, t))
    assert not at.exception, at.exception
    md = _md(at)
    ls = I.cell(o, t)
    table = next(m.value for m in at.markdown if m.value.startswith("| Dependence | Route | Computed quantities on the route | Equation terms |"))
    rows = [r for r in table.splitlines()[2:] if r.startswith("|")]
    assert len(rows) == len(ls) == n
    for L, row in zip(ls, rows):
        row = row.replace("\u2060", "")                                                      # U+2060 only keeps punctuation attached
        assert row.startswith(f"| {IS.dep(L)} |"), (row[:60], IS.dep(L))
        assert IS.ROUTE_TEXT[L.route] in row and IS.status_text(L) in row
    assert f"{n} dependence" in md and any(e.label == "Equation terms behind these dependences" for e in at.expander)
    for tid in {t_ for L in ls for t_ in L.terms}:
        assert f"${ET.TERMS[tid].latex}$" in md                                              # every responsible term is displayed
    assert "`" not in "".join(m.value for m in at.markdown if not m.value.lstrip().startswith("<style>"))


def test_full_list_contains_all_dependences_and_page_leaks_no_identifiers():
    at = _page(I.pair_key(I.INPUT, 7))
    full = next(m.value for m in at.markdown if m.value.startswith("| Dependence | From \u2192 to |"))
    rows = [r for r in full.splitlines()[2:] if r.startswith("|")]
    assert len(rows) == 44
    assert {r.split("|")[1].strip() for r in rows} == {IS.dep(L) for L in I.links()}
    idents = set(STATE_NAMES) | set(AR.ALGEBRAIC_NAMES) | set(REGISTRY)
    start = False
    for m in at.markdown:
        v = m.value
        if "C \u00b7 Interactions" in v or 'id="section-c"' in v:
            start = True
        if not start or v.lstrip().startswith("<style>"):
            continue
        plain = re.sub(r"<[^>]+>", " ", re.sub(r"\$\$.+?\$\$|\$.+?\$", " ", v, flags=re.S))
        assert not re.search(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", plain), plain[:100]
        assert not re.search(r"\bE\d{1,2}:[a-z_A-Z]+\b", v)
        for ident in ("d_tilde", "g_tilde", "c_hat", "S_hat", "a2a_n", "rhoA", "eps_M", "Nbar", "I1"):
            assert ident not in plain, ident


def test_cross_links_open_the_dependence_in_section_a(monkeypatch):
    import streamlit as st
    state = {"sec_c_link_input>7": "input>W2", "arch_focus": "astro"}
    monkeypatch.setattr(st, "session_state", state, raising=False)
    MS._open_link("sec_c_link_input>7")
    conn = state["arch_conn"]
    assert ("input", "W2") in next(s for s in AR.segments() if s.key == conn).links
    assert state[f"arch_link_{conn}"] == "input>W2" and state["arch_focus"] == "all"
    assert {o["key"] for o in AR.connection_options()} >= {conn}


def test_section_a_and_b_are_unchanged_by_section_c():
    md = _md(_page())
    assert 'id="section-a"' in md and "B \u00b7 Mechanisms" in md and "What the model does not represent" in md
    assert md.count("Established biological knowledge: none") >= 9                         # Section B



def test_status_vocabulary_is_consistent_across_sections_a_and_c():
    """Sections A and C use one vocabulary: present in the equations / enabled in the Reference / disabled in the Reference."""
    at = _page(I.pair_key(I.INPUT, 7))
    md = _md(at) + " ".join(c.value for c in at.caption) + " ".join(e.label for e in at.expander)
    sec_a = md.split('id="section-c"')[0].split("B \u00b7 Mechanisms")[0]
    sec_c = md.split('id="section-c"')[1] if 'id="section-c"' in md else ""
    for old in ("disabled under Reference defaults", "Disabled under Reference defaults", "Active connection in the Reference",
                "present in the Reference", "Present in the Reference", "(disabled in Reference)", "Present, one term disabled",
                "Active and disabled connections", "Status: active in the Reference"):
        assert old not in sec_a and old not in sec_c, old
    assert "Enabled in the Reference" in sec_a and "Disabled in the Reference" in sec_a
    assert "enabled in the Reference" in sec_c and "present in the equations" in sec_c
    for L in I.links():
        txt = IS.status_text(L)
        assert txt.startswith("disabled") if not L.active else txt.startswith("enabled")
    from app.ui import arch_diagram as AD
    h = AD.render()
    assert "Disabled in Reference<" not in h and h.count("Disabled in the Reference") >= 3


def test_mediation_limitation_is_stated_wherever_routes_are_shown():
    note = AR.MEDIATION_NOTE
    assert "has not been tested numerically by holding the intermediate quantities fixed" in note
    assert "not a numerically demonstrated chain of effects" in note
    assert any("not tested by holding those quantities fixed" in s for s in IS.LIMIT_CAN)
    assert any("not from experiments on the engine that hold intermediate quantities fixed" in s for s in IS.LIMIT_CANNOT)
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    at.switch_page("views/architecture.py").run()
    at.selectbox(key="arch_conn").set_value("transmitters>neurons>on").run()
    at.session_state["arch_link_transmitters>neurons>on"] = "D>Nu"
    at.run()
    caps = " ".join(c.value for c in at.caption)
    assert note in caps                                                                       # Section A inspector shows the note with the route
    for word in ("proves", "demonstrates that", "numerically proven"):
        assert word not in note.lower()

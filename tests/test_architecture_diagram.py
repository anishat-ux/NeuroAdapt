"""Section A of the Model Architecture page: the cell-level diagram (`app/ui/arch_diagram.py`) and the page around it.
The diagram may only draw what the Stage 1 data layer (the verified dependency graph) contains, must show every variable once,
must keep its labels typeset (no raw identifiers or LaTeX), and must lay out without overlaps in both layouts."""
import html as htmllib
import re
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core import architecture as AR  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.ui import arch_diagram as AD  # noqa: E402
from app.ui import theme as T  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
ALL_LINKS = {(L["source"], L["destination"]) for L in AR.graph()["links"] + AR.graph()["input_links"]}


def layout_html(key, **kw):
    L = next(x for x in AD.LAYOUTS if x.key == key)
    return AD.render_layout(L, **kw)


def paths(h):
    """[(css classes, data-key, set of links)] of every arrow in one layout."""
    out = []
    for m in re.finditer(r'<path d="[^"]*" class="([^"]*)" data-key="([^"]*)" data-links="([^"]*)"', h):
        key = m.group(2)
        if key.startswith("local:"):
            key = "local:" + ">".join(AD.decode(c) for c in key[6:].split(">"))
        out.append((m.group(1).split(), key, {tuple(AD.decode(c) for c in x.split(">")) for x in m.group(3).split(";") if x}))
    return out


# ------------------------------------------------------------------------------ only verified connections are drawn
def test_wide_diagram_draws_every_verified_link_and_nothing_else():
    drawn = set()
    for cls, key, links in paths(layout_html("wide")):
        assert links and links <= ALL_LINKS, (key, links - ALL_LINKS)
        drawn |= links
    assert drawn == ALL_LINKS and len(ALL_LINKS) == 38 + 6


def test_each_arrow_carries_exactly_the_links_of_its_segment():
    by_key = {s.key: set(s.links) for s in AR.segments()}
    for cls, key, links in paths(layout_html("wide")):
        if not key.startswith("local:"):
            assert links == by_key[key], key
    local = {k for _, k, _ in paths(layout_html("wide")) if k.startswith("local:")}
    assert local == {f"local:{L['source']}>{L['destination']}" for L in AR.local_links()}


def test_disabled_arrows_are_dashed_and_labelled_with_their_switch():
    h = layout_html("wide")
    off = [(k, l) for c, k, l in paths(h) if "off" in c]
    assert {k for k, _ in off} == {s.key for s in AR.segments() if not s.active}
    for c, k, links in paths(h):
        for pair in links:
            L = AR.link(*pair)
            if "off" in c:
                assert not L["active"]
            else:
                assert L["active"]
    assert h.count('class="bd') == len(off) == 3          # four disabled links, carried by three arrows (Cy->W1 and Cy->W2 share one)
    for s in AR.segments():
        if not s.active:
            for sw in s.switches:
                assert f"{MT.inline(sw)} $= 0$" in h
    assert h.count("Disabled in the Reference") == 3


def test_selecting_a_link_draws_only_its_arrows_and_a_route_through_the_actual_nodes():
    pair = ("D", "Nu")                                    # reaches Nu only through neuronal activity
    h = layout_html("wide", selected=pair)
    hl = [k for c, k, l in paths(h) if "hl" in c]
    assert set(hl) == {s.key for s in AR.segments() if pair in s.links} and len(hl) == 2
    assert len(re.findall(r'class="route"', h)) == 1
    assert re.search(r'class="nd hub sel"', h) and re.search(r'class="nd  sel"|class="nd sel"', h)
    pair2 = ("D", "W1")                                   # both direct and through the mediator
    assert len(re.findall(r'class="route"', layout_html("wide", selected=pair2))) == 2
    pair3 = ("Nu", "Ad")                                  # local arrow
    h3 = layout_html("wide", selected=pair3)
    assert [k for c, k, l in paths(h3) if "hl" in c] == ["local:Nu>Ad"] and 'class="route"' not in h3


def test_narrow_layout_draws_arrows_only_for_the_selection():
    base = paths(layout_html("tall"))
    assert {k for _, k, _ in base} == {k for _, k, _ in paths(layout_html("wide")) if k.startswith("local:")}
    foc = paths(layout_html("tall", focus="purinergic"))
    segs = {k for _, k, _ in foc if not k.startswith("local:")}
    assert segs and segs == {s.key for s in AR.segments() if "purinergic" in (s.origin, s.target)}
    sel = paths(layout_html("tall", selected=("Ca", "Nu")))
    assert {k for _, k, _ in sel if not k.startswith("local:")} == {"astro>purinergic>off"}


def test_focus_dims_other_groups_without_removing_them():
    h = layout_html("wide", focus="astro")
    assert h.count('class="pnl dim"') == 5 and h.count('class="pnl"') == 1
    assert len(re.findall(r'<div class="nd', h)) == 14


# ------------------------------------------------------------------------------ every variable once, typeset, no raw identifiers
@pytest.mark.parametrize("key", ["wide", "tall"])
def test_every_state_and_derived_quantity_is_in_the_diagram_once(key):
    h = layout_html(key)
    assert len(re.findall(r'<div class="nd ', h)) == 14                 # 12 states + mediator + protocol input
    assert len(re.findall(r'<div class="dq', h)) == 26                  # the 26 algebraic quantities (u sits beside the input)
    for n in STATE_NAMES:
        assert h.count(f"\n\n{MT.inline(n)}\n\n<div class=\"cap\">") == 1, n
    shown = set(re.findall(r'title="([^"]*) \(derived quantity\)"', h))
    assert shown == {htmllib.escape(AR.plain_label(n), quote=True) for n in AR.ALGEBRAIC_NAMES}
    assert len(shown) == 26


def test_no_raw_identifiers_or_latex_are_visible():
    for key in ("wide", "tall"):
        h = layout_html(key, selected=("D", "Nu"))
        no_math = re.sub(r"\$[^$]+\$", "", h)
        visible = " ".join(re.findall(r">([^<>]+)<", no_math)) + " " + " ".join(re.findall(r'title="([^"]*)"', no_math))
        assert "\\" not in visible and "_" not in visible and "{" not in visible, visible[:200]
        for ident in list(AR.ALGEBRAIC_NAMES) + list(STATE_NAMES):
            if len(ident) > 2:
                assert not re.search(rf"\b{ident}\b", visible), ident
        for m in re.finditer(r"\$([^$]+)\$", h):
            assert m.group(1).count("{") == m.group(1).count("}")


def test_missing_labels_are_resolved():
    for n in ("d_tilde", "g_tilde", "u", "r", "a2a_n", "a2a_m", "g_C", "Gamma", "P1", "Q1", "P2", "Q2"):
        label, meaning = AR.describe(n)
        assert label != n and "_" not in label and meaning
    assert MT.inline("d_tilde") == "$\\tilde{d}$" and MT.inline("g_tilde") == "$\\tilde{g}$"
    assert set(AR.ALGEBRAIC_LABELS) == {n for n in AR.ALGEBRAIC_NAMES if n not in AR.V.BY_NAME and n not in AR.PG.DERIVED}


# ------------------------------------------------------------------------------ geometry
def _inside(r, p, pad=0.0):
    return p[0] - pad <= r[0] and p[1] - pad <= r[1] and r[0] + r[2] <= p[0] + p[2] + pad and r[1] + r[3] <= p[1] + p[3] + pad


def _overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


@pytest.mark.parametrize("L", AD.LAYOUTS, ids=lambda L: L.key)
def test_layout_has_no_overlaps_and_everything_sits_in_its_panel(L):
    panels = {k: v for k, v in L.panels.items() if k != "input"}
    items = {}
    for g in AR.DIAGRAM_GROUPS:
        p = L.panels[g.key]
        assert _inside(p, (0, 0, L.W, L.H)), g.key
        for n in g.states:
            r = AD._box(L.nodes[n])
            assert _inside(r, p) and r[1] >= p[1] + L.title_h - 2, n
            items[n] = r
        for n, r in AD._chip_rects(L, g.key, [d for d in g.derived]):
            assert _inside(r, p), (g.key, n)
            items[n] = r
    hub = AD._box(L.nodes[AR.HUB])
    assert _inside(hub, L.panels["neurons"]) and hub[1] >= L.panels["neurons"][1] + L.title_h - 2
    items[AR.HUB] = hub
    items["input"] = AD._box(L.nodes["input"])
    u = (L.chip_area["input"][0], L.chip_area["input"][1], *L.chip)
    items["u"] = u
    names = list(items)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            assert not _overlap(items[a], items[b]), (L.key, a, b)
    pk = list(panels)
    for i, a in enumerate(pk):
        for b in pk[i + 1:]:
            assert not _overlap(panels[a], panels[b]), (a, b)
        assert not _overlap(panels[a], items["input"]) and not _overlap(panels[a], items["u"]), a


# ------------------------------------------------------------------------------ theme and page
def test_family_colours_exist_for_both_modes():
    for m in ("light", "dark"):
        css = T.build_css(m)
        for g in AR.DIAGRAM_GROUPS:
            assert f"--na-f-{g.family}:" in css
        assert ".na-arch-wrap" in css and "container-type: inline-size" in css


def _page(theme="dark"):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    at.switch_page("views/architecture.py").run()
    return at


def test_page_renders_with_limitations_and_honest_evidence_status():
    at = _page()
    assert not at.exception, at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "What the model does not represent" in text
    for o in AR.OMISSIONS:
        assert o.label in text
    assert "Established biological knowledge: **none**" in text
    assert "not make them biologically unimportant" in text
    assert "absent from the equations" in text
    assert text.count("Disabled in the Reference") >= 3
    for L in AR.graph()["links"]:
        if not L["active"]:
            assert MT.inline(L["switches"][0]) in text


def test_inspector_shows_terms_parameters_and_switch_for_a_disabled_link():
    at = _page()
    opts = {o["key"]: o for o in AR.connection_options()}
    at.selectbox(key="arch_conn").set_value("astro>purinergic>off").run()
    assert not at.exception, at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "Present in the equations, disabled in the Reference" in text and "Astrocytic calcium" in text
    assert ET_TERM in text
    assert MT.inline("rho_A") in text and "E4" in text


ET_TERM = AR.ET.TERMS["E4:astro_release_rhoA"].latex


def test_every_connection_option_opens_in_the_inspector_without_error():
    at = _page()
    for o in AR.connection_options():
        at.selectbox(key="arch_conn").set_value(o["key"]).run()
        assert not at.exception, (o["key"], at.exception)


def _attribute_values(markup):
    return [(m.group(1), m.group(2)) for m in re.finditer(r'\s([a-zA-Z-]+)="([^"]*)"', markup) if m.group(1) not in ("class", "style", "d", "viewBox", "points")]


def test_no_engine_identifier_appears_in_any_markup_attribute_or_tooltip():
    from neuroadapt_model.registry import REGISTRY
    idents = set(STATE_NAMES) | set(AR.ALGEBRAIC_NAMES) | set(REGISTRY) | {"eps", "Nbar", "d_tilde", "g_tilde", "c_hat", "S_hat"}
    pages = [AD.render(), AD.render(focus="purinergic"), AD.render(selected=("D", "Nu")), AD.render(selected=("Ca", "Nu")),
             AD.render(selected_segment="astro>purinergic>off")]
    for markup in pages:
        for name, value in _attribute_values(markup):
            for tok in re.findall(r"[A-Za-z0-9_]+", value):
                assert tok not in idents, (name, value)
    at = _page()
    for m in at.markdown:
        for name, value in _attribute_values(m.value):
            for tok in re.findall(r"[A-Za-z0-9_]+", value):
                assert tok not in idents, (name, value)


def test_page_shows_no_code_spans_or_engine_names_in_visible_text():
    at = _page()
    content = lambda: [m.value for m in at.markdown if not m.value.lstrip().startswith("<style>")]  # noqa: E731
    for v in content():
        assert "`" not in v, v[:120]
    # opening the inspector for a link must not add any either
    at.selectbox(key="arch_conn").set_value("astro>purinergic>off").run()
    for v in content():
        assert "`" not in v, v[:120]
        assert "E4:" not in v

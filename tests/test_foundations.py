"""Section E (Mathematical foundations): every displayed equation, relation, calibration formula, input definition, parameter value,
initial condition, derived constant and solver setting must equal the engine and the registries; the page must show them all, typeset,
with no raw LaTeX or identifiers, and keep consistency separate from biological validity."""
import json
import math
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
from app.core import foundations as F  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.ui import foundations_section as FS  # noqa: E402
import verification as VF  # noqa: E402
from latex_eval import context, evaluate  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import EPS_S, PROTOCOL_NAMES, check_params, make_protocol, replace_params  # noqa: E402
from neuroadapt_model.protocol import build_segments, eps_at  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402
from test_app_math import _check_tex, KATEX_OK  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")
ENG = eb.load_engine()
CAL, MP, DV = ENG.cal, ENG.mp, ENG.cal.derived
REPRO = json.loads((ROOT / "experiments" / "reproducibility_hashes.json").read_text())


def _ctx(mp=MP):
    c = {p: getattr(mp, p) for p in REGISTRY if getattr(mp, p, None) is not None}
    c.update(K_7=mp.K_7, K_A2A_m_eff=mp.K_A2A_m_eff, K_A2A_m=mp.K_A2A_m_eff, Mr0=CAL.Mr0, Cy0=CAL.Cy0, eps_s=EPS_S)
    return c


# ------------------------------------------------------------------------------ B and C: governing equations and relations
@pytest.mark.parametrize("variant", ["frozen", "switches on"])
def test_every_displayed_equation_equals_the_engines_right_hand_side(variant):
    mp = VF.reference_model(variant == "switches on")
    _, base, pts = VF.sample_states()
    for x, eps in pts:
        want = rhs(list(x), eps, VF.A_REFERENCE, mp, DV, base.N1, base.N2)
        _, ctx = context(mp, DV, list(x), eps, VF.A_REFERENCE, base.N1, base.N2)
        for i in range(1, 13):
            e = f"E{i}"
            shown = MT.full_equation(e)
            assert shown.startswith(MT.EQUATIONS[e])
            local = dict(ctx)
            for hname, h in MT.EQUATION_HELPERS.get(e, {}).items():
                local[hname] = evaluate(h, local)
            got = evaluate(MT.EQUATIONS[e], local)
            assert got == pytest.approx(want[i - 1], rel=1e-9, abs=1e-12), (e, variant)


def test_every_displayed_relation_equals_the_engines_algebraic_value():
    _, base, pts = VF.sample_states()
    for x, eps in pts:
        a, ctx = context(VF.reference_model(True), DV, list(x), eps, VF.A_REFERENCE, base.N1, base.N2)
        for name in AR.ALGEBRAIC_NAMES:
            local = dict(ctx)
            for hn, h in MT.RELATION_HELPERS.get(name, {}).items():
                local[hn] = evaluate(h, local)
            assert evaluate(MT.full_relation(name).split(r",\qquad")[0], local) == pytest.approx(getattr(a, name), rel=1e-9, abs=1e-12), name


def test_positive_part_definition_matches_the_engine():
    from neuroadapt_model.algebra import pos
    assert F.numerics()["eps_s"] == EPS_S
    for v in (-1.0, 0.0, 1e-4, 0.3, 2.0):
        want = v * v / (v + EPS_S) if v > 0 else 0.0
        assert pos(v) == pytest.approx(want, rel=1e-15, abs=0)
    assert "x + \\epsilon_s" in MT.POSITIVE_PART and "(x \\le 0)" in MT.POSITIVE_PART


# ------------------------------------------------------------------------------ F: calibration, anchors and input
def test_every_calibration_formula_reproduces_the_engines_derived_constant():
    ctx = _ctx()
    for k, tex in MT.CALIBRATION_ANCHORS.items():
        ctx[k] = evaluate(tex, ctx)
    assert ctx["a1_0"] == pytest.approx(CAL.occupancy["a1_0"], rel=1e-14) and ctx["r0"] == pytest.approx(CAL.occupancy["r0"], rel=1e-14)
    assert ctx["x7_0"] == pytest.approx(CAL.occupancy["x7_0"], rel=1e-14) and ctx["Mp0"] == pytest.approx(CAL.Mp0, rel=1e-14)
    assert ctx["Cy0"] == pytest.approx(CAL.Cy0, rel=1e-12)
    assert set(MT.CALIBRATION) == set(MT._DERIVED_CONSTANTS)
    for k, tex in MT.CALIBRATION.items():
        assert evaluate(tex, ctx) == pytest.approx(getattr(DV, k), rel=1e-12, abs=1e-15), k


def test_mr0_satisfies_the_displayed_rest_condition():
    ctx = _ctx()
    ctx["x7_0"] = evaluate(MT.CALIBRATION_ANCHORS["x7_0"], ctx)
    lhs, rhs_ = MT.MR0_CONDITION.split(" = ")
    assert evaluate(lhs, ctx, rhs_only=False) == pytest.approx(evaluate(rhs_, ctx, rhs_only=False), rel=1e-10)
    assert 0 < CAL.Mr0 < 1


def test_calibration_holds_for_an_altered_parameter_set_too():
    """The formulas are the engine's formulas, not a fit to its numbers: change parameters, re-calibrate, compare."""
    from neuroadapt_model.baseline import calibrate_reference
    mp = replace_params(MP, V_G=45.0, K_G=0.7, k_E=4.0, f_conv=0.5, kappa_N=5.0, eps_pre=0.2, K_A1=0.8)
    cal = calibrate_reference(mp)
    ctx = {p: getattr(mp, p) for p in REGISTRY if getattr(mp, p, None) is not None}
    ctx.update(K_7=mp.K_7, K_A2A_m_eff=mp.K_A2A_m_eff, K_A2A_m=mp.K_A2A_m_eff, Mr0=cal.Mr0, Cy0=cal.Cy0)
    for k, tex in MT.CALIBRATION_ANCHORS.items():
        ctx[k] = evaluate(tex, ctx)
    for k, tex in MT.CALIBRATION.items():
        assert evaluate(tex, ctx) == pytest.approx(getattr(cal.derived, k), rel=1e-12, abs=1e-15), k


def test_input_function_matches_the_engines_segments():
    for p in eb.named_protocols():
        proto = make_protocol(dict(p.values))
        lead = float(REGISTRY["lead_in"].default)
        assert proto.lead_in == lead
        tk = [lead + (k - 1) * proto.T_int for k in range(1, int(proto.n) + 1)]
        assert tk == proto.onsets()
        assert lead + (proto.n - 1) * proto.T_int + proto.tau_p + proto.T_rec == pytest.approx(proto.t_end)
        on = [(s.t0, s.t1) for s in build_segments(proto) if s.eps == 1.0]
        assert on == [(t, t + proto.tau_p) for t in tk]
        for t in tk:
            assert eps_at(proto, t) == 1.0 and eps_at(proto, t + proto.tau_p) == 0.0 and eps_at(proto, t - 1e-9) == 0.0
    for k in ("eps", "t_k", "t_end"):
        assert k in MT.INPUT_FUNCTION
    assert r"t_k \le t < t_k + \tau_p" in MT.INPUT_FUNCTION["eps"]


def test_protocol_rows_and_lead_in_are_the_documented_values():
    rows = {r["key"]: r for r in F.protocol_rows()}
    for p in eb.named_protocols():
        assert rows[p.key]["values"] == dict(p.values) and rows[p.key]["lead_in"] == float(REGISTRY["lead_in"].default)


def test_derived_constants_and_where_they_are_used():
    f = AR.foundations()["derived_constants"]
    rows = {r["name"]: r for r in F.derived_rows()}
    assert list(rows) == list(MT._DERIVED_CONSTANTS)
    for k, r in rows.items():
        assert r["value"] == f[k] == getattr(DV, k) and r["value"] == pytest.approx(REPRO["derived_constants"][k], rel=1e-12)
        assert r["used_in"] and r["formula"] == MT.CALIBRATION[k]
        for place in r["used_in"]:
            tex = MT.EQUATIONS[place] if not place.startswith("rel:") else MT.RELATIONS[place[4:]]
            assert k in MT.symbols_in(tex)


# ------------------------------------------------------------------------------ D: parameters
def test_all_80_parameters_are_grouped_once():
    groups = F.parameter_groups()
    flat = [p for g in groups for p in g["params"]]
    assert sorted(flat) == sorted(REGISTRY) and len(flat) == len(set(flat)) == 80
    assert [g["number"] for g in groups] == list(range(1, 9))


@pytest.mark.parametrize("param", list(REGISTRY))
def test_each_parameter_row_is_the_registry_and_its_role_is_right(param):
    r = F.parameter_row(param)
    spec = REGISTRY[param]
    assert r["default"] == spec.default and r["unit"] == MT.unit(spec.unit) and r["description"] == MT.description(param)   # registry text, display names applied (K_G)
    assert r["symbol"] == MT.inline(param) and r["hard_range"] == spec.hard_range
    assert r["switch"] == (param in AR.SWITCH_PARAMETERS)
    target = F.VIA_PROPERTY.get(param, param)
    written = {p for p, tex in F._tex_sources() if target in MT.symbols_in(tex)}
    if param in PROTOCOL_NAMES:
        assert r["role"] == ("protocol_eq" if written else "protocol")
    elif param in F.VIA_PROPERTY:
        assert r["role"] == "property" and written
    elif written:
        assert r["role"] == "equation"
    else:
        assert r["role"] == "calibration" and r["calibration"]
    shown = F.reference_text(param)
    if spec.default is None:
        assert "not set" in shown
    else:
        num = re.sub(r"\\times10\^\{(-?\d+)\}", r"e\1", shown.strip("$"))
        assert float(num) == pytest.approx(float(spec.default), rel=1e-3)


def test_parameter_roles_are_those_of_the_engine():
    counts = {k: sum(F.role(p) == k for p in REGISTRY) for k in F.ROLE_LABEL}
    assert counts == {"equation": 70, "property": 2, "calibration": 2, "protocol_eq": 1, "protocol": 5}
    assert {p for p in REGISTRY if F.role(p) == "calibration"} == {"f_conv", "N_base_ref"}
    assert {p for p in REGISTRY if F.role(p) == "protocol"} == {"tau_p", "T_int", "n", "T_rec", "lead_in"}
    for p in ("tau_p", "T_int", "n", "T_rec", "lead_in"):                     # in no equation: perturbing them leaves rhs unchanged
        assert not F.written_in(p)
    mp2 = replace_params(MP, inv_tau_W1=MP.inv_tau_W1 * 2)                   # rate parameters really enter E9
    _, base, pts = VF.sample_states()
    x, eps = pts[6]
    x = list(x)
    a, b = rhs(x, eps, 2.0, MP, DV, base.N1, base.N2), rhs(x, eps, 2.0, mp2, DV, base.N1, base.N2)
    assert a[STATE_NAMES.index("W1")] != b[STATE_NAMES.index("W1")]


# ------------------------------------------------------------------------------ E: initial conditions
def test_initial_conditions_are_the_engines_and_the_recorded_baseline():
    rows = F.initial_rows()
    assert [r["name"] for r in rows] == list(STATE_NAMES)
    x0 = CAL.baseline().x
    for r, v in zip(rows, x0):
        assert r["value"] == float(v) and r["equation"] == EQUATION_OF_STATE[r["name"]]
        assert r["origin"] == F.INITIAL_ORIGIN[r["name"]]
    for k, n in (("Mr0", "Mr"), ("Cy0", "Cy")):
        assert x0[STATE_NAMES.index(n)] == pytest.approx(REPRO["reference_baseline"][k], rel=1e-12)
    anchors = {n for n, o in F.INITIAL_ORIGIN.items() if o.startswith("imposed anchor")}
    for n in anchors:
        assert x0[STATE_NAMES.index(n)] == 1.0
    for n in ("Ca", "S"):
        assert x0[STATE_NAMES.index(n)] == 0.0
    d = rhs(list(x0), 0.0, 2.0, MP, DV, CAL.N1, CAL.N2)                       # the Reference rests at the initial state
    assert max(abs(v) for v in d) < 1e-12


# ------------------------------------------------------------------------------ G: numerics
def test_solver_settings_match_the_frozen_configuration_and_the_record():
    n = F.numerics()
    assert n["solver"]["method"] == ENG.cfg.solver.method == REPRO["solver"]["method"] == "Radau"
    assert n["solver"]["rtol"] == REPRO["solver"]["rtol"] == 1e-8 and n["solver"]["atol"] == REPRO["solver"]["atol"] == 1e-10
    assert n["config_hash"] == n["frozen_config_hash"] == REPRO["config_hash"]
    assert all(n["frozen_files"].values()) and len(n["reproducibility"]["runs"]) == 5
    for k, v in n["reproducibility"]["runs"].items():
        assert v == REPRO["runs"][k]


def test_convergence_facts_are_quoted_from_the_report():
    cv = F.convergence_facts()
    txt = F.CONVERGENCE_REPORT.read_text()
    assert f"stiffness ratio {cv['stiffness_ratio']}" in txt and cv["acceptance_rule"] in txt
    assert cv["frozen_cases"] == (6, 6) and cv["coarsest_rtol"] == 1e-4 and cv["reference_rtol"] == 1e-10
    assert cv["coarsest_rtol"] > F.numerics()["solver"]["rtol"]                # the frozen setting is tighter, as the page says


def test_typeset_constraints_are_exactly_the_engines():
    assert set(F.CONSTRAINTS_TEX) == {k for k, _ in AR.NUMERICAL_CONSTRAINTS}
    codes = lambda mp=MP, o=None: {v.code for v in check_params(mp, make_protocol(o)) if v.severity == "error"}  # noqa: E731
    assert "T_int" in codes(o={"T_int": 0.3}) and ("T_rec" in codes(o={"T_rec": 20.0}) or "T_rec_min" in codes(o={"T_rec": 20.0}))
    assert "K_A2A" in codes(replace_params(MP, K_A2A=MP.K_A1 * 0.5)) and "range" in codes(replace_params(MP, V_G=1e9))
    w, T_conf = ENG.cfg.analysis.w, ENG.cfg.analysis.T_conf
    assert codes(o={"T_int": 0.5 + w - 0.01, "tau_p": 0.5}) and not codes(o={"T_int": 0.5 + w, "tau_p": 0.5}) - {"range"}
    assert T_conf < 48.0 and "48" in F.CONSTRAINTS_TEX["T_rec"]


# ------------------------------------------------------------------------------ typesetting of every new formula
def test_new_mathematics_is_well_formed_and_uses_supported_commands():
    texts = list(MT.CALIBRATION.values()) + list(MT.CALIBRATION_ANCHORS.values()) + list(MT.INPUT_FUNCTION.values()) + [MT.MR0_CONDITION]
    texts += [m for v in F.CONSTRAINTS_TEX.values() for m in re.findall(r"\$([^$]+)\$", v)]
    texts += [m for v in F.INITIAL_ORIGIN.values() for m in re.findall(r"\$([^$]+)\$", v)]
    texts += [m for v in F.DERIVED_ROLE.values() for m in re.findall(r"\$([^$]+)\$", v)]
    for t in texts:
        for cmd in re.findall(r"\\([A-Za-z]+)", t):
            assert cmd in KATEX_OK, (cmd, t[:60])                                  # the app-wide KaTeX whitelist
        assert t.count("{") == t.count("}") and t.count(r"\begin") == t.count(r"\end"), t[:60]
    for t in list(MT.CALIBRATION.values()) + list(MT.CALIBRATION_ANCHORS.values()) + [MT.INPUT_FUNCTION["t_k"], MT.INPUT_FUNCTION["t_end"]]:
        for s in MT.symbols_in(t):
            assert s in REGISTRY or s in STATE_NAMES or s in MT._DERIVED_CONSTANTS or s in MT._ANCHOR_NAMES or s in AR.ALGEBRAIC_NAMES \
                or s in ("K_7", "K_A2A_m_eff"), (s, t)


# ------------------------------------------------------------------------------ the page
def _page():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=300).run()
    at.switch_page("views/architecture.py").run()
    return at


def _section_e(at):
    out, on = [], False
    for m in at.markdown:
        if 'id="section-e"' in m.value:
            on = True
        if on and not m.value.lstrip().startswith("<style>"):
            out.append(m.value)
    return out


def test_section_e_shows_every_equation_relation_formula_and_parameter():
    at = _page()
    assert not at.exception, at.exception
    md = " ".join(_section_e(at))
    for i in range(1, 13):
        assert f"$$ {MT.full_equation(f'E{i}')} $$" in md, i
    for a in AR.ALGEBRAIC_NAMES:
        assert f"$$ {MT.full_relation(a)} $$" in md, a
    for tex in list(MT.CALIBRATION.values()) + list(MT.CALIBRATION_ANCHORS.values()) + list(MT.INPUT_FUNCTION.values()) + [MT.MR0_CONDITION, MT.POSITIVE_PART]:
        assert tex in md, tex[:40]
    tables = " ".join(m for m in _section_e(at) if m.startswith("| Parameter |"))
    for p in REGISTRY:
        assert f"{REGISTRY[p].description} {MT.inline(p)}".replace("->", "\u2192") in tables.replace("\u2060", "") or \
            MT.inline(p) in tables, p
    from app.core import mechanisms as X
    init = next(m for m in _section_e(at) if m.startswith("| State | Equation | Initial value |"))
    for r in F.initial_rows():
        assert f"${X.number_tex(r['value'])}$" in init, r["name"]
    labels = [e.label for e in at.expander]
    for t, _ in FS.SUBSECTIONS:
        assert t in labels
    assert "E \u00b7 Mathematical foundations" in md and "Established biological knowledge: **none**" in md


def test_every_subsection_is_collapsed_by_default():
    at = _page()
    for t, _ in FS.SUBSECTIONS:
        ex = next(e for e in at.expander if e.label == t)
        assert ex.proto.expanded is False


def test_section_e_separates_consistency_from_validation_and_leaks_nothing():
    at = _page()
    md = " ".join(_section_e(at)) + " ".join(i.value for i in at.info) + " ".join(c.value for c in at.caption)
    assert FS.NOT_VALIDATION in md and "Biological validity is not." in md and "Mathematical consistency is shown" in md
    assert "not supported as measurements by the evidence registry" in md and AR.MEDIATION_NOTE in md
    for v in _section_e(at):
        plain = re.sub(r"<[^>]+>", " ", re.sub(r"\$\$.+?\$\$|\$.+?\$", " ", v, flags=re.S))
        assert "`" not in v and "\\" not in plain, plain[:120]
        assert not re.search(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", plain), plain[:120]
        assert not re.search(r"\bE\d{1,2}:[a-z_A-Z]+\b", v)
        for word in ("T_conf", "Gamma stays", "tau_p", "d_tilde", "c_hat"):
            assert word not in plain, word


def test_term_table_selector_covers_all_twelve_equations():
    at = _page()
    for i in range(1, 13):
        at.selectbox(key="sec_e_eq").set_value(f"E{i}").run()
        assert not at.exception, i
        table = next(m.value for m in at.markdown if m.value.startswith("| Term | Contribution | Effect |"))
        rows = [r for r in table.splitlines()[2:] if r.startswith("|")]
        assert len(rows) == len(ET.terms_of(f"E{i}"))
        for t in ET.terms_of(f"E{i}"):
            assert f"${t.latex}$" in table


def test_sections_a_to_d_are_still_in_place_and_e_comes_last():
    md = " ".join(m.value for m in _page().markdown)
    pos = [md.index(a) for a in ('id="section-a"', "B \u00b7 Mechanisms", 'id="section-c"', 'id="section-d"', 'id="section-e"')]
    assert pos == sorted(pos)


def test_open_expander_header_follows_the_theme_in_both_modes():
    """Streamlit paints an open expander's header with a fixed dark colour; in Light mode that hid the header text (found in the
    Section E screenshots, present on every page). The theme must override it with the panel colour."""
    from app.ui import theme as T
    for m in ("light", "dark"):
        css = T.build_css(m)
        assert 'details[open] > summary { background: var(--na-panel); }' in css
        assert f"--na-panel: {T.PALETTES[m]['PANEL']};" in css

"""Mathematical notation: every symbol/equation shown to a user is typeset, and the typeset equations ARE the engine's.

1. The KaTeX source of E1-E12 and of every algebraic relation is converted back to arithmetic and evaluated against the
   frozen engine (`equations.rhs`, `algebra.algebraics`) at several states, with and without the contested switches.
2. No page shows raw LaTeX, `dX/dt`, snake_case identifiers or ASCII operators outside typeset math (AppTest scan).
3. Every `$...$` expression is well formed and uses only commands KaTeX supports; `[[tokens]]` all name real symbols.
4. Plotly figures (which cannot run KaTeX) get rich text (italic, subscripts, Greek), never `$...$` or underscores.
Real-browser rendering is checked by `app/tools/check_math_browser.py` (KaTeX parse errors fail it)."""
import re
import sys
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core import engine_bridge as eb  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from neuroadapt_model.algebra import Algebraics, algebraics, pos, sigmoid  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402
APP = str(ROOT / "app" / "streamlit_app.py")


from tests.latex_eval import context as _context, evaluate, sample_points, variants as _variants  # noqa: E402
def _states():
    return sample_points()

@pytest.mark.parametrize("variant", ["frozen", "switches on"])
def test_every_typeset_equation_E1_to_E12_equals_the_engines_right_hand_side(variant):
    eng, base, pts = _states()
    mp = dict(_variants(eng))[variant]
    for x, eps in pts:
        x = list(x)
        want = rhs(x, eps, 2.0, mp, eng.cal.derived, base.N1, base.N2)
        _, ctx = _context(mp, eng.cal.derived, x, eps, 2.0, base.N1, base.N2)
        local = dict(ctx)
        for eq, helpers in MT.EQUATION_HELPERS.items():               # J_ect (used by E4, E5) and H_D (E8)
            for hname, helper in helpers.items():
                local[hname] = evaluate(helper, local)
        for i, name in enumerate(STATE_NAMES):
            main = MT.EQUATIONS[EQUATION_OF_STATE[name]]
            got = evaluate(main, local)
            assert got == pytest.approx(want[i], rel=1e-9, abs=1e-12), (EQUATION_OF_STATE[name], variant, got, want[i])


@pytest.mark.parametrize("variant", ["frozen", "switches on"])
def test_every_typeset_algebraic_relation_equals_the_engine(variant):
    eng, base, pts = _states()
    mp = dict(_variants(eng))[variant]
    for x, eps in pts:
        a, ctx = _context(mp, eng.cal.derived, list(x), eps, 2.0, base.N1, base.N2)
        for key, tex in MT.RELATIONS.items():
            local = dict(ctx)
            for hname, helper in MT.RELATION_HELPERS.get(key, {}).items():   # x7 carries K_7 = r7 K_12
                local[hname] = evaluate(helper, local)
            assert evaluate(tex, local) == pytest.approx(getattr(a, key), rel=1e-9, abs=1e-12), (key, variant)


def test_all_twelve_states_and_every_catalogued_variable_have_a_typeset_definition():
    assert set(MT.EQUATIONS) == {f"E{i}" for i in range(1, 13)}
    from app.core.variables import VARS
    for v in VARS:
        assert v.latex, v.name
    from app.core.param_guide import DERIVED
    for d in DERIVED.values():
        assert d.latex == MT.RELATIONS[d.symbol]


# ------------------------------------------------------------------------------ notation rules
def test_symbol_notation_examples():
    expect = {"tau_p": r"\tau_p", "tau_Ca": r"\tau_{\mathrm{Ca}}", "phi_Ca": r"\varphi_{\mathrm{Ca}}", "V_G": "V_G", "W1": "W_1",
              "r7": "r_7", "K_12": "K_{12}", "k_X7": r"k_{\mathrm{X7}}", "Nbar": r"\bar{N}", "S_hat": r"\hat{S}", "W_max": r"W_{\max}",
              "eps_A1": r"\varepsilon_{\mathrm{A1}}", "M": r"M_{\mathrm{bias}}", "Ca": r"\mathrm{Ca}", "Gamma": r"\Gamma"}
    for name, tex in expect.items():
        assert MT.latex_of(name) == tex, name
    assert MT.html("tau_Ca") == "<i>τ</i><sub>Ca</sub>" and MT.html("Ca") == "Ca"
    assert MT.html("tau_p") == "pD"   # display name (app/core/display_names.py); latex_of above keeps the original


def test_render_is_idempotent_and_leaves_math_code_and_html_alone():
    src = "raising [[Nu]] and K_G, V_G -> x7; $a_N = 0$ and `tau_p` <span class=\"na-ref\">W1</span> A stays A"
    once = MT.render(src)
    assert MT.render(once) == once
    assert MT.inline("K_G") in once and MT.inline("V_G") in once and "$\\rightarrow$" in once and "`tau_p`" in once and "$a_N = 0$" in once
    assert "[[" not in once and "<span class=\"na-ref\">$W_1$</span>" in once and "A stays A" in once


def test_units_and_condition_labels_are_typeset():
    assert MT.unit("1/h") == r"$\mathrm{h}^{-1}$" and MT.unit("-") == "dimensionless" and MT.unit(None) == "dimensionless"
    rec = {"condition": "Hypothetical altered condition (not clinically calibrated): M_bias=+0.25, V_G=42", "M_bias": 0.25,
           "model_overrides": {"V_G": 42.0}}
    assert MT.condition_label(rec) == r"Hypothetical altered condition (not clinically calibrated): $M_{\mathrm{bias}} = +0.25$, $\mathrm{mxG} = 42$"


def test_display_aligns_multi_line_equations():
    d = MT.display(MT.EQUATIONS["E5"], MT.EQUATIONS["E7"])
    assert d.startswith("$$\\begin{aligned}") and d.endswith("\\end{aligned}$$") and d.count("&=") == 2 and r"\\" in d


# ------------------------------------------------------------------------------ well-formedness of the KaTeX source
KATEX_OK = {"frac", "dfrac", "tfrac", "mathrm", "operatorname", "hat", "bar", "tilde", "big", "Big", "left", "right", "quad", "qquad",
            "cdot", "times", "le", "ge", "rightarrow", "max", "min", "begin", "end", "displaystyle", "text", "lvert", "rvert",
            "ldots", "cdots", "approx", "pm", "partial", "Delta", "Gamma", "alpha", "beta", "gamma", "delta", "epsilon",
            "varepsilon", "zeta", "eta", "theta", "iota", "kappa", "lambda", "mu", "nu", "xi", "rho", "sigma", "tau", "varphi",
            "phi", "psi", "omega", "bigl", "bigr", "sum", "int", "infty", "sim", "ll", "gg", "neq", "to", "mathbf", "mathit",
            "ln", "cases"}   # Section E: the logit in the theta calibration and the piecewise input function (both standard KaTeX)


def _check_tex(tex: str, where: str):
    assert tex.count("{") == tex.count("}"), (where, tex)
    assert tex.count(r"\begin") == tex.count(r"\end"), (where, tex)
    for cmd in re.findall(r"\\([A-Za-z]+)", tex):
        assert cmd in KATEX_OK, (where, cmd, tex)


def test_authored_latex_is_well_formed():
    for k, v in {**MT.EQUATIONS, **MT.RELATIONS, "pos": MT.POSITIVE_PART}.items():
        _check_tex(v, k)
    for name in list(REGISTRY) + list(STATE_NAMES) + list(Algebraics._fields):
        _check_tex(MT.latex_of(name), name)


def test_every_bracket_token_in_the_source_names_a_real_symbol():
    bad = []
    for f in list((ROOT / "app").rglob("*.py")):
        if f.name == "mathtext.py":
            continue
        for tok in re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", f.read_text()):
            if tok in ("symbol", "name"):                        # the notation is described in two docstrings
                continue
            if not MT.known(tok):
                bad.append((f.name, tok))
    assert not bad, bad


# ------------------------------------------------------------------------------ what the pages actually show
SKIP_KEYS = {"id", "formId", "elementId", "key", "type", "url", "icon", "spec", "format", "default", "dataFrameId", "justify",
             "align", "clickMode"}
STRIP = re.compile(r"\$\$.+?\$\$|\$.+?\$|`[^`]*`|<style.*?</style>|<pre class=\"na-code\">.*?</pre>|</?[A-Za-z][^>]*>|https?://\S+", re.S)
ALLOW = {"Experiment_A_secondary", "Experiment_A", "Experiment_B", "Reference_five_pulse_persistent_state", "recalled_unverified",
         "literature_review"}  # record / file names, not mathematics
BARE = {n for n in list(REGISTRY) + list(STATE_NAMES) + list(Algebraics._fields)
        if len(n) > 1 and ("_" in n or re.search(r"[A-Za-z]\d+$", n) or n in ("Ca", "Nu", "Ad", "Mr", "Cy", "Mp"))}
RAW_CHECKS = [("snake_case identifier", re.compile(r"\b[A-Za-z]+_[A-Za-z0-9_]+\b")), ("LaTeX command", re.compile(r"\\[A-Za-z]{2,}")),
              ("dX/dt", re.compile(r"\bd[A-Za-z0-9]{1,3}/dt\b")), ("caret power", re.compile(r"[A-Za-z0-9)]\^")),
              ("ASCII operator", re.compile(r"->|<=|>=|=>"))]


def _leaves(obj, out, key=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in SKIP_KEYS:
                _leaves(v, out, k)
    elif isinstance(obj, list):
        for v in obj:
            _leaves(v, out, key)
    elif isinstance(obj, str) and obj.strip():
        out.append(obj)


def page_texts(at):
    from google.protobuf.json_format import MessageToDict
    out = []

    def walk(block):
        for el in block.children.values():
            if getattr(el, "children", None):
                walk(el)
            proto = getattr(el, "proto", None)
            if proto is not None and getattr(el, "type", "") not in ("plotly_chart", "iframe", "component_instance"):
                _leaves(MessageToDict(proto), out)
    walk(at.main)
    walk(at.sidebar)
    return out


def raw_math(texts):
    found = set()
    for s in texts:
        plain = STRIP.sub(" ", s)
        for kind, rx in RAW_CHECKS:
            found |= {(kind, m.group(0)) for m in rx.finditer(plain) if m.group(0) not in ALLOW}
        found |= {("bare symbol", m.group(1)) for m in re.finditer(r"(?<![\w$\\])([A-Za-z0-9_]+)(?![\w$])", plain)
                  if m.group(1) in BARE and m.group(1) not in ALLOW}
    return found


def _app(page=None):
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=240).run()
    if page:
        at.switch_page(page).run()
    assert not at.exception, (page, at.exception)
    return at


PAGES = ["views/home.py", "views/tutorial.py", "views/user_guide.py", "views/explore.py", "views/concepts.py",
         "views/modules.py", "views/experiment.py", "views/visualize.py", "views/model_notes.py",
         "views/architecture.py", "views/five_brain_profiles.py"]


@pytest.mark.parametrize("page", PAGES)
def test_no_page_shows_unformatted_mathematics(page):
    at = _app(None if page.endswith("home.py") else page)
    texts = page_texts(at)
    assert raw_math(texts) == set(), page
    for s in texts:                                             # every typeset expression is well formed
        for m in re.finditer(r"\$\$(.+?)\$\$|\$(.+?)\$", s, re.S):
            _check_tex(m.group(1) or m.group(2), page)


def test_tutorial_sections_explore_run_and_module_pages_are_clean():
    # The redesigned Tutorial is a single step-by-step walkthrough (no section radio).
    at = _app("views/tutorial.py")
    assert not at.exception
    assert raw_math(page_texts(at)) == set()
    at = _app("views/explore.py")
    at.sidebar.radio[0].set_value("Hypothetical altered condition").run()
    [b for b in at.button if b.label == "G2"][0].click().run()
    [b for b in at.button if "Run simulation" in b.label][0].click().run()
    assert not at.exception and raw_math(page_texts(at)) == set()
    at = _app("views/modules.py")
    for key in at.session_state["mod_pick"] and ["Dopamine-related input", "Repeated input", "Astrocytic glutamate uptake",
                                                  "Astrocytic calcium response", "Purinergic signaling", "Microglial state",
                                                  "Synaptic plasticity", "Stress & repair reserve"]:
        at.session_state["mod_pick"] = key
        at.run()
        assert not at.exception, key
        assert raw_math(page_texts(at)) == set(), key


def test_light_and_dark_modes_render_the_same_typeset_text():
    dark = _app("views/modules.py")
    t = dark.sidebar.segmented_control[0]
    t.set_value(t.options[1]).run()
    assert not dark.exception
    assert raw_math(page_texts(dark)) == set()


# ------------------------------------------------------------------------------ Plotly rich text
def test_figures_use_rich_text_not_latex_or_underscores():
    from app.ui import plots as P
    ref = eb.run(eb.RunRequest.from_named("A-secondary"))
    alt = eb.run(eb.RunRequest.from_named("A-secondary", overrides=(("V_G", 42.0),)))
    figs = [P.group_figure(alt, ["N1", "W1", "Ca", "G"], reference=ref)[0],
            P.group_figure(alt, ["N1", "W1"], reference=ref, mode="difference")[0], P.recovery_figure(alt, reference=ref)[0]]
    for fig in figs:
        strings = [a.text for a in fig.layout.annotations]
        for ax in [v for k, v in fig.layout.to_plotly_json().items() if k.startswith(("xaxis", "yaxis"))]:
            title = ax.get("title", {}).get("text")
            if title:
                strings.append(title)
        strings += [d.hovertemplate for d in fig.data if d.hovertemplate]
        for s in strings:
            assert "$" not in s and "\\" not in s, s
            assert not re.search(r"\b[A-Za-z]+_[A-Za-z0-9]+\b", s), s
    titles = " ".join(a.text for a in figs[0].layout.annotations)
    assert "<i>N</i><sub>1</sub>" in titles and "<i>W</i><sub>1</sub>" in titles and "Ca" in titles
    ytitles = " ".join(ax.get("title", {}).get("text", "") for k, ax in figs[2].layout.to_plotly_json().items() if k.startswith("yaxis"))
    assert "<i>s</i><sub><i>x</i></sub>" in ytitles and "<sub>base</sub>" in ytitles


def test_parameter_guide_equation_fragments_are_exact_pieces_of_the_verified_equations():
    """Every `$...$` in a guide's `equation` text is a literal piece of a numerically verified equation, term, helper or
    relation (or a single symbol), so a fragment cannot disagree with the engine."""
    from app.core import equation_terms as ET
    from app.core.param_guide import GUIDE
    norm = lambda t: t.replace("\u2060", "").replace(r"\dfrac", r"\frac").replace(r"\displaystyle ", "").strip()  # noqa: E731
    pool = [t.latex for t in ET.TERMS.values()] + list(MT.EQUATIONS.values()) + list(MT.RELATIONS.values())
    pool += [h for d in MT.EQUATION_HELPERS.values() for h in d.values()] + [h for d in MT.RELATION_HELPERS.values() for h in d.values()]
    pool = [norm(p) for p in pool]
    symbols = {norm(k) for k in MT.inventory()} | {r"\varepsilon(t)"}
    bad, checked = [], 0
    for name, g in GUIDE.items():
        for span in re.findall(r"\$(.+?)\$", g.equation):
            span = norm(span)
            checked += 1
            if span not in symbols and not any(span in p for p in pool):
                bad.append((name, span))
    assert checked >= 25 and not bad, bad


def test_prose_conversion_heuristic_has_no_false_positives_and_keeps_code_and_math():
    """`render()` types bare identifiers that are real model symbols; ordinary words, single capital letters used as English,
    unknown snake_case words, code spans and existing math must be left exactly as written."""
    strip = lambda s: s.replace("\u2060", "")  # noqa: E731
    untouched = ["The model uses a pulse of A, then S and R and D decay; we set M to 1 (see Fig. 2).",
                 "A-type receptors; use `k_E` and $k_E$ as is", "Set n to 3. high_value and snake_case_word stay.",
                 "Plain sentence, with E4 and E12 equation numbers."]
    for t in untouched:
        assert strip(MT.render(t, block=False)) == t, t
    got = strip(MT.render("Raising k_E and V_G lowers Nu, W1 and tau_p; rho_A = 0.", block=False))
    assert got == r"Raising $k_E$ and $\mathrm{mxG}$ lowers $\mathrm{Nu}$, $W_1$ and $\mathrm{pD}$; $\rho_A$ = 0."   # display names
    for t in untouched + [got]:
        assert MT.render(MT.render(t, block=False), block=False) == MT.render(t, block=False)


def test_upright_symbols_in_chart_labels_are_not_repeated():
    """`Microglial reactivity Mr (Mr)` was shown in chart titles: for an upright symbol the rich text equals the name, so the
    'already substituted?' check misfired. Every label now names its symbol exactly once, in KaTeX and in Plotly rich text."""
    from app.core.variables import VARS
    for v in VARS:
        for lab in (v.math_label, v.html_label):
            assert lab.count("(") == v.label.count("("), (v.name, lab)
    from app.core.variables import BY_NAME
    assert BY_NAME["Mr"].html_label == "Microglial reactivity Mr" and BY_NAME["Cy"].html_label == "Cytokine state Cy"
    assert BY_NAME["W1"].html_label == "D1-type synaptic strength <i>W</i><sub>1</sub>"


def test_small_numbers_in_tables_are_typeset_not_plain_e_notation():
    """`4.938e-06` reads as a subtraction; the table helper typesets it as 4.938 x 10^-6, like every other number in the app."""
    from app.ui import theme as T
    assert T._md_cell(4.938247e-06, "{:.4g}") == ("$4.938\\times10^{-6}$", True)
    assert T._md_cell(-3.1e-07, "{:.4g}")[0] == "$-3.1\\times10^{-7}$" and T._md_cell(0.25, "{:.4g}") == ("0.25", True)
    for v in (1e-12, 6.709e-16, 1.2e9):
        cell = T._md_cell(v, "{:.4g}")[0]
        assert "e-" not in cell and "e+" not in cell and cell.startswith("$")
        _check_tex(cell.strip("$"), "table cell")


def test_chart_axes_use_power_notation_like_the_rest_of_the_app():
    from app.ui import theme as T
    for m in ("light", "dark"):
        lay = T._template(m).layout
        assert lay.xaxis.exponentformat == lay.yaxis.exponentformat == "power"      # 10^-8, never "1e-08" or SI prefixes


def test_circuit_labels_keep_receptor_names_plain_and_symbols_subscripted():
    html = (ROOT / "app" / "components" / "circuit" / "index.html").read_text()
    assert "D<sub>1</sub>" not in html and "A<sub>1</sub>" not in html and 'sub("D1")' not in html
    assert "D1-type population / synapse <i>W</i><sub>1</sub>" in html and "<i>a</i><sub>1</sub>" in html
    assert 'sub("N1")' in html and 'sub("W1")' in html and 'sub("a1")' in html
    assert "ρ<sub><i>A</i></sub>" in html and "rho_A" not in html

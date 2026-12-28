"""Display names (app/core/display_names.py) are presentation only.

Checks: every alias maps to the intended engine identifier and that identifier exists; adjustability and frozen status are
unchanged; interface labels use the alias while equations, formulas, the symbol inventory, run records, exports and the
circuit payload keep the canonical identifiers; and a simulation still reproduces its recorded trajectory hashes.
"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import display_names as DN  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import param_guide as PG  # noqa: E402
from app.core import variables as V  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.scenarios import PRESETS  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

EXPECTED = {"V_G": "mxG", "K_G": "Gu_hS", "G": "exG", "k_G": "GL", "tau_p": "pD", "T_int": "p_int"}
EXPECTED_TEX = {"V_G": r"\mathrm{mxG}", "K_G": r"\mathrm{Gu}_{\mathrm{hS}}", "G": r"\mathrm{exG}", "k_G": r"\mathrm{GL}",
                "tau_p": r"\mathrm{pD}", "T_int": r"p_{\mathrm{int}}"}
ORIGINAL_TEX = {"V_G": "V_G", "K_G": "K_G", "G": "G", "k_G": "k_G", "tau_p": r"\tau_p", "T_int": r"T_{\mathrm{int}}"}


# ------------------------------------------------------------------------------ the mapping itself
def test_aliases_map_to_exactly_the_requested_engine_identifiers():
    assert {a.canonical: a.alias for a in DN.ALIASES} == EXPECTED
    assert {a.canonical: a.tex for a in DN.ALIASES} == EXPECTED_TEX
    for canonical, alias in EXPECTED.items():
        assert DN.alias_of(canonical) == alias and DN.canonical_of(alias) == canonical
    assert len(DN.BY_ALIAS) == len(DN.BY_CANONICAL) == 6          # one-to-one


def test_every_aliased_identifier_exists_in_the_engine():
    for name in EXPECTED:
        assert name in REGISTRY or name in STATE_NAMES, name
    assert "G" in STATE_NAMES and "KgG" not in REGISTRY             # GL is k_G (decision of the project author), not "KgG"
    assert REGISTRY["k_G"].description == "Other (diffusional) glutamate loss"


def test_aliases_do_not_collide_with_existing_symbols():
    known = set(REGISTRY) | set(STATE_NAMES) | set(MT.inventory().values())
    for alias in EXPECTED.values():
        assert alias not in known, alias


def test_adjustability_and_frozen_status_are_unchanged():
    assert {"V_G", "K_G"} <= set(eb.ADJUSTABLE_MODEL_PARAMS)
    assert {"tau_p", "T_int"} <= set(eb.PROTOCOL_KEYS)
    assert "k_G" not in eb.ADJUSTABLE_MODEL_PARAMS and "k_G" not in eb.PROTOCOL_KEYS and "k_G" not in PG.GUIDE
    assert len(eb.ADJUSTABLE_MODEL_PARAMS) == 16 and len(eb.PROTOCOL_KEYS) == 5
    assert DN.BY_CANONICAL["k_G"].kind.startswith("model parameter (frozen")


# ------------------------------------------------------------------------------ labels use the alias
def test_interface_labels_use_the_display_name():
    for name, tex in EXPECTED_TEX.items():
        assert MT.inline(name) == f"${tex}$" and MT.label_tex(name) == tex
    assert MT.html("V_G") == "mxG" and MT.html("K_G") == "Gu<sub>hS</sub>" and MT.html("T_int") == "<i>p</i><sub>int</sub>"
    assert V.BY_NAME["G"].math_label == r"Extracellular glutamate $\mathrm{exG}$"
    assert V.BY_NAME["G"].html_label == "Extracellular glutamate exG"
    from app.ui import param_ui as PU
    assert r"$\mathrm{pD}$" in PU.slider_label("tau_p") and r"$p_{\mathrm{int}}$" in PU.slider_label("T_int")
    assert r"$\mathrm{mxG}$" in PU.slider_label("V_G") and r"$\mathrm{Gu}_{\mathrm{hS}}$" in PU.slider_label("K_G")
    assert r"$\mathrm{GL}$" in PG.display("k_G")


def test_tooltips_keep_the_original_symbol_and_separate_pd_from_dopamine():
    from app.ui import param_ui as PU
    for name in ("V_G", "K_G", "tau_p", "T_int"):
        tip = PU.tooltip(name)
        assert MT.inline(name) in tip and f"in the model equations this is ${ORIGINAL_TEX[name]}$" in tip, name
    tip = PU.tooltip("tau_p")
    assert "not the dopamine variable $D$" in tip
    assert MT.inline("D") == "$D$"                                    # D keeps its own name


def test_k_g_definition_uses_the_display_name_but_the_registry_is_unchanged():
    assert REGISTRY["K_G"].description == "Uptake half-saturation (relative to baseline G)"   # canonical, untouched
    assert MT.description("K_G") == "Uptake half-saturation (relative to baseline exG)"
    for name, spec in REGISTRY.items():                                  # no other description is reworded
        if name != "K_G":
            assert MT.description(name) == spec.description, name
    from app.ui import param_ui as PU
    assert any(r["Definition"] == "Uptake half-saturation (relative to baseline exG)" for r in PU.display_name_rows())
    assert "baseline exG" in PU._engine_definition("K_G")


def test_display_name_note_is_in_the_tooltip_and_not_repeated_under_the_slider():
    from app.ui import param_ui as PU
    src = (ROOT / "app" / "ui" / "param_ui.py").read_text()
    under = src[src.index("def under_slider"):src.index("def explanation")]
    assert "alias_reference" not in under
    for name in ("V_G", "K_G", "tau_p", "T_int"):
        assert PU.tooltip(name).count("in the model equations this is") == 1, name


def test_only_the_standalone_glutamate_state_is_renamed():
    for name, tex in {"s_G": "s_G", "D": "D", "U": "U", "G_peak": r"G_{\mathrm{peak}}"}.items():
        assert MT.inline(name) == f"${tex}$", name
    assert {"G1", "G2"} <= set(PRESETS)                              # preset names are untouched
    assert MT.render("preset G1 and G2 stay", block=False) == "preset G1 and G2 stay"


# ------------------------------------------------------------------------------ equations keep the original notation
def _all_formulas():
    out = dict(MT.EQUATIONS)
    for d in (MT.RELATIONS, MT.CALIBRATION, MT.CALIBRATION_ANCHORS, MT.INPUT_FUNCTION):
        out.update(d)
    for helpers in MT.EQUATION_HELPERS.values():
        out.update(helpers)
    return out


def test_equations_and_formulas_never_contain_a_display_name():
    pat = re.compile("|".join(re.escape(t) for t in EXPECTED_TEX.values()))
    for key, tex in _all_formulas().items():
        assert not pat.search(tex), key
    assert MT.EQUATIONS["E2"] == r"\frac{dG}{dt} = s_G\,r - \frac{V_G\,U\,G}{K_G + G} - k_G\,G"
    for name, tex in ORIGINAL_TEX.items():
        assert MT.latex_of(name) == tex and MT.original_inline(name) == f"${tex}$"
        assert MT.inventory()[tex] == name                           # LaTeX-to-engine lookup used by the numerical tests


def test_equation_terms_keep_the_original_notation():
    from app.core import equation_terms as ET
    pat = re.compile("|".join(re.escape(t) for t in EXPECTED_TEX.values()))
    for tid, term in ET.TERMS.items():
        assert not pat.search(term.latex), tid


def test_displayed_equation_is_verbatim_and_carries_a_reference_to_the_display_names():
    eq = "$$" + MT.EQUATIONS["E2"] + "$$"
    out = MT.render("Glutamate: " + eq)
    assert eq in out                                                  # the equation itself is unchanged
    for name in ("G", "V_G", "K_G", "k_G"):
        assert f"{MT.inline(name)} is ${ORIGINAL_TEX[name]}$" in out, name
    assert MT.render(out) == out                                      # idempotent: the note is added once
    assert MT.alias_note("$$" + MT.EQUATIONS["E1"] + "$$") == ""          # E1 has no aliased symbol: no note
    assert "na-alias-note" not in MT.render("$$" + MT.EQUATIONS["E1"] + "$$")


def test_parameter_guide_quotes_equations_in_original_notation():
    assert "$\\tau_p$" in PG.GUIDE["tau_p"].equation and "pD" not in PG.GUIDE["tau_p"].equation
    assert "mxG" not in PG.GUIDE["V_G"].equation and "V_G" in PG.GUIDE["V_G"].equation


# ------------------------------------------------------------------------------ data, exports and reproducibility
@pytest.fixture(scope="module")
def reference_run():
    d = json.loads((ROOT / "experiments" / "reproducibility_hashes.json").read_text())
    name = "Reference_single_input_n1_T168"
    rec = d["runs"][name]
    vals = {k: rec["protocol"][k] for k in ("n", "A", "T_int", "tau_p", "T_rec")}
    return rec, eb.run(eb.RunRequest(protocol=tuple(sorted(vals.items())), classify=False))


def test_simulation_still_reproduces_its_recorded_trajectory_hashes(reference_run):
    rec, r = reference_run
    assert r.record["trajectory_hash_exact"] == rec["hash_exact"]
    assert r.record["trajectory_hash_rounded"] == rec["hash_rounded"]


def test_run_records_and_series_keep_canonical_identifiers(reference_run):
    _, r = reference_run
    assert {"tau_p", "T_int"} <= set(r.record["protocol"]) and "G" in r.series
    text = json.dumps(r.record)
    for alias in EXPECTED.values():
        assert not re.search(rf'"{re.escape(alias)}"', text), alias
        assert alias not in r.series


def test_overrides_are_keyed_by_canonical_identifiers():
    from app.core import controls as C
    req = C.request_from_values({"n": 1, "A": 1.0, "tau_p": 0.5, "T_int": 24.0, "T_rec": 168.0}, {"V_G": 42.0, "K_G": 0.9},
                                0.0, altered=True)
    assert dict(req.overrides) == {"V_G": 42.0, "K_G": 0.9} and {"tau_p", "T_int"} <= dict(req.protocol).keys()
    with pytest.raises(KeyError):                                        # a display name is not a control
        C.request_from_values({"pD": 0.5}, {}, 0.0, altered=False)


def test_experiment_export_columns_are_canonical():
    from app.ui.plots import RECOVERY_VARS
    src = (ROOT / "app" / "views" / "experiment.py").read_text()
    assert 'for v in RECOVERY_VARS + ("N1", "N2"):' in src and "d[v] = r.series[v]" in src   # columns = engine names
    assert "G" in RECOVERY_VARS and not set(EXPECTED.values()) & set(RECOVERY_VARS)


def test_circuit_payload_keeps_identifiers_and_names_travel_separately():
    from app.ui import circuit_view as CV
    args = CV.component_args({"hash": "x"}, 0, False, 350, None)
    assert args["labels"]["G"] == "exG" and args["payload"] == {"hash": "x"}
    html = (ROOT / "app" / "components" / "circuit" / "index.html").read_text()
    assert '(LBL.G || "G")' in html and "exG" not in html                # the mapping lives only in Python


def test_tutorial_dictionary_renders_the_reference_and_the_reworded_k_g_definition():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=180).run()
    at.switch_page("views/tutorial.py").run()
    [r for r in at.radio if "D · Parameter dictionary" in list(r.options)][0].set_value("D · Parameter dictionary").run()
    assert not at.exception, at.exception
    md = "\n".join(m.value for m in at.markdown)
    assert "Display names and equation symbols" in "\n".join(s.value for s in at.subheader)
    assert "baseline exG" in md and "baseline G)" not in md and "registry, with display names" in md

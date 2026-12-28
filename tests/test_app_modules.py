"""Tests for the Model Modules page logic and the parameter-label system (labels checked against engine definitions)."""
import re
import sys
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core import controls as C  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from app.core import modules as M  # noqa: E402
from app.core import param_guide as PG  # noqa: E402
from app.ui import plots as P  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
SRC = ROOT / "src" / "neuroadapt_model"
ENGINE_TEXT = "".join((SRC / f).read_text() for f in ("equations.py", "algebra.py", "params.py"))  # params.py derives K_7 = r7*K_12
def _compare(key, direction="increase", ratio=1.5, proto="A-secondary", only=None):
    mod = M.BY_KEY[key]
    ch = M.planned_changes(mod, proto, direction, ratio, only=only)
    ref_req, mod_req = M.build_requests(mod, proto, ch)
    ref, alt = eb.run(ref_req), eb.run(mod_req)
    assert ref.ok and alt.ok, (ref.errors, alt.errors)
    vr, orow = M.variable_differences(ref, alt), M.outcome_differences(ref, alt)
    return mod, ref, alt, vr, orow, M.verdict(mod, vr, orow)
def test_every_control_belongs_to_exactly_one_module():
    seen = [p for m in M.MODULES for p in m.params]
    assert sorted(seen) == sorted(C.BY_PARAM) and len(seen) == len(set(seen))
def test_noise_threshold_matches_plot_rule():
    assert M.NOISE_ABS is P.NOISE_ABS  # one definition, imported by plots
def test_calcium_module_is_observational_and_only_changes_ca():
    for direction in ("increase", "decrease"):
        mod, ref, alt, vr, orow, v = _compare("Astrocytic calcium response", direction)
        assert v["changed"] == ["Ca"]
        assert v["outcomes_changed"] == []
        assert not v["downstream_changed"]
    assert REGISTRY["rho_A"].default == 0.0  # the documented reason
@pytest.mark.parametrize("key", ["Astrocytic glutamate uptake", "Purinergic signaling", "Microglial state",
                                 "Synaptic plasticity"])
def test_parameter_modules_change_the_simulation_downstream(key):
    mod, ref, alt, vr, orow, v = _compare(key)
    assert v["changed"] and v["downstream_changed"], key
    assert M.BY_KEY[key].status == "parameters"
@pytest.mark.parametrize("key", ["Dopamine-related input", "Repeated input"])
def test_protocol_modules_change_the_simulation(key):
    mod, ref, alt, vr, orow, v = _compare(key)
    assert v["changed"], key
def test_T_rec_changes_only_the_horizon():
    mod, ref, alt, vr, orow, v = _compare("Repeated input", only=("T_rec",))
    n = ref.series["t"].size
    t_ref, t_alt = ref.series["t"], alt.series["t"]
    assert t_alt[-1] > t_ref[-1]
    for name in ("S", "G", "W1"):  # shared part of the trajectory is unchanged
        np.testing.assert_allclose(alt.series[name][:n], ref.series[name], rtol=0, atol=1e-6)
def test_plasticity_and_stress_status_labels_are_honest():
    assert M.BY_KEY["Stress & repair reserve"].status == "always_on" and not M.BY_KEY["Stress & repair reserve"].params
    assert M.BY_KEY["Astrocytic calcium response"].status == "observational"
def test_planned_changes_stay_in_range_and_round_integers():
    for m in M.MODULES:
        for d in ("increase", "decrease"):
            for ch in M.planned_changes(m, "A-secondary", d, 2.0):
                lo, hi = C.BY_PARAM[ch.param].bounds
                assert lo <= ch.modified <= hi
                if C.BY_PARAM[ch.param].is_int:
                    assert ch.modified == int(ch.modified)
# --------------------------------------------------------------------------- labels vs engine definitions
def test_no_generic_p_identifiers_as_parameter_names_or_pulse_labels():
    for g in PG.GUIDE.values():
        assert not re.fullmatch(r"P\d+", g.name)
    assert P.pulse_label(1, 4) == "Pulse 1" and P.pulse_label(3, 14) == "#3"
def test_every_guide_symbol_is_defined_in_the_engine():
    for p, g in PG.GUIDE.items():
        assert p in REGISTRY
        if g.kind == "model":
            assert re.search(rf"\b{re.escape(p)}\b", ENGINE_TEXT), p  # the symbol is actually read by equations/algebra
def test_derived_quantities_match_algebra_source():
    for sym, d in PG.DERIVED.items():
        rhs = d.formula.split("=", 1)[1].strip().replace("·", " * ").replace("(1 − s_DA)", "(1.0 - s_DA)")
        line = [l for l in (SRC / "algebra.py").read_text().splitlines() if l.strip().startswith(f"{sym} = ")][0]
        for tok in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", rhs):
            assert tok in line, (sym, tok, line)
def test_display_label_uses_scientific_name_then_symbol():
    plain = lambda s: s.replace("\u2060", "")   # U+2060 (word joiner) only keeps the parentheses attached to the formula  # noqa: E731
    assert plain(PG.display("V_G")) == r"Astrocytic glutamate uptake capacity ($\mathrm{mxG}$)"   # display name of V_G
    assert plain(PG.display("K_S")).endswith("($K_S$)") and "constant" in PG.display("K_S").lower()
def test_fixed_parameter_table_leads_with_the_registry_name():
    rows = C.fixed_parameters({})
    assert all(r["parameter"] == MT.description(r["symbol"]) for r in rows)   # registry text, display names applied (K_G only)
    assert all(r["parameter"] == REGISTRY[r["symbol"]].description for r in rows if r["symbol"] != "K_G")
def test_frozen_files_and_config_hash_unchanged():
    assert all(eb.frozen_status().values())
def test_modules_page_renders_and_shows_calcium_verdict():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=240).run()
    at.switch_page("views/modules.py").run()
    assert not at.exception and not at.error
    at.session_state["mod_pick"] = "Astrocytic calcium response"
    at.run()
    assert not at.exception, at.exception
    assert any("No variable and no outcome" in (s.value or "") for s in at.success) or \
        any("Only this module's own variables changed" in (m.value or "") for m in at.markdown)

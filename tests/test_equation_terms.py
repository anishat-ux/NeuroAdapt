"""Equation-term registry (`app/core/equation_terms.py`): every one of the engine's `rhs_terms` has exactly one typeset,
numerically verified representation, and everything the registry says ABOUT a term (sources, parameters, derived constants,
active/disabled status, sign) is checked against the engine by perturbation. The engine is only ever called, never changed.

A discrepancy fails here; nothing is tuned to make it pass."""
import dataclasses
import re
import sys
from pathlib import Path
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from app.core import equation_terms as ET  # noqa: E402
from app.core import evidence as EV  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
from latex_eval import context, evaluate, sample_points, variants  # noqa: E402
from neuroadapt_model.equations import rhs, rhs_terms  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

A0 = 2.0
ENG, BASE, PTS = sample_points()
VARIANTS = dict(variants(ENG))
FROZEN, ON = VARIANTS["frozen"], VARIANTS["switches on"]
DV = ENG.cal.derived


def _terms(mp, x, eps, dv=DV, A=A0):
    return rhs_terms(list(x), eps, A, mp, dv, BASE.N1, BASE.N2)


def _flat(tm):
    return {f"{eq}:{name}": v for eq, d in tm.items() for name, v in d.items()}


def _max_abs(mp, **kw):
    out = {}
    for x, eps in PTS:
        for k, v in _flat(_terms(mp, x, eps, **kw)).items():
            out[k] = max(out.get(k, 0.0), abs(v))
    return out


def _sensitive(mp_of, dv_of, A_of, x_of):
    """Terms whose value changes (anywhere in the sample points, in the 'switches on' model) under one perturbation."""
    hit = set()
    for x, eps in PTS:
        ref = _flat(_terms(ON, x, eps))
        mp, dv, A, x2 = mp_of(ON), dv_of(DV), A_of(A0), x_of(list(x))
        new = _flat(_terms(mp, x2, eps, dv=dv, A=A))
        for k in ref:
            if abs(new[k] - ref[k]) > 1e-9 * (1.0 + abs(ref[k])):
                hit.add(k)
    return hit


ident = lambda v: v  # noqa: E731

# ------------------------------------------------------------------------------ identity and coverage


def test_registry_has_exactly_the_engines_terms_in_the_engines_order():
    x, eps = PTS[0]
    engine = [f"{eq}:{name}" for eq, d in _terms(FROZEN, x, eps).items() for name in d]
    assert len(engine) == 37
    assert list(ET.TERMS) == engine


def test_destination_is_the_state_of_the_terms_equation_and_every_equation_is_covered():
    assert {t.equation for t in ET.TERMS.values()} == set(EQUATION_OF_STATE.values())
    for t in ET.TERMS.values():
        assert t.destination == {v: k for k, v in EQUATION_OF_STATE.items()}[t.equation]
        assert t.effect in ("+", "-", "±")
        assert t.role.strip()
    assert sum(len(ET.terms_of(f"E{i}")) for i in range(1, 13)) == 37


# ------------------------------------------------------------------------------ numerical value of every typeset term
@pytest.mark.parametrize("variant", ["frozen", "switches on"])
def test_every_typeset_term_equals_the_engines_term_at_every_sample_state(variant):
    mp = VARIANTS[variant]
    for x, eps in PTS:
        want = _flat(_terms(mp, x, eps))
        _, ctx = context(mp, DV, list(x), eps, A0, BASE.N1, BASE.N2)
        for tid, term in ET.TERMS.items():
            got = evaluate(term.latex, ctx, rhs_only=False)
            assert got == pytest.approx(want[tid], rel=1e-9, abs=1e-12), (tid, variant, got, want[tid])


@pytest.mark.parametrize("variant", ["frozen", "switches on"])
def test_typeset_terms_sum_to_the_engines_right_hand_side(variant):
    mp = VARIANTS[variant]
    for x, eps in PTS:
        total = rhs(list(x), eps, A0, mp, DV, BASE.N1, BASE.N2)
        _, ctx = context(mp, DV, list(x), eps, A0, BASE.N1, BASE.N2)
        for i, name in enumerate(STATE_NAMES):
            s = sum(evaluate(t.latex, ctx, rhs_only=False) for t in ET.terms_of(EQUATION_OF_STATE[name]))
            assert s == pytest.approx(total[i], rel=1e-9, abs=1e-12), (name, variant)


def test_every_term_is_exercised_by_the_sample_states():
    """A term that is 0 everywhere would make the value test vacuous; only the switched-off ones may be 0 (and only at defaults)."""
    frozen, on = _max_abs(FROZEN), _max_abs(ON)
    for tid, t in ET.TERMS.items():
        assert on[tid] > 1e-6, f"{tid} is silent at every sample state even with the switches on"
        if t.active:
            assert frozen[tid] > 1e-6, f"{tid} is silent at every sample state"


# ------------------------------------------------------------------------------ active / disabled status
def test_active_flag_matches_the_frozen_defaults_numerically():
    frozen = _max_abs(FROZEN)
    for tid, t in ET.TERMS.items():
        assert (frozen[tid] > 1e-14) == t.active, (tid, frozen[tid], t.status)
    assert sorted(t.id for t in ET.TERMS.values() if not t.active) == ["E10:potentiation", "E4:astro_release_rhoA"]
    for t in ET.TERMS.values():
        if not t.active:
            assert float(REGISTRY[t.switch].default) == 0.0 and t.status.startswith("disabled")


def test_switch_is_what_silences_a_disabled_term():
    for t in ET.TERMS.values():
        if t.switch is None:
            continue
        silent = replace_params(ON, **{t.switch: 0.0})
        for x, eps in PTS:
            assert abs(_flat(_terms(silent, x, eps))[t.id]) < 1e-14, t.id


# ------------------------------------------------------------------------------ sign
def test_declared_effect_matches_the_sign_of_the_term():
    for mp in (FROZEN, ON):
        for x, eps in PTS:
            for tid, v in _flat(_terms(mp, x, eps)).items():
                eff = ET.TERMS[tid].effect
                if eff == "+":
                    assert v >= -1e-12, (tid, v)
                if eff == "-":
                    assert v <= 1e-12, (tid, v)


# ------------------------------------------------------------------------------ sources (states)
def test_sources_equal_the_states_the_term_numerically_depends_on():
    numeric = {tid: set() for tid in ET.TERMS}
    for i, name in enumerate(STATE_NAMES):
        def bump(x, i=i):
            x[i] = x[i] * (1 + 1e-3) + 1e-4
            return x
        for tid in _sensitive(ident, ident, ident, bump):
            numeric[tid].add(name)
    for tid, t in ET.TERMS.items():
        assert numeric[tid] == set(t.sources), (tid, sorted(numeric[tid] ^ set(t.sources)))


def test_disabled_source_dependences_are_absent_at_defaults_and_present_when_the_switch_is_on():
    for t in ET.TERMS.values():
        for state, switch in t.disabled_sources:
            i = STATE_NAMES.index(state)
            for mp, expect in ((FROZEN, False), (replace_params(ON, **{switch: float(REGISTRY[switch].default) or 0.4}), True)):
                moved = False
                for x, eps in PTS:
                    x2 = list(x)
                    x2[i] = x2[i] * 1.001 + 1e-4
                    a, b = _flat(_terms(mp, x, eps))[t.id], _flat(_terms(mp, x2, eps))[t.id]
                    moved |= abs(a - b) > 1e-12
                assert moved == expect, (t.id, state, switch, expect)
        if t.active:
            assert set(t.active_sources) == set(t.sources) - {s for s, _ in t.disabled_sources}
        else:
            assert t.active_sources == ()


# ------------------------------------------------------------------------------ parameters and derived constants
def test_parameters_equal_the_parameters_the_term_numerically_depends_on():
    numeric = {tid: set() for tid in ET.TERMS}
    untestable = []
    for name, spec in REGISTRY.items():
        val = getattr(ON, name, None)
        if val is None:
            untestable.append(name)
            continue
        new = val * (1 + 1e-4) if val else 1e-3
        for tid in _sensitive(lambda mp, n=name, v=new: replace_params(mp, **{n: v}), ident, ident, ident):
            numeric[tid].add(name)
    # protocol quantities are not model parameters: A (amplitude) is perturbed through the engine call, the timing parameters
    # (tau_p, T_int, n, T_rec, lead_in) never enter an equation; K_A2A_m = None means "use K_A2A" (exercised through K_A2A)
    assert untestable == ["A", "tau_p", "T_int", "n", "T_rec", "lead_in", "K_A2A_m"]
    for tid in _sensitive(ident, ident, lambda a: a * 1.01, ident):
        numeric[tid].add("A")
    for t in ET.TERMS.values():
        assert not set(t.parameters) & {"tau_p", "T_int", "n", "T_rec", "lead_in"}, t.id
    for tid, t in ET.TERMS.items():
        declared = set(t.parameters) - {"K_A2A_m"}
        derived_inputs = set()                             # properties (K_7, tau_W) are driven by registry parameters
        assert numeric[tid] <= declared | derived_inputs, (tid, sorted(numeric[tid] - declared))
        assert declared <= numeric[tid], (tid, "declared but numerically inert", sorted(declared - numeric[tid]))


def test_derived_constants_equal_those_the_term_numerically_depends_on():
    numeric = {tid: set() for tid in ET.TERMS}
    for f in dataclasses.fields(DV):
        v = getattr(DV, f.name)
        if not isinstance(v, (int, float)):
            continue
        for tid in _sensitive(ident, lambda dv, n=f.name, v=v: dataclasses.replace(dv, **{n: v * 1.5 if v else 1e-3}), ident, ident):
            numeric[tid].add(f.name)
    for tid, t in ET.TERMS.items():
        assert numeric[tid] == set(t.derived_constants), (tid, sorted(numeric[tid] ^ set(t.derived_constants)))


def test_protocol_input_flag_matches_dependence_on_A_and_the_pulse_indicator():
    num_A = _sensitive(ident, ident, lambda a: a * 1.01, ident)
    num_eps = set()
    for x, _ in PTS:
        a, b = _flat(_terms(ON, x, 0.0)), _flat(_terms(ON, x, 1.0))
        num_eps |= {k for k in a if abs(a[k] - b[k]) > 1e-12}
    for tid, t in ET.TERMS.items():
        assert (tid in num_eps) == t.driven_by_input, tid
        assert ("A" in t.parameters) == (tid in num_A), tid


# ------------------------------------------------------------------------------ dependency edges
def _jacobian_pairs(mp):
    pairs = set()
    for x, eps in PTS:
        base = np.array(rhs(list(x), eps, A0, mp, DV, BASE.N1, BASE.N2))
        for j, sname in enumerate(STATE_NAMES):
            x2 = list(x)
            x2[j] = x2[j] * (1 + 1e-3) + 1e-4
            d = np.array(rhs(x2, eps, A0, mp, DV, BASE.N1, BASE.N2)) - base
            for i, dname in enumerate(STATE_NAMES):
                if i != j and abs(d[i]) > 1e-9 * (1 + abs(base[i])):
                    pairs.add((sname, dname))
    return pairs


def test_edges_reproduce_the_numerical_jacobian_structure():
    structural = {(e["source"], e["destination"]) for e in ET.edges()}
    active = {(e["source"], e["destination"]) for e in ET.edges() if e["active"]}
    assert structural == _jacobian_pairs(ON)
    assert active == _jacobian_pairs(FROZEN)
    assert (len(structural), len(active)) == (38, 34)
    assert sorted(structural - active) == [("Ad", "Mr"), ("Ca", "Nu"), ("Cy", "W1"), ("Cy", "W2")]
    for e in ET.edges():
        assert (e["switch"] is None) == e["active"]


# ------------------------------------------------------------------------------ typesetting and evidence
def test_term_latex_is_well_formed_and_uses_supported_commands():
    from test_app_math import _check_tex  # noqa: E402
    for t in ET.TERMS.values():
        _check_tex(t.latex, t.id)
        assert t.latex.count("{") == t.latex.count("}") and t.latex.count(r"\left") == t.latex.count(r"\right")
        assert "$" not in t.latex and "_" not in re.sub(r"_[{A-Za-z0-9\\+]", "", t.latex)
        for tok in MT.symbols_in(t.latex):
            assert MT.known(tok) or tok in ("A", "eps", "J_ect", "H_D", "K_7", "N1_base", "N2_base") or tok in MT._DERIVED_CONSTANTS, (t.id, tok)


def test_evidence_text_comes_from_the_registry_and_nothing_is_invented():
    known = {r["id"]: r for r in EV.rows()}
    for t in ET.TERMS.values():
        for r in t.evidence:
            assert known[r["id"]] == r
            assert r["claim"].rstrip(".") in t.interpretation
        if not t.evidence:
            assert t.interpretation.startswith("No dedicated evidence-registry entry")
    linked = {r["id"] for t in ET.TERMS.values() for r in t.evidence}
    for r in EV.rows():
        if any(re.fullmatch(r"E(1[0-2]|[1-9])", tok) for tok in EV.tokens(r["equation_ids"])):
            assert r["id"] in linked, f"evidence row {r['id']} names an equation but no term links to it"

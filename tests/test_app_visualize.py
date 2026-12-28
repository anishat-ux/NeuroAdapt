"""Stage 4 Task 3: scientific visualization tests.

Covers variable extraction, time alignment, Reference-vs-altered comparison, missing/invalid data, pulse-marker alignment,
colour consistency, rendering, and that plotting never modifies simulation results.
"""
import copy
import hashlib
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import controls as C  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import variables as V  # noqa: E402
from app.ui import plots as P  # noqa: E402
from app.ui import theme as T  # noqa: E402
from neuroadapt_model.algebra import algebraics  # noqa: E402
from neuroadapt_model.params import AnalysisSettings, make_protocol  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402
from neuroadapt_model.state import IDX, STATE_NAMES  # noqa: E402

APP = str(ROOT / "app" / "streamlit_app.py")


@pytest.fixture(scope="module")
def runs():
    alt_req = eb.RunRequest.from_named("A-secondary", overrides=tuple(C.preset_values("G1").items()))
    return eb.run(alt_req.reference()), eb.run(alt_req)


def _digest(res):
    h = hashlib.sha256()
    for k in sorted(res.series):
        h.update(k.encode())
        h.update(np.ascontiguousarray(res.series[k]).tobytes())
    return h.hexdigest()


def _panel_traces(fig, i):
    ax = "y" if i == 1 else f"y{i}"
    return [d for d in fig.data if d.yaxis == ax]


# ------------------------------------------------------------------------------ catalogue
def test_all_12_states_and_required_groups_are_covered():
    covered = {n for g in V.GROUPS for n in g.variables}
    assert set(STATE_NAMES) <= covered
    want = {"A": {"N1", "N2", "Nbar", "I1", "I2", "W1", "W2"}, "B": {"G", "Ca", "U"},
            "C": {"Nu", "Ad", "a1", "y12", "x7"}, "D": {"Mr", "Cy"}, "E": {"S", "R"}}
    for k, names in want.items():
        assert names <= set(V.BY_GROUP[k].variables)
    for g in V.GROUPS:
        assert g.what and g.why and g.direction and g.limits and set(g.default) <= set(g.variables)
    assert "OBSERVATIONAL" in V.BY_GROUP["B"].limits and "observational" in V.BY_NAME["Ca"].label


def test_no_physical_units_claimed():
    allowed = {V.X_BASE, V.FRAC, V.INDEX}
    assert all(v.scale in allowed for v in V.VARS)
    layout = T._template().layout
    assert layout.yaxis.exponentformat == "power" and layout.xaxis.exponentformat == "power"  # 10⁻⁸, never SI prefixes like "10µ"


def test_state_equations_come_from_the_single_typeset_source():
    """One definition per equation (`mathtext.EQUATIONS`, verified against the engine by tests/test_app_math.py); the legacy
    plain-text copies (`Var.expression`, `STATE_EQUATIONS`) no longer exist."""
    from app.core import mathtext as MT
    assert not hasattr(V, "STATE_EQUATIONS") and not hasattr(V.Var, "equation")
    for n in STATE_NAMES:
        assert V.BY_NAME[n].latex == MT.equation_of(n)
        assert V.BY_NAME[n].latex.startswith((r"\tau", r"\frac{d"))


def test_data_source_document_is_current():
    from app.core.circuit import mapping_markdown
    doc = (ROOT / "app" / "docs" / "visualization_data_sources.md").read_text()
    assert doc == V.data_sources_markdown() + "\n", "run app/tools/make_viz_docs.py"
    for v in V.VARS:
        assert f"(`{v.name}`)" in doc
    circ = (ROOT / "app" / "docs" / "circuit_animation_mapping.md").read_text()
    assert circ == mapping_markdown() + "\n", "run app/tools/make_viz_docs.py"


# ------------------------------------------------------------------------------ extraction and time alignment
def test_extracted_states_and_algebraics_match_an_independent_engine_run(runs):
    ref, _ = runs
    eng = eb.load_engine()
    p = make_protocol(dict(ref.request.protocol))
    traj = simulate(eng.mp, eng.cal.derived, eng.cal.baseline(), p, eng.cfg.solver)
    ex = P.extract(ref, list(STATE_NAMES) + ["N1", "N2", "Nbar", "I1", "I2", "a1", "y12", "x7", "Mp", "c_hat", "s_DA"])
    assert not ex.issues
    X = traj.state_at(ex.t)
    for n in STATE_NAMES:
        np.testing.assert_array_equal(ex.data[n], X[:, IDX[n]])
    eps = traj.eps_at(ex.t)
    b = eng.cal.baseline()
    for k in np.linspace(0, ex.t.size - 1, 60).astype(int):
        a = algebraics(X[k], eps[k], eng.mp, eng.cal.derived, b.N1, b.N2)
        for n in ("N1", "N2", "Nbar", "I1", "I2", "a1", "y12", "x7", "Mp", "c_hat", "s_DA"):
            assert ex.data[n][k] == getattr(a, n)


def test_time_axis_is_model_time_and_shared_by_both_conditions(runs):
    ref, alt = runs
    t = ref.series["t"]
    p = make_protocol(dict(ref.request.protocol))
    assert t[0] == 0.0 and t[-1] == pytest.approx(p.t_end) and np.all(np.diff(t) > 0)
    np.testing.assert_array_equal(t, alt.series["t"])
    fig, _ = P.group_figure(alt, ["G", "U"], reference=ref)
    for d in fig.data:
        np.testing.assert_array_equal(np.asarray(d.x), t)
    assert fig.layout.xaxis2.title.text == "model time (h)"
    assert all("t = %{x:.3f} h" in d.hovertemplate for d in fig.data)


# ------------------------------------------------------------------------------ comparison
def test_overlay_draws_reference_grey_dashed_and_altered_solid_in_family_colour(runs):
    ref, alt = runs
    names = ["G", "Ca", "Mr"]
    fig, issues = P.group_figure(alt, names, reference=ref)
    assert not issues
    for i, n in enumerate(names, start=1):
        r, a = _panel_traces(fig, i)
        assert r.line.dash == "dash" and r.line.color == T.REFERENCE
        np.testing.assert_array_equal(np.asarray(r.y), ref.series[n])
        assert a.line.dash is None and a.line.color == T.FAMILY_COLORS[V.BY_NAME[n].family]
        np.testing.assert_array_equal(np.asarray(a.y), alt.series[n])


def test_reference_only_view_is_grey_dashed(runs):
    ref, _ = runs
    fig, _ = P.group_figure(ref, ["S", "R"])
    assert len(fig.data) == 2 and all(d.line.dash == "dash" and d.line.color == T.REFERENCE for d in fig.data)


def test_difference_view_is_exact_and_flags_solver_noise(runs):
    ref, alt = runs
    fig, _ = P.group_figure(alt, ["D", "G"], reference=ref, mode="difference")
    d_D, d_G = _panel_traces(fig, 1)[0], _panel_traces(fig, 2)[0]
    np.testing.assert_array_equal(np.asarray(d_G.y), alt.series["G"] - ref.series["G"])
    np.testing.assert_array_equal(np.asarray(d_D.y), alt.series["D"] - ref.series["D"])
    noise = [a for a in fig.layout.annotations if a.name == "noise"]
    assert len(noise) == 1 and noise[0].yref == "y domain"  # D (independent of glia) only
    fig2, _ = P.group_figure(ref, ["G"], mode="difference")
    assert "needs an altered condition" in fig2.layout.annotations[0].text


# ------------------------------------------------------------------------------ missing / invalid data
def test_missing_and_invalid_data_are_reported_not_raised(runs):
    ref, alt = runs
    bad = eb.RunResult(ok=False, request=ref.request, errors=["no stable baseline"])
    fig, issues = P.group_figure(bad, ["G"])
    assert "No data" in fig.layout.annotations[0].text and "no stable baseline" in issues[0]
    _, issues = P.group_figure(ref, ["G", "not_a_variable"])
    assert any("not_a_variable" in m for m in issues)
    broken = copy.copy(ref)
    broken.series = dict(ref.series)
    g = np.array(ref.series["G"])
    g[10:15] = np.nan
    broken.series["G"] = g
    broken.series["U"] = np.array(ref.series["U"][:-3])
    fig, issues = P.group_figure(broken, ["G", "U"])
    assert any("non-finite" in m for m in issues) and any("length" in m for m in issues)
    assert np.isnan(np.asarray(fig.data[0].y)[10:15]).all()
    broken.series["t"] = ref.series["t"][::-1]
    fig, issues = P.group_figure(broken, ["G"])
    assert "strictly increasing" in issues[0]
    fig, _ = P.group_figure(ref, [])
    assert "No variable selected" in fig.layout.annotations[0].text
    fig, issues = P.recovery_figure(bad)
    assert issues == ["recovery data missing"]


# ------------------------------------------------------------------------------ pulses
@pytest.mark.parametrize("key", ["A-secondary", "A", "B"])
def test_pulse_markers_align_with_the_protocol_and_the_input(key):
    r = eb.run(eb.RunRequest.from_named(key, classify=False))
    p = make_protocol(dict(r.request.protocol))
    want = [(t0, t0 + p.tau_p) for t0 in p.onsets()]
    assert r.pulses == want
    fig, _ = P.group_figure(r, ["D"])
    rects = [s for s in fig.layout.shapes if s.type == "rect"]
    assert [(s.x0, s.x1) for s in rects] == want
    labels = [a.text for a in fig.layout.annotations if a.name == "pulse"]
    assert labels == [P.pulse_label(k, p.n) for k in range(1, p.n + 1)]
    assert all(not lab.startswith("P") or lab.startswith("Pulse ") for lab in labels)  # no bare "P1" identifiers
    t, eps = r.series["t"], r.series["eps"]
    inside = np.zeros(t.size, bool)
    for a, b in want:
        inside |= (t >= a) & (t < b)
    np.testing.assert_array_equal(eps == 1.0, inside)  # eps is right-continuous: on at onset, off at offset


# ------------------------------------------------------------------------------ colours
def test_colour_assignment_is_consistent():
    assert all(T.VAR_COLORS[v.name] == T.FAMILY_COLORS[v.family] for v in V.VARS)
    assert len(set(T.FAMILY_COLORS.values())) == len(T.FAMILY_COLORS)
    assert T.REFERENCE not in T.FAMILY_COLORS.values()
    fams = {v.family for v in V.VARS}
    assert fams == set(T.FAMILY_COLORS)


# ------------------------------------------------------------------------------ rendering + recovery
def test_every_group_renders_and_results_are_not_modified(runs):
    ref, alt = runs
    before = (_digest(ref), _digest(alt))
    for g in V.GROUPS:
        for mode in ("overlay", "difference"):
            fig, issues = P.group_figure(alt, g.variables, reference=ref, mode=mode, t_range=(0.0, 150.0))
            assert not issues
            assert len(fig.to_json()) > 1000
    rfig, rissues = P.recovery_figure(alt, reference=ref)
    assert not rissues and len(rfig.to_json()) > 1000
    assert (_digest(ref), _digest(alt)) == before
    with pytest.raises(ValueError):
        ref.series["G"][0] = 0.0  # bridge returns read-only arrays


def test_recovery_figure_uses_engine_recovery_values(runs):
    ref, alt = runs
    assert tuple(AnalysisSettings().required_recovery) == P.RECOVERY_VARS
    fig, _ = P.recovery_figure(alt, reference=ref)
    vx = sorted(round(s.x0, 6) for s in fig.layout.shapes if s.type == "line" and s.x0 == s.x1)
    for v in P.RECOVERY_VARS:
        pv = ref.recovery["per_variable"][v]
        if not pv["censored"] and not pv["unperturbed"]:
            assert round(ref.recovery["t_L"] + pv["t_rec"], 6) in vx
    assert round(ref.recovery["censor_limit"], 6) in vx and round(ref.recovery["t_L"], 6) in vx
    assert ref.recovery["overall"]["t_rec"] == pytest.approx(217.73, abs=0.01)
    assert alt.recovery["overall"]["censored"]


def test_visualization_page_renders_every_group():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(APP, default_timeout=180).run()
    at.switch_page("views/visualize.py").run()
    at.session_state["viz_preset"] = "G1"  # the preset picker is a pills control (its labels carry typeset symbols)
    at.run()
    assert not at.exception, at.exception
    for gk in "ABCDE":
        at.session_state["viz_group"] = gk
        at.run()
        assert not at.exception, (gk, at.exception)
        assert len(at.get("plotly_chart")) == (2 if gk == "E" else 1)
        assert not at.warning
    at.radio(key="viz_mode").set_value("difference").run()
    assert not at.exception

"""Checkpoint 4: saved-experiment results views, the five-condition comparison and the numerical comparison table."""
import csv
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core import comparison as CMP  # noqa: E402
from app.core import engine_bridge as eb  # noqa: E402
from app.core import experiment_store as ES  # noqa: E402
from app.core import profiles as PR  # noqa: E402
from app.ui import plots as P  # noqa: E402
from app.ui import results_views as RV  # noqa: E402

RANKING = re.compile(r"\b(most|least|more|less) vulnerable\b|\b(worst|poorest|best|greatest|highest risk)\b", re.I)


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    d = tmp_path_factory.mktemp("cmp") / "experiments"
    batch = ES.run_all_primary(store_dir=d)
    b_ref = ES.run_experiment(PR.load_reference(), "B", store_dir=d)                    # censored recovery
    custom = ES.run_experiment(PR.custom_brain().with_values({"V_G": 40.0}), store_dir=d)
    failed = ES.run_experiment(PR.custom_brain(), store_dir=d,
                               runner=lambda r: eb.RunResult(ok=False, request=r, errors=["test failure"]))
    return {"dir": d, "batch": [e.id for e in batch], "b_ref": b_ref.id, "custom": custom.id, "failed": failed.id}


@pytest.fixture(scope="module")
def five(store):
    return CMP.build_set(store["batch"], store["dir"])


def _digest(d: Path) -> dict:
    return {str(f.relative_to(d)): f.read_bytes() for f in sorted(d.rglob("*")) if f.is_file()}


# ------------------------------------------------------------------------------ five conditions
def test_all_five_conditions_are_loaded_in_order(five):
    assert five.ok and five.problems == () and five.same_protocol and five.same_time_grid
    assert [e.meta["profile"]["key"] for e in five.experiments] == list(PR.PRIMARY_KEYS) and five.reference_index == 0


def test_every_graph_shows_all_five_conditions_with_the_reference_distinguished(five):
    runs, labels, kinds = [e.result for e in five.experiments], CMP.labels(five.experiments), RV._kinds(five.experiments)
    assert labels == [PR.load_primary(k).name for k in PR.PRIMARY_KEYS]       # no run stamp needed (one run each)
    for key, _, names in CMP.PANELS:
        if key == "recovery":
            dev = [{v: CMP.recovery_deviation(e, v) for v in CMP.RECOVERY_VARS} for e in five.experiments]
            fig, issues = P.recovery_overlay(runs, labels, kinds, dev)
            n_panels = len(CMP.RECOVERY_VARS)
        else:
            fig, issues = P.condition_overlay(runs, labels, kinds, names)
            n_panels = len(names)
        assert issues == []
        traces = [t for t in fig.data if isinstance(t.name, str)]
        assert len(traces) == 5 * n_panels, key
        assert sorted(t.name for t in traces if t.showlegend) == sorted(labels)
        ref_name = PR.load_primary("reference").name
        ref = [t for t in traces if t.name == ref_name]
        assert all(t.line.dash == "dash" for t in ref) and all(t.line.dash is None for t in traces if t.name != ref_name)
        assert traces[-1].name == ref_name or key == "recovery" or n_panels > 1         # Reference drawn on top
        assert len({t.line.color for t in traces if t.name != ref_name}) == 4


def test_identical_profiles_are_flagged_and_never_ranked(five):
    assert five.identical_trajectories
    text = " ".join([CMP.NOT_PARAMETERIZED_NOTE, RV.UNITS_NOTE, *RV.PANEL_TEXT.values(), *(m.label for m in CMP.metrics_catalogue())])
    assert not RANKING.search(text)
    assert "biological equivalence" in CMP.NOT_PARAMETERIZED_NOTE and "not yet parameterized" in CMP.NOT_PARAMETERIZED_NOTE


# ------------------------------------------------------------------------------ graphs reproduce the outputs
def test_plotted_values_are_the_saved_series_and_equal_a_fresh_engine_run(five):
    e = five.experiments[2]
    fresh = eb.run(eb.RunRequest(**{**{k: v for k, v in e.result.request.__dict__.items()}}))
    fig, _ = P.condition_overlay([x.result for x in five.experiments], CMP.labels(five.experiments), RV._kinds(five.experiments),
                                 ("Mr", "Cy"))
    tr = [t for t in fig.data if t.name == CMP.labels(five.experiments)[2]]
    assert np.array_equal(np.asarray(tr[0].y), e.result.series["Mr"]) and np.array_equal(np.asarray(tr[1].y), e.result.series["Cy"])
    for k in ES.SERIES_COLUMNS:
        assert np.array_equal(e.result.series[k], fresh.series[k]), k
    assert fresh.record["trajectory_hash_exact"] == e.meta["record"]["trajectory_hash_exact"]


# ------------------------------------------------------------------------------ axes, markers, scales
def test_time_axes_and_stimulation_markers_are_identical_across_graphs(five):
    runs, labels, kinds = [e.result for e in five.experiments], CMP.labels(five.experiments), RV._kinds(five.experiments)
    figs = [P.condition_overlay(runs, labels, kinds, names)[0] for k, _, names in CMP.PANELS if k != "recovery"]
    t_end = float(runs[0].series["t"][-1])
    pulses = [tuple(p) for p in runs[0].pulses]
    for f in figs:
        assert tuple(f.layout.xaxis.range) == (0.0, t_end)
        rects = sorted({(s.x0, s.x1) for s in f.layout.shapes if s.type == "rect"})
        assert rects == sorted(pulses)
        assert [a.text for a in f.layout.annotations if a.name == "pulse"] == [P.pulse_label(k, 4) for k in range(1, 5)]
    win = (50.0, 200.0)
    for k, _, names in CMP.PANELS:
        if k != "recovery":
            assert tuple(P.condition_overlay(runs, labels, kinds, names, t_range=win)[0].layout.xaxis.range) == win


def test_variables_with_different_scales_never_share_an_axis(five):
    runs, labels, kinds = [e.result for e in five.experiments], CMP.labels(five.experiments), RV._kinds(five.experiments)
    for k, _, names in CMP.PANELS:
        if k == "recovery" or len(names) < 2:
            continue
        fig, _ = P.condition_overlay(runs, labels, kinds, names)
        axes = {n: {t.yaxis for t in fig.data if t.name and fig.data.index(t) // 5 == i} for i, n in enumerate(names)}
        assert len(set().union(*axes.values())) == len(names), k                 # one y axis per variable
        titles = [fig.layout[f"yaxis{'' if i == 0 else i + 1}"].title.text for i in range(len(names))]
        assert all(titles), k
    fig, _ = P.condition_overlay(runs, labels, kinds, ("Ca", "G"))
    assert fig.layout.yaxis.title.text != fig.layout.yaxis2.title.text          # dimensionless index vs x Reference baseline


def test_different_protocols_are_not_overlaid(store):
    cs = CMP.build_set([store["batch"][0], store["b_ref"]], store["dir"])
    assert not cs.same_protocol and not cs.ok
    fig, issues = P.condition_overlay([e.result for e in cs.experiments], CMP.labels(cs.experiments), RV._kinds(cs.experiments), ("S",))
    assert issues == ["different pulses"] and len(fig.data) == 0


# ------------------------------------------------------------------------------ numerical comparison
def test_metrics_match_the_saved_numerical_data(five):
    e = five.experiments[1]
    m, s, b, rec = CMP.experiment_metrics(e), e.result.series, e.result.baseline, e.result.recovery
    assert m["D_peak"].value == float(np.max(np.maximum(s["D"] - b["D"], 0)))
    assert m["Cy_peak"].value == float(np.max(np.maximum(s["Cy"] - b["Cy"], 0)))
    for k, ok in (("N1_peak", "peak_N1_max"), ("N2_peak", "peak_N2_max"), ("G_peak", "G_peak"), ("S_peak", "S_peak"),
                  ("S_AUC", "S_AUC"), ("W1_D_max", "W1_D_max"), ("W2_D_max", "W2_D_max")):
        assert m[k].value == e.meta["outcomes"][ok], k
    assert m["R_end"].value == float(s["R"][-1]) and m["W2_end"].value == float(s["W2"][-1]) - b["W2"]
    assert m["R_stim_end"].value == pytest.approx(float(np.interp(rec["t_L"], s["t"], s["R"])), abs=0)
    assert m["rec_overall"].status == "recovered" and m["rec_overall"].value == e.meta["recovery"]["overall"]["t_rec"]


def test_identical_profiles_have_zero_differences(five):
    rows = CMP.comparison_rows(five)
    diffs = [r for r in rows if r["diff_from_reference"] is not None]
    assert diffs and all(r["diff_from_reference"] == 0.0 for r in diffs)
    assert all(r["percent_diff_from_reference"] in (None, 0.0) for r in diffs)


def test_differences_and_percentages_follow_the_rules(store):
    cs = CMP.build_set([store["batch"][0], store["custom"]], store["dir"])
    assert cs.reference_index == 0 and not cs.identical_trajectories
    ref_m, alt_m = (CMP.experiment_metrics(e) for e in cs.experiments)
    cat = {m.key: m for m in CMP.metrics_catalogue()}
    d = CMP.difference(cat["G_peak"], alt_m["G_peak"], ref_m["G_peak"])
    assert d.absolute == alt_m["G_peak"].value - ref_m["G_peak"].value != 0
    assert d.percent == pytest.approx(100 * d.absolute / ref_m["G_peak"].value)
    sd = CMP.difference(cat["W1_end"], alt_m["W1_end"], ref_m["W1_end"])
    assert sd.percent is None and "signed" in sd.note                          # no percentage for a signed change
    tiny = CMP.difference(cat["Mr_peak"], CMP.Value("value", 0.5), CMP.Value("value", 0.0))
    assert tiny.percent is None and "floor" in tiny.note                       # never divide by a zero Reference


def test_censored_recovery_is_explicit_and_never_zero(store):
    cs = CMP.build_set([store["b_ref"]], store["dir"])
    v = CMP.experiment_metrics(cs.experiments[0])["rec_overall"]
    assert v.status == "censored" and v.value is None and not v.numeric and v.text().startswith("censored")
    cat = {m.key: m for m in CMP.metrics_catalogue()}
    d = CMP.difference(cat["rec_overall"], v, CMP.Value("recovered", 200.0))
    assert d.absolute is None and d.percent is None and "not comparable" in d.note
    rows = [r for r in CMP.comparison_rows(cs) if r["metric"] == "rec_overall"]
    assert rows[0]["status"] == "censored" and rows[0]["value"] is None


def test_missing_corrupt_and_failed_experiments_are_reported(store, tmp_path):
    import shutil
    d = tmp_path / "experiments"
    shutil.copytree(store["dir"], d)
    bad = d / store["custom"] / ES.SERIES_FILE
    bad.chmod(0o644); bad.write_text(bad.read_text().replace("0.0", "0.25", 1))
    cs = CMP.build_set([store["batch"][0], "no_such_experiment", store["custom"], store["failed"]], d)
    assert len(cs.experiments) == 1 and len(cs.problems) == 3
    joined = " ".join(cs.problems)
    assert "no_such_experiment" in joined and "changed since it was saved" in joined and "failed run" in joined


def test_selection_helpers(store):
    rows, _ = ES.list_experiments(store["dir"])
    batches = CMP.primary_batches(rows)
    assert batches == [(json.loads((store["dir"] / store["batch"][0] / ES.META_FILE).read_text())["batch_id"], store["batch"])]
    latest, missing = CMP.latest_primary(rows)
    assert latest == store["batch"] and missing == []
    assert CMP.latest_primary([r for r in rows if r["profile_key"] != "adhd_inspired"])[1] == ["adhd_inspired"]


def test_exports_carry_statuses_and_the_saved_values(five, store):
    rows = CMP.comparison_rows(five)
    assert len(rows) == len(CMP.metrics_catalogue()) * 5
    text = RV._csv(rows)
    back = list(csv.DictReader(io.StringIO(text)))
    assert float(back[0]["value"]) == rows[0]["value"] and back[0]["source"]
    g = CMP.graph_data(five, ["S"])
    assert len(g) == 5 * five.experiments[0].result.series["t"].size
    assert g[0]["value"] == float(five.experiments[0].result.series["S"][0])
    cs = CMP.build_set([store["b_ref"]], store["dir"])
    rec = [r for r in list(csv.DictReader(io.StringIO(RV._csv(CMP.comparison_rows(cs))))) if r["metric"] == "rec_overall"][0]
    assert rec["status"] == "censored" and rec["value"] == ""


# ------------------------------------------------------------------------------ pages: read-only, no reruns
@pytest.fixture()
def page(store, tmp_path, monkeypatch):
    import shutil
    d = tmp_path / "experiments"
    shutil.copytree(store["dir"], d)
    monkeypatch.setattr(ES, "STORE_DIR", d)
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=240).run()
    at.switch_page("views/saved_experiments.py").run()
    assert not at.exception, at.exception
    return at, d


def _page_text(at) -> str:
    parts = [m.value for m in at.markdown] + [c.value for c in at.caption] + [w.value for w in at.warning] + \
            [i.value for i in at.info] + [e.value for e in at.error]
    return "\n".join(parts)


def test_comparison_view_shows_eight_graphs_warnings_and_no_ranking(page, monkeypatch):
    at, d = page
    before = _digest(d)
    monkeypatch.setattr(eb, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("the model was rerun")))
    at.radio(key="se_view").set_value("compare").run()
    assert not at.exception, at.exception
    assert len(at.get("plotly_chart")) == 8
    text = _page_text(at)
    assert "not yet parameterized" in text and "biological equivalence" in text and "does not reproduce the brains" in text
    assert "trajectories are identical" in text and not RANKING.search(text)
    assert _digest(d) == before                                                # nothing written


def test_results_view_shows_every_section_from_stored_data_only(page, store, monkeypatch):
    at, d = page
    before = _digest(d)
    monkeypatch.setattr(eb, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("the model was rerun")))
    at.radio(key="se_view").set_value("results").run()
    for eid in (store["batch"][2], store["b_ref"], store["custom"]):
        at.selectbox(key="se_result_id").set_value(eid).run()
        assert not at.exception, at.exception
        assert len(at.get("plotly_chart")) == 8
        heads = " ".join(s.value for s in at.markdown)
        for h in ("Stimulation protocol", "Parameter values used", "Time courses", "Recovery analysis", "Final state and persistent changes"):
            assert h in heads, h
        text = _page_text(at)
        saved = ES.load_experiment(eid, d)
        for v in CMP.RECOVERY_VARS:                                        # each row shows the STORED status of its variable
            assert ES.describe_recovery(saved.meta["recovery"]["per_variable"][v]) in text, (eid, v)
        assert ES.describe_recovery(saved.meta["recovery"]["overall"]) in text
        if eid == store["b_ref"]:
            assert saved.meta["recovery"]["overall"]["censored"] and "censored: not recovered within the observation window" in text
    at.selectbox(key="se_result_id").set_value(store["failed"]).run()
    assert not at.exception, at.exception
    assert at.selectbox(key="se_result_id").value == store["failed"], at.selectbox(key="se_result_id").value
    assert any("failed" in e.value for e in at.error), [e.value for e in at.error]
    assert _digest(d) == before


def test_exploratory_comparison_reports_problems_and_keeps_protocols_apart(page, store):
    at, d = page
    at.radio(key="se_view").set_value("explore").run()
    at.multiselect(key="se_xcmp_ids").set_value([store["batch"][0], store["custom"]]).run()
    assert not at.exception and len(at.get("plotly_chart")) == 8
    at.multiselect(key="se_xcmp_ids").set_value([store["batch"][0], store["b_ref"]]).run()
    assert any("different stimulation protocols" in e.value for e in at.error) and len(at.get("plotly_chart")) == 0


def test_dropdown_labels_are_unique_even_for_runs_in_the_same_second(store):
    rows, _ = ES.list_experiments(store["dir"])
    labels = [RV._row_label(r) for r in rows]
    assert len(set(labels)) == len(labels) == len(rows)

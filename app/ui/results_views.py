"""Views of SAVED experiments: individual results, the five-condition comparison and exploratory comparisons.

Read-only: every number and curve comes from `experiment_store.load_experiment` (stored series and stored engine outcomes).
Opening or comparing an experiment never runs the model and never writes to `results/experiments/`.
No view ranks the conditions or states which one is more vulnerable or recovers worse.
"""
from __future__ import annotations

import csv
import io
from typing import List, Optional, Sequence

import pandas as pd
import streamlit as st

from app.core import comparison as CMP
from app.core.mechanisms import number_tex
from app.core import engine_bridge as eb
from app.core import experiment_store as ES
from app.core import mathtext as MT
from app.core import profiles as PR
from app.ui import param_ui as PU
from app.ui import plots as P
from app.ui import theme as T

SS = st.session_state
#: Short description shown under each graph (what it shows, the scale; no interpretation).
PANEL_TEXT = {
    "dopamine": "Filtered dopamine signal [[D]]; it equals $1$ at rest and rises during each pulse. Multiple of the Reference baseline.",
    "d1": "Normalized firing rate of the D1-type population [[N1]] (fraction $0$–$1$).",
    "d2": "Normalized firing rate of the D2-type population [[N2]] (fraction $0$–$1$).",
    "synaptic": "Relative cortical synaptic strengths [[W1]] and [[W2]], separate panels (multiples of the Reference baseline).",
    "astro": "Astrocytic calcium [[Ca]] (observational: no downstream effect while [[rho_A]] $= 0$; dimensionless index) and "
             "extracellular glutamate [[G]] (multiple of the Reference baseline), separate panels.",
    "microglia": "Microglial reactivity [[Mr]] (fraction $0$–$1$) and cytokine state [[Cy]] (dimensionless index), separate panels.",
    "stress": "Accumulated stress [[S]] (dimensionless index) and repair reserve [[R]] (fraction $0$–$1$), separate panels.",
    "recovery": "Deviation of each recovery variable from the run's OWN baseline, scaled by the engine's scale $s_x$, on a log axis; "
                "dotted lines are each run's tolerance band. Recovery = all variables inside their band for $24$ h.",
}
UNITS_NOTE = ("Time is model time in simulation hours, not necessarily real biological hours. Every model variable is "
              "dimensionless: a fraction ($0$–$1$), a multiple of the Reference baseline, or an abstract index — none is a "
              "concentration or a clinical measurement. The Reference baseline is a mathematical reference point, not a "
              "clinically normal brain. A persistent high-stress end state is a mathematical outcome of the equations, not a "
              "prediction of persistent symptoms. Similar or identical curves reflect similar or identical parameter values, "
              "not biological equivalence.")


# ------------------------------------------------------------------------------ shared pieces
def _kinds(exps) -> List[str]:
    return [e.meta["profile"]["kind"] for e in exps]


def _labels(exps) -> List[str]:
    return CMP.labels(exps)


def _time_window(key: str, t_end: float):
    """One time window applied to every graph of a view (keeps all graphs on the same time axis)."""
    lo, hi = st.slider("Time window shown in all graphs (model time, h)", 0.0, float(t_end), (0.0, float(t_end)), step=1.0, key=key)
    return (lo, hi)


def _graphs(exps, window, key_prefix: str, panels: Sequence[str] = tuple(k for k, _, _ in CMP.PANELS)) -> None:
    runs = [e.result for e in exps]
    labels, kinds = _labels(exps), _kinds(exps)
    for k in panels:
        title, names = CMP.PANEL_BY_KEY[k]
        T.subsection(title)
        T.caption(PANEL_TEXT[k])
        if k == "recovery":
            dev = [{v: CMP.recovery_deviation(e, v) for v in CMP.RECOVERY_VARS} for e in exps]
            fig, issues = P.recovery_overlay(runs, labels, kinds, dev, t_range=window)
        else:
            fig, issues = P.condition_overlay(runs, labels, kinds, names, t_range=window)
        for m in issues:
            T.warning(m)
        st.plotly_chart(fig, width="stretch", theme=None, key=f"{key_prefix}_{k}")


def _value_cell(v: CMP.Value, d: Optional[CMP.Difference]) -> str:
    s = v.text()
    if d is None:
        return s
    if d.absolute is None:
        return f"{s} · Δ: {d.note}"
    if d.absolute == 0.0:
        return f"{s} · same as Reference"
    pct = f" (${d.percent:+.3g}$%)" if d.percent is not None else ""
    sign = "+" if d.absolute > 0 else "−"
    return f"{s} · Δ ${sign}{number_tex(abs(d.absolute))}${pct}"


def _comparison_table(cs: CMP.ComparisonSet) -> pd.DataFrame:
    cat = CMP.metrics_catalogue()
    vals = [CMP.experiment_metrics(e) for e in cs.experiments]
    ref = vals[cs.reference_index] if cs.reference_index is not None else None
    cols = _labels(cs.experiments)
    rows = []
    for m in cat:
        row = {"Metric": m.label, "Scale": m.unit}
        for j, (c, v) in enumerate(zip(cols, vals)):
            d = None if ref is None or j == cs.reference_index else CMP.difference(m, v[m.key], ref[m.key])
            row[c] = _value_cell(v[m.key], d)
        rows.append(row)
    return pd.DataFrame(rows)


def _csv(rows: List[dict]) -> str:
    if not rows:
        return ""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]))
    w.writeheader()
    for r in rows:
        w.writerow({k: ("" if v is None else (repr(v) if isinstance(v, float) else v)) for k, v in r.items()})
    return buf.getvalue()


def _exports(cs: CMP.ComparisonSet, key: str) -> None:
    with st.container(border=True):
        T.md("**Export this comparison**")
        T.caption("Comparison table: one row per metric and experiment, with status, value, difference from the Reference and "
                  "the metric's definition (empty value = not numeric; see the status column, never 0). Graph data: every "
                  "plotted value of the saved series in long format.")
        c1, c2 = st.columns(2)
        c1.download_button("Comparison table (CSV)", _csv(CMP.comparison_rows(cs)), file_name="comparison_table.csv",
                           mime="text/csv", key=f"{key}_tbl", width="stretch")
        if c2.button("Prepare graph data (CSV)", key=f"{key}_gprep", width="stretch"):
            names = list(dict.fromkeys(n for _, _, ns in CMP.PANELS for n in ns))
            SS[f"{key}_gdata"] = _csv(CMP.graph_data(cs, ["eps", *names]))
        if SS.get(f"{key}_gdata"):
            c2.download_button("Download graph data (CSV)", SS[f"{key}_gdata"], file_name="comparison_graph_data.csv",
                               mime="text/csv", key=f"{key}_gdl", width="stretch")


def _set_notes(cs: CMP.ComparisonSet) -> None:
    for p in cs.problems:
        T.error("Not included: " + p)
    unparam = [e for e in cs.experiments if e.meta["profile"]["kind"] == "primary" and not e.meta["profile"]["parameterized"]]
    if unparam:
        T.warning(CMP.NOT_PARAMETERIZED_NOTE)
    if cs.identical_trajectories:
        T.info(f"All {len(cs.experiments)} saved trajectories are identical (same trajectory hash), so the curves lie on top of "
               "one another; the grey dashed Reference is drawn on top. This reflects identical parameter values, not a "
               "biological result.")
    T.caption(UNITS_NOTE + " Graphs and numbers describe the model's response to each parameter set. They do not rank the "
              "conditions or make claims about any diagnosis.")


def _row_label(r: dict) -> str:
    """Dropdown label of a saved experiment; ends with the run's short id, so two runs never share a label."""
    return (f"{r['profile']} · {r['group']} · {r['protocol']} · {r['started_utc'][:19].replace('T', ' ')} UTC"
            f" · run {r['id'].rsplit('_', 1)[-1]}")


# ------------------------------------------------------------------------------ individual results
def individual_view(rows: List[dict]) -> None:
    T.section("Experiment results")
    if not rows:
        T.caption("No saved experiments yet. Run one on **Five Brain Profiles** (EXPERIMENT menu).")
        return
    labels = {r["id"]: _row_label(r) for r in rows}
    if SS.get("se_result_id") not in labels:
        SS["se_result_id"] = rows[0]["id"]
    eid = st.selectbox("Saved experiment", list(labels), format_func=labels.get, key="se_result_id")
    try:
        e = ES.load_experiment(eid)
    except Exception as err:
        T.error(f"This experiment cannot be read: {err}")
        return
    m = e.meta
    snap = m["profile_snapshot"]
    with st.container(border=True):
        T.md(f"**{m['profile']['name']}** &nbsp; <span class=\"na-badge\">{m['comparison_group']}</span>", unsafe_allow_html=True)
        T.md(snap["description"])
        T.caption(f"Experiment `{e.id}` · started {m['run_started_utc'][:19].replace('T', ' ')} UTC · "
                  f"{m['comparison_group_reason']} · status: {m['status']}")
        if m["profile"]["kind"] == "primary":
            T.md(f"**Parameterization at run time:** {snap['parameterization_status']}. {snap['status_note']}")
        if m["unsaved_modifications"]:
            T.info("This run used unsaved slider changes; the values below are the ones actually used.")
    if not e.ok:
        T.error("The run failed and has no time series: " + "; ".join(m["errors"]))
        return
    for w_ in m["warnings"]:
        T.warning(w_)

    T.subsection("Stimulation protocol")
    pr = m["protocol_snapshot"]
    T.md(f"**{pr['key']}** ({pr['role']}): {PU.protocol_sentence(pr['values'])}. Lead-in before the first pulse: "
         f"${m['record']['protocol']['lead_in']:g}$ h. Pulses (h): " + ", ".join(f"${a:g}$–${b:g}$" for a, b in m["pulses"]) + ".")

    T.subsection("Parameter values used")
    ref = PR.reference_values()
    diff = snap["changed_vs_reference"]
    T.caption(f"{len(diff)} value(s) differ from the Reference." if diff else "Every value equals the Reference.")
    prow = [{"Parameter": PU.slider_label(k), "Value used": f"{v:.4g}", "Reference": f"{ref[k]:.4g}",
             "Difference": f"{v - ref[k]:+.4g}" if v != ref[k] else "same"} for k, v in snap["parameter_values"].items()]
    prow.append({"Parameter": PU.slider_label("M"), "Value used": f"{snap['M_bias']:+.2f}", "Reference": "+0.00",
                 "Difference": f"{snap['M_bias']:+.2f}" if snap["M_bias"] else "same"})
    with st.expander("All parameter values", expanded=bool(diff)):
        T.table(pd.DataFrame(prow), max_height="24rem")
        if snap.get("parameter_settings"):
            T.md("**Basis of the changed values (as saved with the profile)**")
            T.table(pd.DataFrame([{"Parameter": PU.slider_label(c["parameter"]), "Value basis": c["value_basis"].replace("_", " "),
                                   "Confidence": c["confidence"], "Justification": c["justification"],
                                   "Sources": "; ".join(c["sources"]) or "none"} for c in snap["parameter_settings"]]))
        T.caption(f"Model version: engine {m['model_version']['engine_version']}, config hash "
                  f"`{m['model_version']['config_hash'][:16]}…`, git commit `{(m['model_version']['git']['commit'] or 'n/a')[:10]}`"
                  + (" (uncommitted changes present)" if m["model_version"]["git"]["uncommitted_changes"] else "")
                  + f". Trajectory hash `{m['record']['trajectory_hash_exact'][:16]}…`.")

    T.subsection("Time courses")
    T.caption(UNITS_NOTE)
    window = _time_window("se_res_window", float(e.result.series["t"][-1]))
    _graphs([e], window, f"se_res_{e.id}")

    T.subsection("Recovery analysis")
    rows_ = []
    for v in CMP.RECOVERY_VARS:
        pv = e.result.recovery["per_variable"][v]
        rows_.append({"Variable": T.label(v), "Recovery": ES.describe_recovery(pv), "Scale $s_x$": f"{pv['s_x']:.4g}",
                      "Tolerance": f"{pv['tol']:.4g}"})
    rows_.append({"Variable": "**Overall** (all variables)", "Recovery": ES.describe_recovery(e.result.recovery["overall"]),
                  "Scale $s_x$": "", "Tolerance": ""})
    T.table(pd.DataFrame(rows_))
    T.caption(f"Recovery times are counted from the end of the last pulse ($t_L$ = {e.result.recovery['t_L']:g} h); censoring "
              f"limit {e.result.recovery['censor_limit']:g} h. A censored time is not a number and is never shown as 0.")

    T.subsection("Final state and persistent changes")
    ec = m["end_class"]
    T.md(f"**End state:** {ec.get('label', 'not available')} (what the no-input system settles to from the final state).")
    mv = CMP.experiment_metrics(e)
    cat = {x.key: x for x in CMP.metrics_catalogue()}
    keys = ("W1_end", "W2_end", "S_end", "U_end", "G_end", "Mr_end", "Cy_end", "R_end")
    T.table(pd.DataFrame([{"Quantity": cat[k].label, "Scale": cat[k].unit, "Value": mv[k].text()} for k in keys]))
    T.caption("Changes are relative to this run's own no-input baseline, at the end of the simulation. A 'persistent' end "
              "state is a mathematical property of the equations, not evidence of an equivalent biological state.")


# ------------------------------------------------------------------------------ comparisons
def _comparison_body(cs: CMP.ComparisonSet, key: str) -> None:
    _set_notes(cs)
    if not cs.experiments:
        return
    if not cs.same_protocol:
        T.error("The selected experiments used different stimulation protocols, so their time courses cannot be overlaid on "
                "one time axis with one set of stimulation markers. Only the table is shown.")
    else:
        window = _time_window(f"{key}_window", max(float(e.result.series["t"][-1]) for e in cs.experiments))
        _graphs(list(cs.experiments), window, key)
    T.subsection("Numerical comparison")
    T.caption("Each cell: value (or an explicit status) and, for non-Reference experiments, the difference from the Reference "
              "experiment (Δ). Percentages appear only for non-negative magnitudes whose Reference value is above the outcome "
              "floor; never for signed changes or censored recovery times.")
    T.table(_comparison_table(cs), max_height="40rem")
    with st.expander("How each metric is obtained"):
        T.table(pd.DataFrame([{"Metric": m.label, "Scale": m.unit, "Source": m.source} for m in CMP.metrics_catalogue()]))
    _exports(cs, key)


def primary_comparison_view(rows: List[dict]) -> None:
    T.section("Five-condition comparison")
    T.caption(f"The five primary experiments: Reference and the four disorder-inspired hypothetical profiles, each with its saved "
              f"values on the locked {PR.PRIMARY_PROTOCOL} protocol.")
    batches = CMP.primary_batches(rows)
    latest, missing = CMP.latest_primary(rows)
    opts = {"latest": "Latest primary experiment of each profile"}
    opts.update({b: f"Run-all batch {b}" for b, _ in batches})
    src = st.selectbox("Experiments to compare", list(opts), format_func=opts.get, key="se_cmp_src")
    if src == "latest":
        if missing:
            T.info("No completed primary experiment yet for: " + ", ".join(PR.load_primary(k).name for k in missing)
                   + ". Run them on **Five Brain Profiles** (EXPERIMENT menu), or use **Run all five primary profiles** there.")
            if not latest:
                return
        ids = latest
    else:
        ids = dict(batches)[src]
    cs = CMP.build_set(ids)
    if len(cs.experiments) < len(PR.PRIMARY_KEYS):
        T.warning(f"Only {len(cs.experiments)} of the five primary conditions can be shown.")
    _comparison_body(cs, "se_cmp")


def exploratory_comparison_view(rows: List[dict]) -> None:
    T.section("Compare selected experiments")
    T.caption("Any saved experiments, including exploratory runs. Exploratory experiments are kept separate from the primary "
              "five-condition comparison. Differences are given relative to a Reference experiment only if one is selected.")
    ok_rows = [r for r in rows if r["status"] == "completed"]
    labels = {r["id"]: _row_label(r) for r in ok_rows}
    pick = st.multiselect("Experiments", list(labels), format_func=labels.get, key="se_xcmp_ids")
    if not pick:
        T.caption("Select two or more saved experiments.")
        return
    cs = CMP.build_set(pick)
    if cs.reference_index is None:
        T.caption("No Reference experiment selected: values are shown without differences.")
    _comparison_body(cs, "se_xcmp")

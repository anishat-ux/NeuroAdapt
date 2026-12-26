"""Experiment Mode: controlled protocol comparisons of the Reference vs hypothetical altered conditions.

Reuses the engine bridge only (no model code here). Lets the user pick one of the documented protocols, choose one or
more hypothetical altered conditions (glial presets and/or an M_bias perturbation), run them through the real engine, and
compare outcome classification, recovery, and time series. Results and the exact configuration/protocol of each run are
exportable as CSV. Nothing is hardcoded or mocked; every number comes from `engine_bridge.run`.
"""
import json

import pandas as pd
import streamlit as st

from app.core import controls as C
from app.core import engine_bridge as eb
from app.core import param_guide as PG
from app.core import wording as W
from app.ui import param_ui as PU
from app.ui import theme as T
from app.ui.plots import RECOVERY_VARS, recovery_figure, timeseries
from app.ui.state import run_cached

SS = st.session_state

st.title("Experiments")
st.caption(f"{W.MODEL_STATUS} {W.REFERENCE}")
T.apply_css()


# ------------------------------------------------------------------------------ design the experiment (sidebar)
with st.sidebar:
    T.section("Protocol")
    pkey = st.selectbox("Documented protocol", [p.key for p in eb.named_protocols()],
                        format_func=lambda k: f"{k} — {eb.protocol_by_key(k).role}", key="xp_proto")
    p = eb.protocol_by_key(pkey)
    st.caption(f"{PU.protocol_sentence(p.values)}. {p.note}")
    if pkey == "B":
        st.info(W.PROTOCOL_B)

    T.section("Hypothetical altered conditions")
    st.caption(W.M_BIAS + " Glial presets are hypothetical parameter perturbations, not established bipolar-disorder "
               "profiles.")
    presets = st.multiselect("Glial presets (each run with the Reference circuit-bias parameter unless set below)", list(C.GLIAL_PRESETS),
                             default=["G1"], format_func=C.preset_label, key="xp_presets")
    use_m = st.checkbox("Add a circuit-bias-only perturbation (Reference glia)", value=False, key="xp_usem")
    m_val = st.select_slider(PU.slider_label("M"), options=C.M_OPTIONS, value=0.25, format_func=lambda v: f"{v:+.2f}",
                             disabled=not use_m, key="xp_m")
    run_clicked = st.button("Run experiment", type="primary", width="stretch", key="xp_run")


# ------------------------------------------------------------------------------ assemble the run requests
def _requests():
    """Reference plus each selected hypothetical altered condition, all on the chosen protocol."""
    reqs = [("Reference", eb.RunRequest.from_named(pkey))]
    for pre in presets:
        reqs.append((PG.preset_display(pre), eb.RunRequest.from_named(pkey, overrides=tuple(sorted(C.preset_values(pre).items())))))
    if use_m and m_val != 0.0:
        reqs.append((f"Hypothetical circuit bias (M_bias) = {m_val:+.2f}", eb.RunRequest.from_named(pkey, M=float(m_val))))
    return reqs


if run_clicked or "xp_results" not in SS:
    SS["xp_results"] = [(label, run_cached(req)) for label, req in _requests()]

results = SS["xp_results"]
ref_label, ref = results[0]
if not ref.ok:
    st.error("Reference run failed: " + "; ".join(ref.errors))
    st.stop()

# surface any altered condition that could not be simulated (reported, not hidden)
failed = [(lab, r) for lab, r in results[1:] if not r.ok]
for lab, r in failed:
    st.warning(f"**{lab}** could not be simulated and is omitted from the comparison: " + "; ".join(r.errors))
runs = [(lab, r) for lab, r in results if r.ok]

st.markdown(
    '<span class="na-badge na-ref">Reference — grey dashed</span>'
    + "".join(f'<span class="na-badge na-alt">{lab}</span>' for lab, _ in runs[1:]),
    unsafe_allow_html=True)


def _fmt(v, f="{:.4g}"):
    return "censored" if v is None else f.format(v)


# ------------------------------------------------------------------------------ what each condition changed
T.section("Conditions compared")
st.caption("Everything not listed stays at its frozen Reference value. Values are shown as Reference → condition.")
_prot = eb.protocol_by_key(pkey)
cond_rows = [{"Condition": ref_label, "Parameters changed": "none (frozen Reference)"}]
for lab, r in runs[1:]:
    bits = [f"{PG.display(k)}: {PG.GUIDE[k].default:g} → {v:g}" if k in PG.GUIDE else f"{PG.display(k)}: → {v:g}"
            for k, v in r.record["model_overrides"].items()]
    if r.record["M_bias"]:
        bits.append(f"{PG.display('M')}: 0 → {r.record['M_bias']:+g}")
    cond_rows.append({"Condition": lab, "Parameters changed": "; ".join(bits) or "none"})
st.dataframe(pd.DataFrame(cond_rows), hide_index=True, width="stretch")
st.caption(f"Protocol {pkey}: {PU.protocol_sentence(_prot.values)}.")
# ------------------------------------------------------------------------------ outcome classification table
T.section("Outcome classification")
outcome_keys = [("end_state", "End state"), ("S_peak", "Peak stress S_peak"), ("S_AUC", "Stress AUC"),
                ("G_peak", "Glutamate peak"), ("peak_N1_max", "Peak D1 activity"), ("peak_N2_max", "Peak D2 activity"),
                ("rec_overall", "Recovery time (h)")]
rows = []
for lab, r in runs:
    row = {"condition": lab, "End state": r.end_class.get("label", "?")}
    for k, name in outcome_keys[1:]:
        row[name] = _fmt(r.outcomes.get(k))
    rows.append(row)
tbl = pd.DataFrame(rows)
st.table(tbl.set_index("condition"))  # full-width HTML table: every heading and value is shown in full
st.caption("End state = what the no-input system settles to from the final state (recovered vs persistent). "
           "Recovery time is censored when the run does not confirm recovery within T_rec − 24 h. S and R are "
           "dimensionless model indices, not biomarkers.")

# ------------------------------------------------------------------------------ time-series comparison
T.section("Time-series comparison")
var = st.selectbox("Variable", RECOVERY_VARS + ("N1", "N2", "R"), index=1,
                   format_func=lambda n: T.LABELS.get(n, n), key="xp_var")
# overlay every valid altered run against the Reference, one variable
import plotly.graph_objects as go  # local import; presentation only
fig = go.Figure()
fig.add_trace(go.Scatter(x=ref.series["t"], y=ref.series[var], mode="lines", name="Reference",
                         line=dict(width=1.6, dash="dash", color=T.REFERENCE)))
palette = ["#FF9F1C", "#B388FF", "#4ADE80", "#F472B6", "#38BDF8", "#FB7185"]
for i, (lab, r) in enumerate(runs[1:]):
    fig.add_trace(go.Scatter(x=r.series["t"], y=r.series[var], mode="lines", name=lab,
                             line=dict(width=1.9, color=palette[i % len(palette)])))
for a, b in ref.pulses:
    fig.add_vrect(x0=a, x1=b, fillcolor=T.PULSE, line_width=0, layer="below")
fig.update_layout(template=T.TEMPLATE, height=430, margin=dict(l=60, r=20, t=50, b=70),
                  xaxis_title=dict(text="model time (h)", standoff=10), yaxis_title=T.LABELS.get(var, var),
                  legend=dict(orientation="h", yref="container", y=0.99, x=1.0, xanchor="right"), hovermode="x unified")
st.plotly_chart(fig, width="stretch", theme=None, key="xp_ts")

# ------------------------------------------------------------------------------ recovery / persistent-state view
T.section("Recovery vs persistent state")
pick = st.selectbox("Show recovery detail for", [lab for lab, _ in runs], index=min(1, len(runs) - 1), key="xp_recpick")
picked = dict(runs)[pick]
rfig, rissues = recovery_figure(picked, reference=ref if pick != ref_label else None)
for m in rissues:
    st.warning(m)
st.plotly_chart(rfig, width="stretch", theme=None, key="xp_rec")
st.caption("Per-variable deviation from the condition's own baseline, scaled by the engine's own tolerances; dotted = "
           "tolerance band, solid vertical = engine recovery time, dash-dot = last pulse / censoring limit. "
           "A 'persistent' end state is a second stable attractor of the equations; this is a mathematical property of the "
           "model and is not, on its own, evidence that a biological neuron–glia system enters an equivalent state.")

# ------------------------------------------------------------------------------ CSV export + reproducibility
T.section("Export")
# outcomes CSV
out_csv = tbl.to_csv(index=False)
# per-run reproducibility records
records = {lab: r.record for lab, r in runs}
# long-format trajectory CSV (sampled grid already in the result)
frames = []
for lab, r in runs:
    d = {"condition": lab, "t": r.series["t"]}
    for v in RECOVERY_VARS + ("N1", "N2"):
        d[v] = r.series[v]
    frames.append(pd.DataFrame(d))
traj_df = pd.concat(frames, ignore_index=True)
c1, c2, c3 = st.columns(3)
c1.download_button("Outcomes (CSV)", out_csv, file_name=f"experiment_{pkey}_outcomes.csv", mime="text/csv", width="stretch")
c2.download_button("Trajectories (CSV)", traj_df.to_csv(index=False), file_name=f"experiment_{pkey}_trajectories.csv",
                   mime="text/csv", width="stretch")
c3.download_button("Reproducibility records (JSON)", json.dumps(records, indent=2),
                   file_name=f"experiment_{pkey}_records.json", mime="application/json", width="stretch")
with st.expander("Reproducibility records (config hash, protocol, solver, trajectory hashes)"):
    st.code(json.dumps(records, indent=2), language="json")

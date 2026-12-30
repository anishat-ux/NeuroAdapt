"""Comparison of saved experiments: selection, consistency checks and numerical metrics. Pure Python (no Streamlit/Plotly).

Everything is computed from STORED data (`experiment_store.load_experiment`): the saved time series and the engine's saved
outcomes and recovery analysis. Nothing here runs the model or writes to the store.

Metric conventions (stated with every metric)
  * Peaks are the excess above the run's OWN no-input baseline, max(x - x_base, 0), as in the engine's outcomes.
  * Engine metrics (D1/D2 peaks, glutamate peak, stress peak and integral, W deviations, recovery) are the engine's own
    outcome values; the others are computed from the saved sampled series (0.25 h grid, finer inside and after pulses).
  * Signed changes (end of stimulation, end of simulation) are x - x_base; percentages are never shown for them.
  * A percentage difference from the Reference is shown only for non-negative magnitudes whose Reference value is at
    or above the metric's floor; otherwise the reason is stated.
  * Recovery: 'recovered' with a time, or 'censored', 'unperturbed', 'not available'. Never 0. Differences in recovery
    time are given only when both runs recovered.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

from . import engine_bridge as eb
from . import experiment_store as ES
from . import profiles as PR
from .mechanisms import number_tex

RECOVERY_VARS: Tuple[str, ...] = ("G", "S", "U", "W1", "W2", "Mr", "Cy")   # = AnalysisSettings.required_recovery

#: Graph panels: one subplot per variable, so quantities with different scales never share an axis.
PANELS: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    ("dopamine", "Dopamine response", ("D",)),
    ("d1", "D1-type neuronal activity", ("N1",)),
    ("d2", "D2-type neuronal activity", ("N2",)),
    ("synaptic", "Synaptic strengths W1 and W2", ("W1", "W2")),
    ("astro", "Astrocytic calcium and extracellular glutamate", ("Ca", "G")),
    ("microglia", "Microglial reactivity and cytokines", ("Mr", "Cy")),
    ("stress", "Accumulated stress and repair reserve", ("S", "R")),
    ("recovery", "Recovery trajectories", RECOVERY_VARS),
)
PANEL_BY_KEY = {k: (title, names) for k, title, names in PANELS}

NOT_PARAMETERIZED_NOTE = (
    "These profiles currently share the Reference parameter configuration under the NAB-1 scientific baseline, so they are "
    "not yet parameterized: every parameter value equals the Reference, and identical trajectories are therefore expected. "
    "Disorder-specific numerical differences have not yet been established by the available evidence (0 of 68 "
    "parameter/profile evidence cells qualify for A or B; A=0 | B=0 | C=1 | D=6 | E=61). Identical results do not demonstrate "
    "biological equivalence between psychiatric conditions, and NeuroAdapt is an exploratory mathematical model; it does not "
    "reproduce the brains of real patients.")


# ------------------------------------------------------------------------------------------------ metrics
@dataclass(frozen=True)
class Metric:
    key: str
    label: str
    unit: str
    kind: str            # 'peak' (non-negative magnitude) | 'signed' | 'integral' | 'time' | 'state'
    source: str          # how it is obtained
    floor: float = 0.0   # percentages need |Reference| >= floor


def _floors() -> Dict[str, float]:
    an = eb.load_engine().cfg.analysis
    f = dict(an.floors)
    f["N"] = float(an.peak_floor)
    return f


def metrics_catalogue() -> Tuple[Metric, ...]:
    fl = _floors()
    eng, ser = "engine outcome", "computed from the saved series"
    return (
        Metric("D_peak", "Peak dopamine above own baseline", "× Reference baseline", "peak", f"{ser}: max(D − D_base, 0)", 1e-3),
        Metric("N1_peak", "Peak D1-type activity above own baseline", "fraction (0–1)", "peak",
               f"{eng} peak_N1_max (largest pulse-window peak)", fl["N"]),
        Metric("N2_peak", "Peak D2-type activity above own baseline", "fraction (0–1)", "peak",
               f"{eng} peak_N2_max (largest pulse-window peak)", fl["N"]),
        Metric("W1_D_max", "Largest |W1 − own baseline| during the run", "× Reference baseline", "peak", f"{eng} W1_D_max", fl["W1"]),
        Metric("W1_stim_end", "W1 change at the end of stimulation", "× Reference baseline", "signed", f"{ser}: W1(t_L) − W1_base"),
        Metric("W1_end", "W1 change at the end of the simulation", "× Reference baseline", "signed", f"{ser}: W1(t_end) − W1_base"),
        Metric("W2_D_max", "Largest |W2 − own baseline| during the run", "× Reference baseline", "peak", f"{eng} W2_D_max", fl["W2"]),
        Metric("W2_stim_end", "W2 change at the end of stimulation", "× Reference baseline", "signed", f"{ser}: W2(t_L) − W2_base"),
        Metric("W2_end", "W2 change at the end of the simulation", "× Reference baseline", "signed", f"{ser}: W2(t_end) − W2_base"),
        Metric("Ca_peak", "Peak astrocytic calcium above own baseline (observational)", "dimensionless index", "peak",
               f"{ser}: max(Ca − Ca_base, 0)", 1e-3),
        Metric("G_peak", "Peak extracellular glutamate above own baseline", "× Reference baseline", "peak", f"{eng} G_peak", fl["G"]),
        Metric("Mr_peak", "Peak microglial reactivity above own baseline", "fraction (0–1)", "peak", f"{ser}: max(Mr − Mr_base, 0)", fl["Mr"]),
        Metric("Cy_peak", "Peak cytokine state above own baseline", "dimensionless index", "peak", f"{ser}: max(Cy − Cy_base, 0)", fl["Cy"]),
        Metric("S_peak", "Peak accumulated stress above own baseline", "dimensionless index", "peak", f"{eng} S_peak", fl["S"]),
        Metric("S_AUC", "Stress integral above own baseline", "dimensionless index × h", "integral", f"{eng} S_AUC", fl["S"]),
        Metric("R_stim_end", "Repair reserve at the end of stimulation", "fraction (0–1)", "state", f"{ser}: R(t_L)", 1e-3),
        Metric("R_end", "Repair reserve at the end of the simulation", "fraction (0–1)", "state", f"{ser}: R(t_end)", 1e-3),
        Metric("rec_overall", "Overall recovery time after the last pulse", "h", "time", "engine recovery analysis (all variables)"),
        Metric("S_end", "Stress change at the end of the simulation", "dimensionless index", "signed", f"{ser}: S(t_end) − S_base"),
        Metric("U_end", "Uptake-capacity change at the end of the simulation", "× Reference baseline", "signed", f"{ser}: U(t_end) − U_base"),
        Metric("G_end", "Glutamate change at the end of the simulation", "× Reference baseline", "signed", f"{ser}: G(t_end) − G_base"),
        Metric("Mr_end", "Reactivity change at the end of the simulation", "fraction (0–1)", "signed", f"{ser}: Mr(t_end) − Mr_base"),
        Metric("Cy_end", "Cytokine change at the end of the simulation", "dimensionless index", "signed", f"{ser}: Cy(t_end) − Cy_base"),
    )


@dataclass(frozen=True)
class Value:
    """A metric value with an explicit status. `value` is None unless status is 'value' or 'recovered'."""
    status: str                    # 'value' | 'recovered' | 'censored' | 'unperturbed' | 'not available'
    value: Optional[float] = None
    note: str = ""

    @property
    def numeric(self) -> bool:
        return self.status in ("value", "recovered") and self.value is not None

    def text(self) -> str:
        """Display text: typeset number (never plain e-notation) or the explicit status."""
        if self.status == "recovered":
            return f"${self.value:.1f}$ h"
        if self.numeric:
            return f"${number_tex(self.value)}$"
        return self.status + (f" ({self.note})" if self.note else "")


def _at(t: np.ndarray, y: np.ndarray, tq: float) -> float:
    return float(np.interp(tq, t, y))


def experiment_metrics(e: ES.SavedExperiment) -> Dict[str, Value]:
    """All comparison metrics of one saved experiment, from its stored data only."""
    na = {m.key: Value("not available", note="run failed" if not e.ok else "") for m in metrics_catalogue()}
    if not e.ok:
        return na
    r, m = e.result, e.meta
    s, b = r.series, r.baseline
    t = s["t"]
    tL = float(r.recovery["t_L"])
    out: Dict[str, Value] = {}

    def peak(v):
        return Value("value", float(np.max(np.maximum(np.asarray(s[v]) - b[v], 0.0))))

    def engine(k):
        x = r.outcomes.get(k)
        return Value("value", float(x)) if x is not None else Value("not available", note="not in the saved outcomes")

    out["D_peak"] = peak("D")
    out["N1_peak"], out["N2_peak"] = engine("peak_N1_max"), engine("peak_N2_max")
    for w in ("W1", "W2"):
        out[f"{w}_D_max"] = engine(f"{w}_D_max")
        out[f"{w}_stim_end"] = Value("value", _at(t, s[w], tL) - b[w])
        out[f"{w}_end"] = Value("value", float(s[w][-1]) - b[w])
    out["Ca_peak"], out["Mr_peak"], out["Cy_peak"] = peak("Ca"), peak("Mr"), peak("Cy")
    out["G_peak"], out["S_peak"], out["S_AUC"] = engine("G_peak"), engine("S_peak"), engine("S_AUC")
    out["R_stim_end"] = Value("value", _at(t, s["R"], tL))
    out["R_end"] = Value("value", float(s["R"][-1]))
    st, tr = ES.recovery_status(r.recovery.get("overall"))
    ov = r.recovery.get("overall") or {}
    if st == "recovered":
        out["rec_overall"] = Value("recovered", tr, f"limiting variable {ov.get('limiting_variable')}")
    elif st == "censored":
        lb = ov.get("lower_bound")
        out["rec_overall"] = Value("censored", None, f"not recovered within the window{'; > ' + format(lb, 'g') + ' h' if lb is not None else ''}")
    else:
        out["rec_overall"] = Value(st)
    for v in ("S", "U", "G", "Mr", "Cy"):
        out[f"{v}_end"] = Value("value", float(s[v][-1]) - b[v])
    assert set(out) == set(na)
    return out


@dataclass(frozen=True)
class Difference:
    absolute: Optional[float]
    percent: Optional[float]
    note: str = ""


def difference(metric: Metric, value: Value, ref: Value) -> Difference:
    """Absolute (and, where meaningful, percentage) difference of `value` from the Reference value."""
    if metric.kind == "time":
        if value.status == "recovered" and ref.status == "recovered":
            d = value.value - ref.value
            return Difference(d, 100.0 * d / ref.value if ref.value > 0 else None)
        return Difference(None, None, f"not comparable ({value.status} vs Reference {ref.status})")
    if not (value.numeric and ref.numeric):
        return Difference(None, None, "not available")
    d = value.value - ref.value
    if metric.kind == "signed":
        return Difference(d, None, "no percentage for a signed change")
    if abs(ref.value) < metric.floor or ref.value == 0.0:
        return Difference(d, None, "no percentage: Reference value below the outcome floor")
    return Difference(d, 100.0 * d / ref.value)


# ------------------------------------------------------------------------------------------------ selection
@dataclass(frozen=True)
class ComparisonSet:
    experiments: Tuple[ES.SavedExperiment, ...]
    problems: Tuple[str, ...]                     # missing, corrupt or failed experiments (reported, never silently dropped)
    same_protocol: bool
    same_time_grid: bool
    identical_trajectories: bool
    reference_index: Optional[int]                # index of the Reference experiment, if present

    @property
    def ok(self) -> bool:
        return bool(self.experiments) and self.same_protocol


def build_set(ids: Sequence[str], store_dir=None) -> ComparisonSet:
    """Load the selected experiments (read-only) and check that they can be overlaid."""
    exps, problems = [], []
    for i in ids:
        try:
            e = ES.load_experiment(i, store_dir)
        except Exception as err:                       # corrupt or missing: reported
            problems.append(f"{i}: {err}")
            continue
        if not e.ok:
            problems.append(f"{i}: saved as a failed run ({'; '.join(e.meta['errors'])}); not plotted")
            continue
        exps.append(e)
    protos = {repr(sorted(e.meta["request"]["protocol"].items())) + repr(e.meta["request"]["sample_dt"]) for e in exps}
    same_protocol = len(protos) <= 1
    t0 = exps[0].result.series["t"] if exps else None
    same_grid = all(np.array_equal(e.result.series["t"], t0) for e in exps)
    hashes = {e.meta["record"].get("trajectory_hash_exact") for e in exps}
    ref = next((k for k, e in enumerate(exps) if e.meta["profile"]["kind"] == "reference"), None)
    return ComparisonSet(tuple(exps), tuple(problems), same_protocol, same_grid, len(exps) > 1 and len(hashes) == 1, ref)


def primary_batches(rows: Sequence[dict]) -> List[Tuple[str, List[str]]]:
    """Run-all batches that contain one completed primary experiment for each of the five profiles: (batch_id, ids)."""
    out = []
    for b in dict.fromkeys(r["batch_id"] for r in rows if r.get("batch_id")):
        members = {r["profile_key"]: r["id"] for r in rows if r.get("batch_id") == b and r["group"] == "primary"
                   and r["status"] == "completed"}
        if set(members) == set(PR.PRIMARY_KEYS):
            out.append((b, [members[k] for k in PR.PRIMARY_KEYS]))
    return out


def latest_primary(rows: Sequence[dict]) -> Tuple[List[str], List[str]]:
    """(ids, missing_profile_keys): the newest completed primary experiment of each primary profile (rows are newest first)."""
    ids, missing = [], []
    for k in PR.PRIMARY_KEYS:
        r = next((r for r in rows if r["profile_key"] == k and r["group"] == "primary" and r["status"] == "completed"), None)
        (ids.append(r["id"]) if r else missing.append(k))
    return ids, missing


def label(e: ES.SavedExperiment, with_time: bool = True) -> str:
    """Legend label: profile name, plus a short run stamp when needed to tell reruns of one profile apart."""
    name = e.meta["profile"]["name"]
    return f"{name} · {e.meta['run_started_utc'][5:16].replace('T', ' ')} UTC" if with_time else name


def labels(exps: Sequence[ES.SavedExperiment]) -> List[str]:
    """Labels for a set: the run stamp is added only for profiles that appear more than once."""
    keys = [e.meta["profile"]["key"] for e in exps]
    return [label(e, keys.count(k) > 1) for e, k in zip(exps, keys)]


# ------------------------------------------------------------------------------------------------ table and graph data
def comparison_rows(cs: ComparisonSet) -> List[dict]:
    """Long table: one row per (metric, experiment) with value, status and difference from the Reference experiment."""
    cat = metrics_catalogue()
    vals = [experiment_metrics(e) for e in cs.experiments]
    ref = vals[cs.reference_index] if cs.reference_index is not None else None
    rows = []
    for m in cat:
        for e, v in zip(cs.experiments, vals):
            d = difference(m, v[m.key], ref[m.key]) if ref is not None and e is not cs.experiments[cs.reference_index] else None
            rows.append({"metric": m.key, "label": m.label, "unit": m.unit, "source": m.source, "experiment_id": e.id,
                         "profile": e.meta["profile"]["name"], "status": v[m.key].status, "value": v[m.key].value,
                         "note": v[m.key].note,
                         "diff_from_reference": None if d is None else d.absolute,
                         "percent_diff_from_reference": None if d is None else d.percent,
                         "diff_note": "" if d is None else d.note})
    return rows


def graph_data(cs: ComparisonSet, names: Sequence[str]) -> List[dict]:
    """Long-format rows (experiment, variable, t, value) of the saved series behind a set of graphs."""
    out = []
    for e in cs.experiments:
        s = e.result.series
        for n in names:
            for tt, y in zip(s["t"], s[n]):
                out.append({"experiment_id": e.id, "profile": e.meta["profile"]["name"], "variable": n,
                            "t_h": float(tt), "value": float(y)})
    return out


def recovery_deviation(e: ES.SavedExperiment, v: str) -> Tuple[np.ndarray, np.ndarray, float]:
    """(t, |x - x_base| / s_x, tol / s_x) from the saved series and the saved recovery analysis of `e`."""
    pv = e.result.recovery["per_variable"][v]
    sx = pv["s_x"] if pv["s_x"] and pv["s_x"] > 0 else 1.0
    s = e.result.series
    return s["t"], np.abs(np.asarray(s[v]) - e.result.baseline[v]) / sx, pv["tol"] / sx

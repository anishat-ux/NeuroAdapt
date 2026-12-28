"""Circuit animation payload: maps engine trajectories to visual properties (Stage 4 Task 4).

Pure Python; no Streamlit. The animation computes NOTHING about the model. This module:
  * copies the engine's sampled trajectories (same time grid as the Plotly figures, so the playback cursor index means the
    same sample in both) for the variables the schematic shows;
  * attaches, for every animated property, a documented DISPLAY mapping  level = clip((x - lo) / (hi - lo), 0, 1);
  * `levels()` evaluates that mapping in Python (used by tests and as the reference the JavaScript drawing is checked against).

Mapping kinds (lo, hi):
  fraction  - variable is already a 0-1 fraction in the model: lo = 0, hi = 1.
  model     - bounded by model parameters: W in [W_min, W_max], U in [0, U_max], Ca in [0, phi_Ca], D in [1, 1 + A].
  shared    - unbounded normalized variable: lo/hi = min/max over BOTH conditions (and their baselines), so the two panels use
              one display scale. This is a display scale, not a concentration.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence

import numpy as np

from . import engine_bridge as eb  # noqa: F401  (puts the engine on sys.path)
from . import mathtext as MT
from . import variables as V

from neuroadapt_model.registry import REGISTRY  # noqa: E402


@dataclass(frozen=True)
class VisualProperty:
    id: str
    element: str  # what is drawn
    visual: str  # which visual property changes
    var: str  # engine variable (state or algebraic name)
    kind: str  # fraction | model | shared
    note: str = ""


PROPS: tuple = (
    VisualProperty("dopamine", "Dopamine input pathway (to D1 and D2)", "line width and brightness", "D", "model",
                   "lo = 1 (rest), hi = 1 + A (the model's ceiling during a pulse)"),
    VisualProperty("syn1", "Cortical synapse onto D1 population", "line thickness", "W1", "model", "[W_min, W_max]"),
    VisualProperty("syn2", "Cortical synapse onto D2 population", "line thickness", "W2", "model", "[W_min, W_max]"),
    VisualProperty("n1", "D1-type population", "fill intensity", "N1", "fraction", "normalized firing rate"),
    VisualProperty("n2", "D2-type population", "fill intensity", "N2", "fraction", "normalized firing rate"),
    VisualProperty("glut", "Glutamate cloud around the synapses", "opacity", "G", "shared"),
    VisualProperty("uptake", "Astrocyte uptake rim", "rim thickness", "U", "model", "[0, U_max]"),
    VisualProperty("calcium", "Astrocytic calcium glow (observational, no outgoing link)", "glow intensity", "Ca", "model",
                   "[0, phi_Ca]"),
    VisualProperty("nucleotide", "Nucleotide pool halo", "opacity", "Nu", "shared"),
    VisualProperty("adenosine", "Adenosine halo", "opacity", "Ad", "shared"),
    VisualProperty("a1", "Adenosine -> neurons (A1) links", "line width", "a1", "fraction", "A1 occupancy"),
    VisualProperty("y12", "Nucleotide -> microglia (P2Y12-type) link", "line width", "y12", "fraction"),
    VisualProperty("x7", "Nucleotide -> microglia (P2X7-type) link", "line width", "x7", "fraction",
                   "near 0 at rest (steep threshold, r7 not calibrated)"),
    VisualProperty("sensing", "Microglial surveillance processes", "process length", "Mp", "shared"),
    VisualProperty("reactivity", "Microglial body", "fill intensity", "Mr", "fraction", "reactive fraction"),
    VisualProperty("cytokine", "Cytokine ring around microglia", "opacity", "Cy", "shared"),
    VisualProperty("stress", "Stress gauge", "bar length", "S", "shared"),
    VisualProperty("reserve", "Repair-reserve gauge", "bar length", "R", "fraction"),
)
BY_ID: Dict[str, VisualProperty] = {p.id: p for p in PROPS}
VARIABLES: tuple = tuple(dict.fromkeys(p.var for p in PROPS))


def _param(result, name: str) -> float:
    """Parameter value used by a run: its recorded override, else the frozen default."""
    return float(result.record.get("model_overrides", {}).get(name, REGISTRY[name].default))


def _usable(r) -> bool:
    return r is not None and getattr(r, "ok", False) and "t" in r.series


def mapping_ranges(conditions: Sequence) -> Dict[str, List[float]]:
    """(lo, hi) per property id, shared by all conditions. `conditions` = usable RunResults with the same protocol."""
    runs = [r for r in conditions if _usable(r)]
    out: Dict[str, List[float]] = {}
    if not runs:
        return out
    A = float(dict(runs[0].request.protocol)["A"])
    for p in PROPS:
        if p.kind == "fraction":
            lo, hi = 0.0, 1.0
        elif p.var == "D":
            lo, hi = 1.0, 1.0 + A
        elif p.var in ("W1", "W2"):
            lo, hi = float(REGISTRY["W_min"].default), float(REGISTRY["W_max"].default)
        elif p.var == "U":
            lo, hi = 0.0, float(REGISTRY["U_max"].default)
        elif p.var == "Ca":
            lo, hi = 0.0, max(_param(r, "phi_Ca") for r in runs)
        else:  # shared display range over both conditions, including their baselines
            vals = []
            for r in runs:
                y = np.asarray(r.series[p.var], float)
                vals += [np.nanmin(y), np.nanmax(y)]
                if p.var in r.baseline:
                    vals.append(r.baseline[p.var])
            lo, hi = float(np.nanmin(vals)), float(np.nanmax(vals))
        out[p.id] = [lo, hi]
    return out


def level(x, lo: float, hi: float) -> np.ndarray:
    """Display level in [0, 1]; NaN stays NaN (drawn as 'no data'). A zero-width range gives 0."""
    x = np.asarray(x, float)
    if not hi > lo:
        return np.where(np.isfinite(x), 0.0, np.nan)
    return np.clip((x - lo) / (hi - lo), 0.0, 1.0)


def levels(payload: dict, cond: int) -> Dict[str, np.ndarray]:
    """Python evaluation of every property's display level for condition `cond` (reference for tests/JS)."""
    c = payload["conditions"][cond]
    if not c["ok"]:
        return {}
    out = {}
    for p in payload["props"]:
        raw = np.array([np.nan if v is None else v for v in c["raw"][p["var"]]], float)
        out[p["id"]] = level(raw, *p["range"])
    return out


def _clean(a) -> List[Optional[float]]:
    """JSON-safe floats at full precision; non-finite -> None."""
    return [float(v) if np.isfinite(v) else None for v in np.asarray(a, float)]


def build_payload(reference, altered=None, altered_error: str = "") -> dict:
    """Animation payload for one Explore run. `reference` is required; `altered` may be None (Reference-only run)."""
    if not _usable(reference):
        why = "; ".join(getattr(reference, "errors", []) or ["no Reference run"])
        return {"status": "unavailable", "reason": f"Reference run not available: {why}", "hash": "none"}
    t = np.asarray(reference.series["t"], float)
    runs = [reference] + ([altered] if _usable(altered) else [])
    issues = []
    if len(runs) == 2 and not np.array_equal(t, np.asarray(altered.series["t"], float)):
        runs, issues = [reference], ["altered run does not share the Reference time grid; altered panel disabled"]
    ranges = mapping_ranges(runs)
    conds = []
    for key, label, r in (("ref", "Reference", reference), ("alt", "Hypothetical altered", altered)):
        if r is None:
            conds.append({"key": key, "label": label, "ok": False,
                          "reason": altered_error or ("Select 'Hypothetical altered condition' and press Run "
                                                       "simulation to populate this panel.")})
            continue
        if not any(r is x for x in runs):
            conds.append({"key": key, "label": label, "ok": False,
                          "reason": "; ".join(getattr(r, "errors", []) or issues or ["not available"])})
            continue
        raw = {}
        for v in VARIABLES:
            if v in r.series and len(r.series[v]) == len(t):
                raw[v] = _clean(r.series[v])
            else:
                raw[v] = [None] * len(t)
                issues.append(f"{label}: {v} missing from the simulation output")
        conds.append({"key": key, "label": label, "ok": True, "condition": r.record.get("condition", label),
                      "end_state": r.end_class.get("label", "?"), "raw": raw,
                      "baseline": {v: r.baseline[v] for v in VARIABLES if v in r.baseline}})
    props = [{"id": p.id, "var": p.var, "element": p.element, "visual": p.visual, "kind": p.kind,
              "range": ranges.get(p.id, [0.0, 1.0]), "label": V.BY_NAME[p.var].label,
              "scale": V.BY_NAME[p.var].scale} for p in PROPS]
    proto = dict(reference.request.protocol)
    payload = {"status": "ok", "t": _clean(t), "eps": _clean(reference.series["eps"]),
               "pulses": [list(map(float, pq)) for pq in reference.pulses], "n_pulses": int(proto["n"]),
               "protocol": proto, "protocol_label": reference.request.protocol_label,
               "conditions": conds, "props": props, "issues": issues}
    payload["hash"] = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:16]
    return payload


def mapping_markdown() -> str:
    """Documentation of every animated property (written to app/docs/circuit_animation_mapping.md)."""
    L = ["# Circuit animation: visual property -> engine variable", "",
         "Generated from `app/core/circuit.py` by `app/tools/make_viz_docs.py`. The animation draws engine trajectories only; it "
         "contains no model equations and does not interpolate between samples. Each property's display level is "
         "`clip((x - lo) / (hi - lo), 0, 1)` with the range below. Levels are display scales, not concentrations or "
         "physical units. The schematic shows conceptual model populations, not anatomy.", "",
         "Time: the playback cursor indexes the same time grid as the Plotly figures. Pulse highlighting uses the engine's "
         "input indicator $\\varepsilon(t)$; pulse numbers come from the protocol.", "",
         "| element | visual property | engine variable | data source | display range |", "|---|---|---|---|---|"]
    rng = {"fraction": "[0, 1] (model fraction)", "shared": "min-max over both conditions and their baselines (shared scale)"}
    for p in PROPS:
        v = V.BY_NAME[p.var]
        r = rng.get(p.kind, p.note)
        if p.kind == "fraction" and p.note:
            r += f"; {p.note}"
        L.append(f"| {p.element} | {p.visual} | {v.label} (`{p.var}`) | {v.kind}: {v.source.split(';')[0]} | {r} |")
    L += ["", "Static elements (no variable): cortical input node, cell outlines, labels. The calcium glow has no outgoing link "
          "because Ca has no downstream effect at rho_A = 0. The dopamine pathway has no visual link to stress."]
    return MT.render("\n".join(L), block=False)   # bare identifiers (U_max, rho_A, eps(t) ...) become typeset symbols

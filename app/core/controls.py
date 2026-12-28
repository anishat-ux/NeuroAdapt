"""Explore Mode control catalogue: every control maps to exactly one engine parameter or protocol input.

Pure Python (no Streamlit). Ranges, units, scales and descriptions are read from the engine's parameter registry, so the
app cannot drift from the engine. Slider bounds are the registered sampling window (the exploratory range used in Stage 3).

Kinds
  protocol  - experimental input (the repeated dopamine-elevating pulse train); always adjustable.
  model     - model parameter; adjustable ONLY in a hypothetical altered condition. The Reference value is the frozen default.
Everything not listed here stays at its frozen default and is shown as fixed.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np

from . import engine_bridge as eb  # noqa: F401  (puts the engine on sys.path)
from . import mathtext as MT
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.scenarios import PRESETS, Scenario  # noqa: E402


@dataclass(frozen=True)
class Control:
    param: str  # engine name (registry key)
    group: str
    label: str
    kind: str  # 'protocol' | 'model'
    note: str = ""  # model-specific caveat shown next to the control

    @property
    def spec(self):
        return REGISTRY[self.param]

    @property
    def default(self) -> float:
        return float(self.spec.default)

    @property
    def bounds(self) -> Tuple[float, float]:
        lo, hi = self.spec.sample_range
        return float(lo), float(hi)

    @property
    def is_int(self) -> bool:
        return bool(self.spec.is_int)

    def options(self, n: int = 41) -> List[float]:
        """Discrete slider positions: log-spaced for log-scale parameters, linear otherwise.

        Always contains the default, every documented protocol value and every preset value for this parameter, so
        selecting a protocol or preset lands exactly on an allowed position.
        """
        lo, hi = self.bounds
        if self.is_int:
            return [float(v) for v in range(int(lo), int(hi) + 1)]
        if self.spec.scale == "log" and lo > 0:
            v = np.geomspace(lo, hi, n)
        else:
            v = np.linspace(lo, hi, n)
        grid = [float(f"{x:.4g}") for x in v]
        exact = [self.default] + _special_values().get(self.param, [])
        return sorted(set(grid) | set(float(x) for x in exact if lo <= x <= hi))


DOPAMINE_NOTE = MT.render("In the current model configuration dopamine is net protective (via the D2 term); larger amplitude lowers "
                 "later glutamate and stress peaks. Model result, not a biological conclusion.")
CA_NOTE = MT.render("With the contested astrocyte-to-nucleotide coupling switched off ([[rho_A]] $= 0$, frozen default), astrocytic calcium "
           "does not feed back on any other variable: these controls change the [[Ca]] trace only.")

CONTROLS: Tuple[Control, ...] = (
    # experimental inputs (protocol)
    Control("A", "Dopamine-related input", "Pulse amplitude A (x baseline)", "protocol", DOPAMINE_NOTE),
    Control("tau_p", "Dopamine-related input", "Pulse duration tau_p (h)", "protocol"),
    Control("n", "Repeated input", "Number of pulses n", "protocol"),
    Control("T_int", "Repeated input", "Interval between pulse onsets T_int (h)", "protocol"),
    Control("T_rec", "Repeated input", "Recovery period after last pulse T_rec (h)", "protocol"),
    # model parameters (hypothetical altered condition only)
    Control("V_G", "Astrocytic glutamate uptake", "Maximal uptake V_G (1/h)", "model"),
    Control("K_G", "Astrocytic glutamate uptake", "Uptake half-saturation K_G", "model"),
    Control("phi_Ca", "Astrocytic calcium response", "Calcium response gain phi_Ca", "model", CA_NOTE),
    Control("tau_Ca", "Astrocytic calcium response", "Calcium time constant tau_Ca (h)", "model", CA_NOTE),
    Control("a_N", "Purinergic signaling", "Activity-dependent nucleotide release a_N (1/h)", "model"),
    Control("k_E", "Purinergic signaling", "Nucleotide -> adenosine conversion k_E (1/h)", "model"),
    Control("k_Ad", "Purinergic signaling", "Adenosine clearance k_Ad (1/h)", "model"),
    Control("r7", "Purinergic signaling", "P2X7/P2Y12 threshold ratio r7 (normalized, not calibrated)", "model"),
    Control("s_M", "Microglial state", "Microglial nucleotide sensing s_M", "model"),
    Control("k_X7", "Microglial state", "P2X7-type drive to reactivity k_X7 (1/h)", "model"),
    Control("k_Cy", "Microglial state", "Cytokine feedback to reactivity k_Cy (1/h)", "model"),
    Control("k_off", "Microglial state", "Reactivity decay k_off (1/h)", "model"),
    Control("eta1", "Synaptic plasticity", "D1-type plasticity rate eta1 (1/h)", "model"),
    Control("eta2", "Synaptic plasticity", "D2-type plasticity rate eta2 (1/h)", "model"),
    Control("kappa1", "Synaptic plasticity", "D1 potentiation gain kappa1", "model"),
    Control("lambda2", "Synaptic plasticity", "D2 depression gain lambda2", "model"),
)
BY_PARAM: Dict[str, Control] = {c.param: c for c in CONTROLS}
GROUPS: Tuple[str, ...] = tuple(dict.fromkeys(c.group for c in CONTROLS))
MODEL_CONTROL_PARAMS = frozenset(c.param for c in CONTROLS if c.kind == "model")
assert MODEL_CONTROL_PARAMS == eb.ADJUSTABLE_MODEL_PARAMS, "control catalogue and bridge whitelist disagree"
PROTOCOL_CONTROL_PARAMS = frozenset(c.param for c in CONTROLS if c.kind == "protocol")

#: Which computed variables each control group acts on most directly (used to show that a control has an effect).
GROUP_VARIABLES: Dict[str, Tuple[str, ...]] = {
    "Dopamine-related input": ("D", "N1", "N2"),
    "Repeated input": ("D", "S", "U"),
    "Astrocytic glutamate uptake": ("G", "U"),
    "Astrocytic calcium response": ("Ca",),
    "Purinergic signaling": ("Nu", "Ad", "x7"),
    "Microglial state": ("Mr", "Cy"),
    "Synaptic plasticity": ("W1", "W2"),
}


def preset_values(preset: str, direction: Optional[str] = None) -> Dict[str, float]:
    """Absolute parameter values of an engine glial preset (G1-G4) applied to the Reference defaults."""
    mult = Scenario(preset, direction).multipliers()
    return {k: float(REGISTRY[k].default) * m for k, m in mult.items()}


def preset_label(preset: str) -> str:
    names, _, direction, label = PRESETS[preset]
    return MT.render(f"{preset}: {label}, default direction '{direction}'")


def fixed_parameters(overrides: Dict[str, float]) -> List[dict]:
    """Table rows for every model parameter: adjustable or fixed, Reference value, value used in this run."""
    rows = []
    for name, s in REGISTRY.items():
        if s.section != "model":
            continue
        adj = name in MODEL_CONTROL_PARAMS or name == "M"
        # scientific name first (the engine registry's own definition, with display names applied), symbol second
        rows.append({"parameter": MT.description(name), "symbol": name,
                     "status": "adjustable (altered condition)" if adj else "fixed (frozen default)",
                     "Reference value": s.default, "value in this run": overrides.get(name, s.default),
                     "unit": s.unit})
    return rows


GLIAL_PRESETS: Tuple[str, ...] = ("G1", "G2", "G3", "G4")
M_OPTIONS: Tuple[float, ...] = tuple(float(round(x, 2)) for x in np.arange(-1.0, 1.0001, 0.05))


def _special_values() -> Dict[str, List[float]]:
    """Exact values that sliders must offer: documented protocol values and glial-preset values (both directions)."""
    out: Dict[str, List[float]] = {}
    for p in eb.named_protocols():
        for k, v in p.values.items():
            out.setdefault(k, []).append(float(v))
    for pre in GLIAL_PRESETS:
        for d in ("reduce", "increase"):
            for k, v in preset_values(pre, d).items():
                out.setdefault(k, []).append(v)
    return out


def request_from_values(protocol_values: Dict[str, float], model_values: Dict[str, float], M: float, altered: bool,
                        protocol_label: str = "custom") -> eb.RunRequest:
    """Build the engine request from UI values. In Reference mode model values and M_bias are ignored (frozen)."""
    proto = {k: (int(v) if BY_PARAM[k].is_int else float(v)) for k, v in protocol_values.items()}
    unknown = set(proto) - PROTOCOL_CONTROL_PARAMS
    if unknown:
        raise KeyError(f"not a protocol control: {sorted(unknown)}")
    if not altered:
        return eb.RunRequest(protocol=tuple(sorted(proto.items())), protocol_label=protocol_label)
    ov = tuple(sorted((k, float(v)) for k, v in model_values.items() if float(v) != BY_PARAM[k].default))
    return eb.RunRequest(protocol=tuple(sorted(proto.items())), protocol_label=protocol_label, M=float(M), overrides=ov)


def matching_protocol(protocol_values: Dict[str, float]) -> str:
    """Name of the documented protocol these values equal, else 'custom'."""
    for p in eb.named_protocols():
        if all(float(protocol_values.get(k, np.nan)) == float(v) for k, v in p.values.items()):
            return p.key
    return "custom"

"""Hypothetical glial-parameter perturbations (G1-G5) and the 2x2 condition builder.

IMPORTANT. The presets below are HYPOTHETICAL PARAMETER PERTURBATIONS used for what-if
exploration. They are NOT established bipolar-disorder profiles. Their magnitudes
(default x1/0.7 or x1.5) are exploratory amplifications and are NOT derived from
transcriptomic effect sizes. Their default direction is a labelled modelling hypothesis,
and every preset can be run in either direction. `M_bias` is an abstract circuit-bias
parameter, not a measured bipolar-disorder feature.

2x2 design (the same protocol in all four cells):
    c00  Reference M_bias, Reference glia
    c10  Altered   M_bias, Reference glia
    c01  Reference M_bias, Altered   glia
    c11  Altered   M_bias, Altered   glia
The altered cells may recover faster, slower, equally, or transition into a persistent
state; no direction is imposed.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from .params import make_model_params, replace_params

# preset -> (parameters scaled, default ratio >= 1, default hypothesised direction, label)
PRESETS = {
    "G1": (("V_G",), 1.0 / 0.7, "reduce", "astrocytic glutamate-uptake capacity (V_G)"),
    "G2": (("k_X7", "k_Cy"), 1.5, "increase", "microglial inflammatory sensitivity (k_X7, k_Cy)"),
    "G3": (("s_M",), 1.0 / 0.7, "reduce", "microglial nucleotide sensing (s_M)"),
    "G4": (("phi_Ca",), 1.5, "increase", "astrocytic calcium response gain (phi_Ca)"),
    "G5": ((), 1.0, "custom", "user-defined combination (custom multipliers)"),
}

DISCLAIMER = ("Hypothetical parameter perturbation; not an established bipolar disorder "
              "profile and not derived from transcriptomic effect sizes.")


@dataclass(frozen=True)
class Scenario:
    """A glial perturbation: parameter multipliers relative to the Reference set."""

    preset: str = "G1"
    direction: Optional[str] = None  # 'reduce' | 'increase' (None = the preset's default)
    magnitude: Optional[float] = None  # ratio >= 1 (None = the preset's default)
    custom: Optional[Dict[str, float]] = None  # multipliers for G5 (or extra ones)

    def multipliers(self) -> Dict[str, float]:
        if self.preset not in PRESETS:
            raise ValueError(f"unknown preset {self.preset!r}")
        names, ratio0, dir0, _ = PRESETS[self.preset]
        out: Dict[str, float] = {}
        if names:
            ratio = self.magnitude if self.magnitude is not None else ratio0
            if ratio < 1.0:
                raise ValueError("magnitude is a ratio >= 1 (the direction sets the sign)")
            direction = self.direction or dir0
            if direction not in ("reduce", "increase"):
                raise ValueError("direction must be 'reduce' or 'increase'")
            m = 1.0 / ratio if direction == "reduce" else ratio
            out = {n: m for n in names}
        for k, v in (self.custom or {}).items():
            out[k] = float(v)
        return out

    def describe(self) -> str:
        label = PRESETS[self.preset][3]
        mult = ", ".join(f"{k} x{v:.4g}" for k, v in self.multipliers().items()) or "none"
        return f"{self.preset}: {label}; multipliers: {mult}. {DISCLAIMER}"


def apply_scenario(mp, scenario: Optional[Scenario]):
    """Multiply the named parameters. Out-of-range results are caught later by check_params."""
    if scenario is None:
        return mp
    changes = {}
    for k, m in scenario.multipliers().items():
        v = getattr(mp, k)
        if v is None:
            raise ValueError(f"cannot scale unset parameter {k}")
        changes[k] = v * m
    return replace_params(mp, **changes)


@dataclass
class Condition:
    """One experimental condition: parameters, own baseline, and provenance."""

    name: str
    mp: object
    M: float
    scenario: Optional[Scenario]
    baseline_result: object  # baseline.ConditionBaselineResult

    @property
    def baseline(self):
        return self.baseline_result.baseline


CELLS = ("c00", "c10", "c01", "c11")
CELL_LABELS = {
    "c00": "Reference M_bias / Reference glia",
    "c10": "Altered M_bias / Reference glia",
    "c01": "Reference M_bias / Altered glia",
    "c11": "Altered M_bias / Altered glia",
}


def build_condition(ref_mp, cal, name: str, M: Optional[float] = None,
                    scenario: Optional[Scenario] = None, **solve_kwargs) -> Condition:
    """Build a condition from the Reference parameter set.

    The derived constants stay those of the REFERENCE calibration (`cal.derived`); the
    condition's own no-input baseline is solved numerically (see baseline.solve_condition_baseline).
    """
    from .baseline import solve_condition_baseline

    mp = apply_scenario(ref_mp, scenario)
    Mval = ref_mp.M if M is None else float(M)
    mp = replace_params(mp, M=Mval)
    res = solve_condition_baseline(ref_mp, cal, mp, **solve_kwargs)
    return Condition(name=name, mp=mp, M=Mval, scenario=scenario, baseline_result=res)


def build_2x2(ref_mp, cal, M_alt: float, scenario: Scenario, **solve_kwargs) -> Dict[str, Condition]:
    """The four cells of the 2x2 design from one Reference calibration."""
    spec = {
        "c00": (ref_mp.M, None),
        "c10": (M_alt, None),
        "c01": (ref_mp.M, scenario),
        "c11": (M_alt, scenario),
    }
    return {
        cell: build_condition(ref_mp, cal, CELL_LABELS[cell], M=M, scenario=sc, **solve_kwargs)
        for cell, (M, sc) in spec.items()
    }

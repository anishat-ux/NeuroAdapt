"""Typed parameter containers and load-time constraint checks.

`ModelParams` is generated from the registry so that the dataclass and the registry can
never drift apart. `check_params` REPORTS every violated constraint; it never clamps a
value silently. Constraints that need the Reference baseline (xi <= 1, a_0 >= 0,
C_S >= Cy0, N_S >= Nbar0) live in `baseline.py`.
"""

from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field, make_dataclass
from typing import Optional

from .registry import MODEL_NAMES, PROTOCOL_NAMES, REGISTRY, SWITCH_ON_VALUES, defaults

#: Smoothing constant of the positive part [x]+ = x^2/(x+EPS_S) (model constant, E8/E9/E11).
EPS_S = 0.01

#: Reference baseline anchor for neuronal firing rate (N1_0 = N2_0).
N_BASE_REF = 0.2


# --------------------------------------------------------------------------------------
# Model parameters
# --------------------------------------------------------------------------------------
def _model_fields():
    out = []
    for name in MODEL_NAMES:
        spec = REGISTRY[name]
        typ = Optional[float] if spec.default is None else float
        out.append((name, typ, field(default=spec.default)))
    return out


def _k_a2a_m_eff(self) -> float:
    """Effective microglial A2A half-activation (defaults to the neuronal K_A2A)."""
    return self.K_A2A if self.K_A2A_m is None else self.K_A2A_m


def _k_7(self) -> float:
    """Normalized P2X7-type half-activation K_7 = r7 * K_12 (NOT a concentration)."""
    return self.r7 * self.K_12


ModelParams = make_dataclass(
    "ModelParams",
    _model_fields(),
    frozen=True,
    namespace={
        "K_A2A_m_eff": property(_k_a2a_m_eff),
        "K_7": property(_k_7),
        "__doc__": (
            "All model parameters (registry section 'model'). Every default is an "
            "EXPLORATORY placeholder unless the evidence registry says otherwise."
        ),
    },
)


def make_model_params(overrides: Optional[dict] = None) -> "ModelParams":
    """Build ModelParams from defaults plus overrides (unknown names raise KeyError)."""
    values = {n: REGISTRY[n].default for n in MODEL_NAMES}
    for k, v in (overrides or {}).items():
        if k not in values:
            raise KeyError(f"Unknown model parameter: {k!r}")
        values[k] = v
    return ModelParams(**values)


# --------------------------------------------------------------------------------------
# Protocol
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Protocol:
    """Repeated-input protocol (generic dopamine-elevating pulse train; no substance)."""

    A: float = 2.0
    tau_p: float = 0.5
    T_int: float = 24.0
    n: int = 5
    T_rec: float = 168.0
    lead_in: float = 24.0

    @property
    def t0(self) -> float:
        """Onset of the first pulse (after the no-input lead-in)."""
        return self.lead_in

    def onsets(self):
        return [self.t0 + k * self.T_int for k in range(int(self.n))]

    @property
    def t_last_end(self) -> float:
        """End of the last pulse, t_L."""
        return self.t0 + (int(self.n) - 1) * self.T_int + self.tau_p

    @property
    def t_end(self) -> float:
        """End of the run, t_L + T_rec."""
        return self.t_last_end + self.T_rec


def make_protocol(overrides: Optional[dict] = None) -> Protocol:
    values = {n: REGISTRY[n].default for n in PROTOCOL_NAMES}
    for k, v in (overrides or {}).items():
        if k not in values:
            raise KeyError(f"Unknown protocol parameter: {k!r}")
        values[k] = v
    values["n"] = int(values["n"])
    return Protocol(**values)


# --------------------------------------------------------------------------------------
# Analysis and solver settings
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class AnalysisSettings:
    """Outcome-analysis settings (documented, provisional, flagged for review)."""

    w: float = 2.0  # peak window after pulse offset (h)
    T_conf: float = 24.0  # recovery confirmation interval (h)
    f_rec: float = 0.05  # recovery tolerance fraction (primary); also 0.01, 0.10
    f_rec_set: tuple = (0.01, 0.05, 0.10)
    f_band: float = 0.05  # neutral-band fraction (primary, provisional)
    f_band_set: tuple = (0.01, 0.05, 0.10)
    peak_floor: float = 1e-3  # floor for peak ratios
    quiescent_Mr_max: float = 0.05  # baseline Mr0 below this is "quiescent"
    scale_mode: str = "peak_excursion"  # or "characteristic"
    required_recovery: tuple = ("G", "S", "U", "W1", "W2", "Mr", "Cy")
    #: absolute recovery floors (provisional; flagged for review)
    floors: dict = field(
        default_factory=lambda: {
            "G": 1e-3, "S": 1e-3, "U": 1e-3, "W1": 1e-3, "W2": 1e-3,
            "Mr": 1e-4, "Cy": 1e-4,
        }
    )
    #: absolute floors Y_floor for outcome comparisons (provisional; flagged for review)
    outcome_floors: dict = field(
        default_factory=lambda: {
            "peak_N": 1e-3, "peak_G": 1e-3, "S_peak": 1e-3, "S_AUC": 1e-2, "D_W": 1e-3,
            "residual": 1e-3, "recovery_time": 0.5,
        }
    )
    grid_dt: float = 0.05  # h, dense grid for integrals, W deviations, recovery scanning
    peak_dt: float = 0.005  # h, fine grid inside peak-response windows


@dataclass(frozen=True)
class SolverSettings:
    """Solver settings. Tolerances are PROVISIONAL until the Task 9 convergence study."""

    method: str = "Radau"
    rtol: float = 1e-8
    atol: float = 1e-10
    seed: int = 0


# --------------------------------------------------------------------------------------
# Constraint checking (reports, never clamps)
# --------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Violation:
    severity: str  # 'error' | 'warning' | 'info'
    code: str
    message: str

    def __str__(self) -> str:
        return f"[{self.severity}] {self.code}: {self.message}"


def check_params(
    mp,
    protocol: Protocol,
    analysis: Optional[AnalysisSettings] = None,
    persistent_plasticity: bool = False,
) -> list:
    """Return the list of violated constraints (empty list = all satisfied)."""
    analysis = analysis or AnalysisSettings()
    out: list = []

    # Hard-range checks for every parameter.
    for name in MODEL_NAMES:
        spec = REGISTRY[name]
        val = getattr(mp, name)
        if val is None:
            continue
        lo, hi = spec.hard_range
        if not (lo <= val <= hi):
            out.append(Violation("error", "range", f"{name}={val} outside hard range [{lo}, {hi}]"))
        else:
            slo, shi = spec.sample_range
            if not (slo <= val <= shi):
                out.append(Violation("info", "outside_sampling_range",
                                     f"{name}={val} outside default sampling window [{slo}, {shi}] "
                                     "(structural variant)"))
    for name in PROTOCOL_NAMES:
        spec = REGISTRY[name]
        val = getattr(protocol, name)
        lo, hi = spec.hard_range
        if not (lo <= val <= hi):
            out.append(Violation("error", "range", f"{name}={val} outside hard range [{lo}, {hi}]"))

    # Protocol constraints.
    if protocol.T_int < protocol.tau_p + analysis.w:
        out.append(Violation("error", "T_int", f"T_int={protocol.T_int} < tau_p + w = {protocol.tau_p + analysis.w}"))
    if not protocol.T_rec > analysis.T_conf:
        out.append(Violation("error", "T_rec", f"T_rec={protocol.T_rec} must exceed T_conf={analysis.T_conf}"))
    if protocol.T_rec < 48.0:
        out.append(Violation("error", "T_rec_min", f"T_rec={protocol.T_rec} below the 48 h minimum"))
    if int(protocol.n) != protocol.n or protocol.n < 1:
        out.append(Violation("error", "n", f"n={protocol.n} must be a positive integer"))

    # Receptor ordering.
    if not mp.K_A2A > mp.K_A1:
        out.append(Violation("error", "K_A2A", "K_A2A must exceed K_A1 (A1 is the higher-affinity receptor)"))
    if not mp.K_A2A_m_eff > mp.K_A1:
        out.append(Violation("warning", "K_A2A_m", "K_A2A_m should exceed K_A1"))

    # Gamma > 0 over the full range of a2a_m in [0, 1) (E6).
    a2a_m0 = 1.0 / (mp.K_A2A_m_eff + 1.0)
    if mp.gamma_A2A >= 0:
        gamma_min = 1.0 - mp.gamma_A2A * a2a_m0
    else:
        gamma_min = 1.0 + mp.gamma_A2A * (1.0 - a2a_m0)
    if not gamma_min > 0:
        out.append(Violation("error", "Gamma", f"Gamma can reach {gamma_min:.4g} <= 0 (E6 positivity)"))

    # Bound-invariance conditions.
    if not mp.U_max >= 1.0:
        out.append(Violation("error", "U_max", "U_max must be >= 1 (U in [0, U_max])"))
    if not (mp.W_min <= 1.0 <= mp.W_max):
        out.append(Violation("error", "W_bounds", "need W_min <= 1 <= W_max"))
    if not mp.k_Rg > 0:
        out.append(Violation("error", "k_Rg", "k_Rg must be > 0 (R lower bound R_lo > 0)"))
    if not mp.iota_C > -1.0:
        out.append(Violation("error", "iota_C", "iota_C must exceed -1 (g_C > 0)"))
    if not mp.G_S >= 1.0:
        out.append(Violation("error", "G_S", "G_S must be >= 1 so that S0 = 0 at baseline"))
    if not (0.0 <= mp.w_D <= 1.0):
        out.append(Violation("error", "w_D", "w_D must lie in [0, 1]"))
    if mp.mu_g > 0.5 or mp.mu_c > 1.0:
        out.append(Violation("error", "mu", "need mu_g <= 0.5 and mu_c <= 1 so that u >= 0"))

    # Persistent plasticity rule (corrections E).
    inv = (mp.inv_tau_W1, mp.inv_tau_W2)
    if persistent_plasticity:
        if any(v != 0.0 for v in inv):
            out.append(Violation("error", "persistent", "persistent-plasticity variant requires 1/tau_W = 0 for both pools"))
        else:
            out.append(Violation("info", "persistent",
                                 "1/tau_W = 0: marginally stable, non-unique no-input equilibrium for W"))
    else:
        if any(v <= 0.0 for v in inv):
            out.append(Violation("error", "inv_tau_W", "primary configuration requires strictly positive 1/tau_W"))

    return out


def errors(violations) -> list:
    """Filter to error-severity violations."""
    return [v for v in violations if v.severity == "error"]


def apply_switches(overrides: dict, rho_A_on: bool = False, psi2_on: bool = False) -> dict:
    """Return overrides with the contested-mechanism switches applied.

    A switch only sets the 'on' value when the parameter was not explicitly overridden.
    """
    out = dict(overrides)
    if rho_A_on:
        out.setdefault("rho_A", SWITCH_ON_VALUES["rho_A"])
    if psi2_on:
        out.setdefault("psi2", SWITCH_ON_VALUES["psi2"])
    return out


def replace_params(mp, **changes):
    """Return a copy of ModelParams with the given fields replaced."""
    return dataclasses.replace(mp, **changes)

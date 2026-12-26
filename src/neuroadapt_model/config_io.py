"""Model configuration format (YAML) with strict validation and a canonical hash.

A config contains: reference parameter overrides, contested-mechanism switches,
protocol, analysis settings, solver settings, an optional condition list, and a seed.
Unknown keys are REJECTED. Constraint violations are collected and raised together as a
`ConfigError`; nothing is silently clamped. The format is intended to be reused
unchanged by the later Streamlit application.

NOTE: A config describes exploratory model settings. Loading a config never implies the
parameter values are empirically supported.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml

from .params import (
    AnalysisSettings,
    ModelParams,
    Protocol,
    SolverSettings,
    Violation,
    apply_switches,
    check_params,
    errors,
    make_model_params,
    make_protocol,
)
from .registry import MODEL_NAMES, PROTOCOL_NAMES

CONFIG_VERSION = 1
SCENARIO_PRESETS = ("G1", "G2", "G3", "G4", "G5")
_TOP_KEYS = {
    "config_version", "name", "description", "parameters", "protocol", "switches",
    "persistent_plasticity", "conditions", "analysis", "solver", "seed",
}
_SWITCH_KEYS = {"rho_A", "psi2"}
_CONDITION_KEYS = {"name", "parameters", "scenario"}
_SCENARIO_KEYS = {"preset", "direction", "magnitude", "custom"}


class ConfigError(ValueError):
    """Raised when a configuration is invalid. Carries the full violation list."""

    def __init__(self, violations):
        self.violations = list(violations)
        super().__init__("Invalid configuration:\n  " + "\n  ".join(str(v) for v in self.violations))


@dataclass(frozen=True)
class Config:
    name: str
    model: object  # ModelParams
    protocol: Protocol
    analysis: AnalysisSettings
    solver: SolverSettings
    switches: dict
    persistent_plasticity: bool
    conditions: tuple
    description: str = ""
    violations: tuple = ()  # non-error findings (info/warning)


# --------------------------------------------------------------------------------------
# Resolution to a plain dict (used for hashing and saving)
# --------------------------------------------------------------------------------------
def _plain(obj):
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {k: _plain(v) for k, v in dataclasses.asdict(obj).items()}
    if isinstance(obj, dict):
        return {k: _plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_plain(v) for v in obj]
    return obj


def resolved_dict(cfg: Config) -> dict:
    """Fully resolved configuration (every parameter explicit)."""
    return {
        "config_version": CONFIG_VERSION,
        "name": cfg.name,
        "description": cfg.description,
        "parameters": _plain(cfg.model),
        "protocol": _plain(cfg.protocol),
        "switches": dict(cfg.switches),
        "persistent_plasticity": bool(cfg.persistent_plasticity),
        "conditions": _plain(list(cfg.conditions)),
        "analysis": _plain(cfg.analysis),
        "solver": {k: v for k, v in _plain(cfg.solver).items()},
        "seed": cfg.solver.seed,
    }


def canonical_json(obj) -> str:
    """Deterministic JSON (sorted keys, no whitespace, NaN forbidden)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def config_hash(cfg: Config) -> str:
    """SHA-256 of the canonical resolved configuration (for reproducibility records)."""
    payload = resolved_dict(cfg)
    payload.pop("description", None)  # the description does not affect results
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------------------
def _reject_unknown(d: dict, allowed: set, where: str, viol: list) -> None:
    for k in d:
        if k not in allowed:
            viol.append(Violation("error", "unknown_key", f"unknown key {k!r} in {where}"))


def _check_numeric(d: dict, names, where: str, viol: list) -> None:
    for k, v in d.items():
        if k in names and v is not None and (isinstance(v, bool) or not isinstance(v, (int, float))):
            viol.append(Violation("error", "type", f"{where}.{k} must be numeric, got {type(v).__name__}"))


def _parse_conditions(raw, viol: list) -> tuple:
    out = []
    for i, c in enumerate(raw or []):
        if not isinstance(c, dict):
            viol.append(Violation("error", "type", f"conditions[{i}] must be a mapping"))
            continue
        _reject_unknown(c, _CONDITION_KEYS, f"conditions[{i}]", viol)
        params = c.get("parameters", {}) or {}
        for k in params:
            if k not in MODEL_NAMES:
                viol.append(Violation("error", "unknown_key", f"unknown parameter {k!r} in conditions[{i}]"))
        _check_numeric(params, MODEL_NAMES, f"conditions[{i}].parameters", viol)
        sc = c.get("scenario")
        if sc is not None:
            _reject_unknown(sc, _SCENARIO_KEYS, f"conditions[{i}].scenario", viol)
            if sc.get("preset") is not None and sc["preset"] not in SCENARIO_PRESETS:
                viol.append(Violation("error", "preset", f"unknown scenario preset {sc['preset']!r}"))
            if sc.get("direction") not in (None, "reduce", "increase"):
                viol.append(Violation("error", "direction", "scenario.direction must be 'reduce' or 'increase'"))
            for k in (sc.get("custom") or {}):
                if k not in MODEL_NAMES:
                    viol.append(Violation("error", "unknown_key", f"unknown parameter {k!r} in scenario.custom"))
        out.append({"name": c.get("name", f"condition_{i}"), "parameters": dict(params),
                    "scenario": dict(sc) if sc else None})
    return tuple(out)


def parse_config(raw: dict, strict: bool = True) -> Config:
    """Build a Config from a parsed YAML mapping. Raises ConfigError on any error."""
    viol: list = []
    if not isinstance(raw, dict):
        raise ConfigError([Violation("error", "type", "top level of the config must be a mapping")])
    _reject_unknown(raw, _TOP_KEYS, "top level", viol)
    if raw.get("config_version", CONFIG_VERSION) != CONFIG_VERSION:
        viol.append(Violation("error", "version", f"unsupported config_version {raw.get('config_version')!r}"))

    params = dict(raw.get("parameters") or {})
    proto = dict(raw.get("protocol") or {})
    switches = dict(raw.get("switches") or {})
    # YAML 1.1 reads unquoted on/off as booleans; normalise them to 'on'/'off'.
    switches = {k: ("on" if v is True else "off" if v is False else v) for k, v in switches.items()}
    for k in params:
        if k not in MODEL_NAMES:
            viol.append(Violation("error", "unknown_key", f"unknown model parameter {k!r}"))
    for k in proto:
        if k not in PROTOCOL_NAMES:
            viol.append(Violation("error", "unknown_key", f"unknown protocol parameter {k!r}"))
    _check_numeric(params, MODEL_NAMES, "parameters", viol)
    _check_numeric(proto, PROTOCOL_NAMES, "protocol", viol)
    _reject_unknown(switches, _SWITCH_KEYS, "switches", viol)
    for k, v in switches.items():
        if v not in ("on", "off"):
            viol.append(Violation("error", "switch", f"switches.{k} must be 'on' or 'off'"))

    analysis_raw = dict(raw.get("analysis") or {})
    solver_raw = dict(raw.get("solver") or {})
    a_fields = {f.name for f in dataclasses.fields(AnalysisSettings)}
    s_fields = {f.name for f in dataclasses.fields(SolverSettings)}
    _reject_unknown(analysis_raw, a_fields, "analysis", viol)
    _reject_unknown(solver_raw, s_fields, "solver", viol)

    persistent = bool(raw.get("persistent_plasticity", False))
    conditions = _parse_conditions(raw.get("conditions"), viol)

    if any(v.severity == "error" for v in viol):
        raise ConfigError(viol)

    params = apply_switches(params, rho_A_on=switches.get("rho_A") == "on",
                            psi2_on=switches.get("psi2") == "on")
    if persistent:
        params.setdefault("inv_tau_W1", 0.0)
        params.setdefault("inv_tau_W2", 0.0)
    mp = make_model_params(params)
    protocol = make_protocol(proto)
    for key in ("f_rec_set", "f_band_set", "required_recovery"):
        if key in analysis_raw:
            analysis_raw[key] = tuple(analysis_raw[key])
    analysis = AnalysisSettings(**analysis_raw)
    solver = SolverSettings(**{**solver_raw, **({"seed": raw["seed"]} if "seed" in raw else {})})

    found = check_params(mp, protocol, analysis, persistent_plasticity=persistent)
    if errors(found):
        raise ConfigError(found)

    return Config(
        name=str(raw.get("name", "unnamed")),
        description=str(raw.get("description", "")),
        model=mp,
        protocol=protocol,
        analysis=analysis,
        solver=solver,
        switches={"rho_A": switches.get("rho_A", "off"), "psi2": switches.get("psi2", "off")},
        persistent_plasticity=persistent,
        conditions=conditions,
        violations=tuple(found),
    )


def load_config(path) -> Config:
    """Load and validate a YAML configuration file."""
    with open(path, "r", encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    return parse_config(raw)


def save_config(cfg: Config, path) -> None:
    """Write the fully resolved configuration as YAML (round-trips to the same hash)."""
    d = resolved_dict(cfg)
    # Avoid re-applying switches on reload: write explicit values and keep switches 'as set'.
    with open(path, "w", encoding="utf-8") as fh:
        yaml.safe_dump(d, fh, sort_keys=False)

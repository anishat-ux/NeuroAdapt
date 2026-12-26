"""Bridge between the NeuroAdapt engine (single source of truth) and the presentation layer.

This module contains NO equations and NO Streamlit code. It:
  * puts `neuroadapt/src` on the import path and loads the frozen Reference configuration;
  * calibrates the Reference once (cached);
  * exposes the documented protocols (from `experiments/experiment_protocols.json`);
  * validates a run request with the engine's own constraint checker;
  * calls the engine (`simulate`, `compute_outcomes`, `classify_end`) and returns plain arrays + a
    reproducibility record that Plotly figures, the animation and CSV export can all consume.

Invalid inputs never raise into the UI: they come back as `RunResult(ok=False, errors=[...])`.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]  # .../neuroadapt
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import neuroadapt_model  # noqa: E402
from neuroadapt_model.algebra import Algebraics, algebraics  # noqa: E402
from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.equilibria import classify_end  # noqa: E402
from neuroadapt_model.outcomes import compute_outcomes, flatten  # noqa: E402
from neuroadapt_model.baseline import solve_condition_baseline  # noqa: E402
from neuroadapt_model.params import check_params, errors, make_protocol, replace_params  # noqa: E402
from neuroadapt_model.simulate import simulate  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

CONFIG_PATH = ROOT / "configs" / "reference.yaml"
PROTOCOLS_PATH = ROOT / "experiments" / "experiment_protocols.json"
FROZEN_HASHES_PATH = ROOT / "docs" / "frozen_source_hashes.txt"
PRESERVED_RECORD_PATH = ROOT / "experiments" / "Reference_five_pulse_persistent_state.json"
FROZEN_CONFIG_HASH = "57c5fec3b47f18f3bc6e0df3dd7b0d261dfa1d9d6d1c0390f0b1c6c65e5cdaf6"

#: Algebraic (non-state) quantities exported alongside the 12 states. Names are engine field names.
ALGEBRAIC_OUTPUTS: Tuple[str, ...] = ("N1", "N2", "Nbar", "I1", "I2", "e1", "e2", "s_DA", "a1", "a2a_n", "y12", "x7",
                                      "Mp", "c_hat", "S_hat", "u")

#: Protocol hierarchy fixed by the user for Stage 4 (based on Reference results only).
PROTOCOL_ORDER = (
    ("A-secondary", "Experiment_A_secondary", "Primary demonstration",
     "Reference peak stress response about 108 times the outcome floor."),
    ("A", "Experiment_A", "Secondary experiment",
     "Limitation: Reference peak stress response only about 2.3 times the outcome floor."),
    ("B", "Experiment_B", "Structural experiment",
     "Reproduces Reference_five_pulse_persistent_state (bistability). Not a typical biological response."),
)
PROTOCOL_KEYS = ("n", "A", "T_int", "tau_p", "T_rec")

#: Model parameters the app may change in a hypothetical altered condition (Explore Mode). Everything else, including
#: calibration anchors, contested switches (rho_A, psi2) and derived constants, stays at the frozen default.
ADJUSTABLE_MODEL_PARAMS = frozenset({
    "V_G", "K_G", "phi_Ca", "tau_Ca", "a_N", "k_E", "k_Ad", "r7", "s_M", "k_X7", "k_Cy", "k_off",
    "eta1", "eta2", "kappa1", "lambda2",
})


# --------------------------------------------------------------------------------------- engine context
@dataclass(frozen=True)
class EngineContext:
    cfg: object
    mp: object  # Reference ModelParams (frozen defaults from configs/reference.yaml)
    cal: object  # Reference CalibrationResult
    config_hash: str
    engine_version: str


@lru_cache(maxsize=1)
def load_engine() -> EngineContext:
    """Load the frozen Reference configuration and calibrate it once."""
    cfg = load_config(CONFIG_PATH)
    cal = calibrate_reference(cfg.model, cfg.analysis.quiescent_Mr_max)
    return EngineContext(cfg=cfg, mp=cfg.model, cal=cal, config_hash=config_hash(cfg),
                         engine_version=neuroadapt_model.__version__)


def frozen_status() -> Dict[str, bool]:
    """sha256 of each frozen engine file vs `docs/frozen_source_hashes.txt`, plus the canonical config hash."""
    out: Dict[str, bool] = {}
    for line in FROZEN_HASHES_PATH.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        h, name = line.split()
        p = ROOT / name if "/" in name else SRC / "neuroadapt_model" / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest() == h
    out["config_hash"] = load_engine().config_hash == FROZEN_CONFIG_HASH
    return out


@dataclass(frozen=True)
class NamedProtocol:
    key: str
    role: str
    note: str
    values: Dict[str, float]


@lru_cache(maxsize=1)
def named_protocols() -> Tuple[NamedProtocol, ...]:
    doc = json.loads(PROTOCOLS_PATH.read_text())
    return tuple(NamedProtocol(k, role, note, {p: doc[jk][p] for p in PROTOCOL_KEYS})
                 for k, jk, role, note in PROTOCOL_ORDER)


def protocol_by_key(key: str) -> NamedProtocol:
    for p in named_protocols():
        if p.key == key:
            return p
    raise KeyError(key)


# --------------------------------------------------------------------------------------- requests / results
@dataclass(frozen=True)
class RunRequest:
    """Everything that determines a run. Hashable, so the UI can cache on it."""
    protocol: Tuple[Tuple[str, float], ...]  # sorted (name, value) pairs; keys from PROTOCOL_KEYS (+ lead_in)
    protocol_label: str = "custom"
    M: float = 0.0  # M_bias: 0 = Reference; any other value is a HYPOTHETICAL mathematical perturbation
    sample_dt: float = 0.25  # h, uniform plotting grid (pulse windows are sampled more finely)
    classify: bool = True
    #: sorted (name, value) model-parameter overrides for a HYPOTHETICAL altered condition; only names in
    #: `ADJUSTABLE_MODEL_PARAMS` are accepted. Empty = Reference parameters.
    overrides: Tuple[Tuple[str, float], ...] = ()

    @staticmethod
    def from_named(key: str, **kw) -> "RunRequest":
        p = protocol_by_key(key)
        return RunRequest(protocol=tuple(sorted(p.values.items())), protocol_label=key, **kw)

    def reference(self) -> "RunRequest":
        """The same protocol and settings on the Reference condition (for side-by-side comparison)."""
        return RunRequest(protocol=self.protocol, protocol_label=self.protocol_label, M=0.0,
                          sample_dt=self.sample_dt, classify=self.classify)

    @property
    def is_reference(self) -> bool:
        return self.M == 0.0 and not self.overrides


@dataclass
class RunResult:
    ok: bool
    request: RunRequest
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    series: Dict[str, np.ndarray] = field(default_factory=dict)  # 't', 'eps', 12 states, ALGEBRAIC_OUTPUTS
    pulses: List[Tuple[float, float]] = field(default_factory=list)  # (onset, offset) in h
    baseline: Dict[str, float] = field(default_factory=dict)  # condition's own no-input baseline
    outcomes: Dict[str, Optional[float]] = field(default_factory=dict)
    #: engine recovery analysis (primary mode): t_L, T_conf, censor limit, per-variable tolerance / scale / t_rec
    recovery: Dict[str, object] = field(default_factory=dict)
    end_class: Dict[str, object] = field(default_factory=dict)
    record: Dict[str, object] = field(default_factory=dict)  # reproducibility record


def _grid(protocol, dt: float) -> np.ndarray:
    """Uniform grid plus fine sampling (tau_p / 40) inside each pulse and the 2 h after it."""
    parts = [np.arange(0.0, protocol.t_end, dt), [protocol.t_end]]
    for t0 in protocol.onsets():
        parts.append(np.linspace(t0, t0 + protocol.tau_p, 41))
        parts.append(np.linspace(t0 + protocol.tau_p, min(t0 + protocol.tau_p + 2.0, protocol.t_end), 41))
    g = np.unique(np.concatenate(parts))
    return g[g <= protocol.t_end]


def _sample(traj, grid: np.ndarray, names: Sequence[str]) -> Dict[str, np.ndarray]:
    X = traj.state_at(grid)
    eps = traj.eps_at(grid)
    out = {"t": grid, "eps": eps}
    for i, nm in enumerate(STATE_NAMES):
        out[nm] = X[:, i]
    b = traj.baseline
    algs = [algebraics(X[k], eps[k], traj.mp, traj.dv, b.N1, b.N2) for k in range(grid.size)]
    for nm in names:
        j = Algebraics._fields.index(nm)
        out[nm] = np.array([a[j] for a in algs])
    return out


KEY_OUTCOMES = ("S_peak", "S_AUC", "G_peak", "peak_N1_max", "peak_N2_max", "W1_D_max", "W2_D_max", "rec_overall")


def run(req: RunRequest) -> RunResult:
    """Validate, simulate and summarise one run. Never raises for bad user input."""
    res = RunResult(ok=False, request=req)
    eng = load_engine()
    try:
        protocol = make_protocol(dict(req.protocol))
    except (KeyError, TypeError, ValueError) as e:
        res.errors.append(f"invalid protocol: {e}")
        return res
    if not (req.sample_dt > 0):
        res.errors.append("sample_dt must be > 0")
        return res
    bad = [k for k, _ in req.overrides if k not in ADJUSTABLE_MODEL_PARAMS]
    if bad:
        res.errors.append(f"parameter(s) not adjustable in the app (frozen): {', '.join(bad)}")
        return res
    ov = {k: float(v) for k, v in req.overrides if float(v) != float(getattr(eng.mp, k))}  # no-op overrides dropped
    if not all(np.isfinite(v) for v in ov.values()) or not np.isfinite(req.M):
        res.errors.append("non-finite parameter value")
        return res
    baseline_class = "identical_to_reference"
    try:
        if req.M == 0.0 and not ov:
            mp, baseline = eng.mp, eng.cal.baseline()
            cond_name = "Reference (mathematical reference condition)"
        else:
            mp = replace_params(eng.mp, M=float(req.M), **ov)
            # constraints first: the baseline solve is meaningless for out-of-range values
            pre = errors(check_params(mp, protocol, eng.cfg.analysis))
            if pre:
                res.errors += [str(v) for v in pre]
                return res
            br = solve_condition_baseline(eng.mp, eng.cal, mp, eng.cfg.analysis.quiescent_Mr_max)
            if br.status != "ok":
                res.errors.append(f"no stable low-stress no-input baseline for this hypothetical condition "
                                  f"({br.status}): " + "; ".join(br.notes))
                return res
            baseline, baseline_class = br.baseline, br.baseline_class
            if baseline_class == "non-quiescent":
                res.warnings.append("baseline is non-quiescent (resting microglial reactivity above the quiescent "
                                    "threshold); outcomes are relative to this condition's own baseline")
            parts = ([f"M_bias={req.M:+g}"] if req.M != 0.0 else []) + [f"{k}={v:.4g}" for k, v in sorted(ov.items())]
            cond_name = "Hypothetical altered condition (not clinically calibrated): " + ", ".join(parts)
        viol = check_params(mp, protocol, eng.cfg.analysis)
        errs = errors(viol)
        if errs:
            res.errors += [str(v) for v in errs]
            return res
        res.warnings += [str(v) for v in viol if v.severity == "warning"]
        t0 = time.perf_counter()
        traj = simulate(mp, eng.cal.derived, baseline, protocol, eng.cfg.solver)
        wall = time.perf_counter() - t0
        res.series = _sample(traj, _grid(protocol, req.sample_dt), ALGEBRAIC_OUTPUTS)
        for arr in res.series.values():  # presentation code must not modify computed results
            arr.setflags(write=False)
        res.pulses = [(t, t + protocol.tau_p) for t in protocol.onsets()]
        res.baseline = {nm: float(v) for nm, v in zip(STATE_NAMES, baseline.x)} | {"N1": baseline.N1, "N2": baseline.N2}
        out = compute_outcomes(traj, baseline, eng.cal.baseline(), eng.cfg.analysis)
        flat = flatten(out, eng.cfg.analysis)
        rp = out["recovery_primary"]
        res.recovery = {
            "t_L": float(protocol.t_last_end), "T_conf": float(eng.cfg.analysis.T_conf), "f": float(rp["f"]),
            "censor_limit": float(protocol.t_last_end + protocol.T_rec - eng.cfg.analysis.T_conf),
            "overall": dict(rp["overall"]),
            "per_variable": {v: {k: d.get(k) for k in ("t_rec", "censored", "unperturbed", "s_x", "tol")}
                             for v, d in rp["per_variable"].items()},
        }
        res.outcomes = {k: (None if flat.get(k) is None else float(flat[k])) for k in KEY_OUTCOMES}
        if req.classify:
            ec = classify_end(mp, eng.cal.derived, baseline, traj.X[-1])
            res.end_class = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in ec.items()}
        res.record = {
            "engine_version": eng.engine_version,
            "config_file": str(CONFIG_PATH.relative_to(ROOT)),
            "config_hash": eng.config_hash,
            "condition": cond_name,
            "M_bias": req.M,
            "model_overrides": dict(sorted(ov.items())),
            "baseline_class": baseline_class,
            "protocol_label": req.protocol_label,
            "protocol": {k: getattr(protocol, k) for k in PROTOCOL_KEYS + ("lead_in",)},
            "solver": {"method": eng.cfg.solver.method, "rtol": eng.cfg.solver.rtol, "atol": eng.cfg.solver.atol},
            "trajectory_hash_exact": traj.hash_exact(),
            "trajectory_hash_rounded": traj.hash_rounded(),
            "solver_wall_s": round(wall, 3),
            "n_solver_nodes": int(traj.t.size),
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        res.ok = True
    except Exception as e:  # engine failure (e.g. SolverError) -> reported, not raised
        res.errors.append(f"{type(e).__name__}: {e}")
    return res

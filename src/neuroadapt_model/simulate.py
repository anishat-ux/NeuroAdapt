"""Piecewise ODE solver for the NeuroAdapt v1 model.

The pulse indicator eps(t) is constant on each integration segment, and segment
boundaries fall exactly on the pulse onsets/offsets, so the solver never integrates across
a discontinuity. Default method is Radau (the system is mildly stiff: the Reference
baseline has a stiffness ratio ~ 10^3). LSODA and DOP853 are selectable for cross-checks.

Outcomes must always be computed from this full solver solution (dense output), never from
any downsampled animation payload.

The model is EXPLORATORY and not validated; see README.md.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import List, Optional, Sequence

import numpy as np
from scipy.integrate import solve_ivp

from .algebra import Algebraics, algebraics
from .equations import rhs
from .params import Protocol, SolverSettings
from .protocol import Segment, build_segments
from .state import IDX, N_STATES, STATE_NAMES, ConditionBaseline, Derived


class SolverError(RuntimeError):
    """Raised when the integrator fails on a segment (reported, never silently ignored)."""


@dataclass
class SegmentSolution:
    seg: Segment
    t: np.ndarray  # solver nodes (includes both segment ends)
    y: np.ndarray  # shape (N_STATES, n_nodes)
    sol: object  # scipy OdeSolution (dense output)
    nfev: int


@dataclass
class BoundFlag:
    variable: str
    kind: str  # 'below_lower' | 'above_upper'
    bound: float
    worst: float
    excursion: float


class Trajectory:
    """Stitched, piecewise-continuous solution with dense output.

    Node times may repeat at segment boundaries: the state is continuous there, but the
    algebraic outputs (N1, N2, ...) jump because eps(t) switches. Both limits are kept.
    """

    def __init__(self, parts: List[SegmentSolution], A: float, mp, dv: Derived,
                 baseline: ConditionBaseline, solver: SolverSettings,
                 protocol: Optional[Protocol] = None):
        self.parts = parts
        self.A = A
        self.mp = mp
        self.dv = dv
        self.baseline = baseline
        self.solver = solver
        self.protocol = protocol
        self.t = np.concatenate([p.t for p in parts])
        self.X = np.concatenate([p.y.T for p in parts], axis=0)  # (n_t, N_STATES)
        self.eps_nodes = np.concatenate([np.full(p.t.shape, p.seg.eps) for p in parts])
        self._starts = np.array([p.seg.t0 for p in parts])
        self._alg_cache: Optional[List[Algebraics]] = None

    # ------------------------------------------------------------------ evaluation
    @property
    def t_end(self) -> float:
        return float(self.parts[-1].seg.t1)

    @property
    def nfev(self) -> int:
        return int(sum(p.nfev for p in self.parts))

    def _segment_index(self, t: float) -> int:
        i = int(np.searchsorted(self._starts, t, side="right")) - 1
        return min(max(i, 0), len(self.parts) - 1)

    def eps_at(self, t) -> np.ndarray:
        """eps(t), right-continuous at the switch times."""
        t = np.atleast_1d(np.asarray(t, dtype=float))
        return np.array([self.parts[self._segment_index(v)].seg.eps for v in t])

    def state_at(self, t) -> np.ndarray:
        """State at the requested time(s), shape (len(t), N_STATES) (dense output)."""
        t = np.atleast_1d(np.asarray(t, dtype=float))
        out = np.empty((t.size, N_STATES))
        for k, v in enumerate(t):
            out[k] = self.parts[self._segment_index(v)].sol(v)
        return out

    def _alg_at_nodes(self) -> List[Algebraics]:
        if self._alg_cache is None:
            b = self.baseline
            self._alg_cache = [
                algebraics(self.X[i], self.eps_nodes[i], self.mp, self.dv, b.N1, b.N2)
                for i in range(self.t.size)
            ]
        return self._alg_cache

    def series(self, name: str) -> np.ndarray:
        """Time series on the solver nodes for a state ('G', 'S', ...) or algebraic name ('N1', ...)."""
        if name in IDX:
            return self.X[:, IDX[name]]
        if name in Algebraics._fields:
            j = Algebraics._fields.index(name)
            return np.array([a[j] for a in self._alg_at_nodes()])
        raise KeyError(name)

    def sample(self, dt: float, names: Sequence[str] = ()) -> dict:
        """Uniform-grid sample (for plots/export). Includes algebraic names if requested."""
        grid = np.arange(0.0, self.t_end + 0.5 * dt, dt)
        grid = grid[grid <= self.t_end]
        X = self.state_at(grid)
        eps = self.eps_at(grid)
        out = {"t": grid, "eps": eps}
        for n, nm in enumerate(STATE_NAMES):
            out[nm] = X[:, n]
        names = list(names)
        if names:
            b = self.baseline
            algs = [algebraics(X[i], eps[i], self.mp, self.dv, b.N1, b.N2) for i in range(grid.size)]
            for nm in names:
                j = Algebraics._fields.index(nm)
                out[nm] = np.array([a[j] for a in algs])
        return out

    # ------------------------------------------------------------------ hashes
    def hash_exact(self) -> str:
        """SHA-256 over the exact float64 node times and states (same machine/library)."""
        h = hashlib.sha256()
        h.update(np.ascontiguousarray(self.t).tobytes())
        h.update(np.ascontiguousarray(self.X).tobytes())
        return h.hexdigest()

    def hash_rounded(self, decimals: int = 9) -> str:
        """SHA-256 over states resampled on a fixed grid and rounded (more portable)."""
        grid = np.linspace(0.0, self.t_end, 2001)
        X = np.round(self.state_at(grid), decimals) + 0.0  # +0.0 normalises -0.0
        return hashlib.sha256(np.ascontiguousarray(X).tobytes()).hexdigest()


# ---------------------------------------------------------------------------------------
# Solving
# ---------------------------------------------------------------------------------------
def simulate_segments(segments: Sequence[Segment], A: float, mp, dv: Derived,
                      baseline: ConditionBaseline, solver: Optional[SolverSettings] = None,
                      x0: Optional[Sequence[float]] = None,
                      protocol: Optional[Protocol] = None) -> Trajectory:
    """Integrate piecewise over explicit segments of constant eps."""
    solver = solver or SolverSettings()
    x = np.asarray(baseline.x if x0 is None else x0, dtype=float)
    N1b, N2b = baseline.N1, baseline.N2
    parts: List[SegmentSolution] = []
    for seg in segments:
        eps = seg.eps

        def f(t, y, eps=eps):
            return rhs(y, eps, A, mp, dv, N1b, N2b)

        res = solve_ivp(f, (seg.t0, seg.t1), x, method=solver.method, rtol=solver.rtol,
                        atol=solver.atol, dense_output=True)
        if not res.success:
            raise SolverError(f"integration failed on segment [{seg.t0}, {seg.t1}] (eps={eps}): {res.message}")
        parts.append(SegmentSolution(seg, res.t, res.y, res.sol, int(res.nfev)))
        x = res.y[:, -1]
    return Trajectory(parts, A, mp, dv, baseline, solver, protocol)


def simulate(mp, dv: Derived, baseline: ConditionBaseline, protocol: Protocol,
             solver: Optional[SolverSettings] = None) -> Trajectory:
    """Run the repeated-input protocol (lead-in, n pulses, recovery) piecewise."""
    return simulate_segments(build_segments(protocol), protocol.A, mp, dv, baseline, solver,
                             protocol=protocol)


def simulate_no_input(mp, dv: Derived, baseline: ConditionBaseline, duration: float,
                      solver: Optional[SolverSettings] = None) -> Trajectory:
    """No-input run from the baseline (eps = 0 throughout)."""
    return simulate_segments([Segment(0.0, float(duration), 0.0)], 0.0, mp, dv, baseline, solver)


# ---------------------------------------------------------------------------------------
# Bound checks (specification section 4.9)
# ---------------------------------------------------------------------------------------
def state_bounds(mp, A: float) -> dict:
    """Invariant bounds per state (lower, upper); None means unbounded in that direction."""
    R_lo = mp.k_Rg / (mp.k_Rg + mp.k_Ru)
    return {
        "D": (1.0, 1.0 + A),
        "G": (0.0, None),
        "Ca": (0.0, mp.phi_Ca),
        "Nu": (0.0, None),
        "Ad": (0.0, None),
        "Mr": (0.0, 1.0),
        "Cy": (0.0, mp.q_M / mp.k_C),
        "U": (0.0, mp.U_max),
        "W1": (mp.W_min, mp.W_max),
        "W2": (mp.W_min, mp.W_max),
        "S": (0.0, None),
        "R": (R_lo, 1.0),
    }


def check_bounds(traj: Trajectory, tol: float = 1e-9, n_dense: int = 4001) -> List[BoundFlag]:
    """Flag any excursion beyond a documented bound by more than tol * scale.

    Checks the solver nodes and a uniform dense-output grid. Returns [] if none.
    """
    grid = np.linspace(0.0, traj.t_end, n_dense)
    X = np.concatenate([traj.X, traj.state_at(grid)], axis=0)
    flags: List[BoundFlag] = []
    for name, (lo, hi) in state_bounds(traj.mp, traj.A).items():
        col = X[:, IDX[name]]
        scale = max(1.0, abs(lo or 0.0), abs(hi or 0.0))
        if lo is not None and col.min() < lo - tol * scale:
            flags.append(BoundFlag(name, "below_lower", lo, float(col.min()), float(lo - col.min())))
        if hi is not None and col.max() > hi + tol * scale:
            flags.append(BoundFlag(name, "above_upper", hi, float(col.max()), float(col.max() - hi)))
    return flags

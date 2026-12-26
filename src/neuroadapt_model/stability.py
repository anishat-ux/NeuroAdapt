"""Jacobian and eigenvalue tools (Task 4 minimal version; extended in Task 8).

The model clips saturating terms at zero (specification section 4.9). At a state that sits
exactly on a lower bound (Ca = 0, S = 0 at baseline) the clipped functions have a kink, so
the physically meaningful derivative is the ONE-SIDED derivative from the feasible side.
`numerical_jacobian` therefore uses forward differences for components at or near zero and
central differences elsewhere.
"""

from __future__ import annotations

from typing import Callable

import numpy as np


def numerical_jacobian(f: Callable, x, rel_step: float = 1e-6, abs_floor: float = 1e-3) -> np.ndarray:
    """Finite-difference Jacobian of f at x (column j = df/dx_j)."""
    x = np.asarray(x, dtype=float)
    n = x.size
    J = np.zeros((n, n))
    for j in range(n):
        h = rel_step * max(abs(x[j]), abs_floor)
        if x[j] < 3.0 * h:  # at/near the lower bound: one-sided derivative from the feasible side
            xp = x.copy()
            xp[j] += h
            J[:, j] = (np.asarray(f(xp)) - np.asarray(f(x))) / h
        else:
            xp, xm = x.copy(), x.copy()
            xp[j] += h
            xm[j] -= h
            J[:, j] = (np.asarray(f(xp)) - np.asarray(f(xm))) / (2.0 * h)
    return J


def eigen_summary(J: np.ndarray, zero_tol: float = 1e-9) -> dict:
    """Eigenvalues with max real part, number of (near-)zero modes, and stiffness ratio."""
    ev = np.linalg.eigvals(J)
    re = ev.real
    nonzero = np.abs(re) > zero_tol
    stiff = (np.abs(re[nonzero]).max() / np.abs(re[nonzero]).min()) if nonzero.any() else float("nan")
    return {
        "eigenvalues": ev,
        "max_real": float(re.max()),
        "min_real": float(re.min()),
        "n_near_zero": int((~nonzero).sum()),
        "stiffness_ratio": float(stiff),
        "stable": bool(re.max() < 0.0),
    }

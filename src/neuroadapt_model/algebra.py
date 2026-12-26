"""Algebraic relations of the NeuroAdapt v1 model (section 4.2 of the specification).

Pure-Python scalar math is used deliberately: the right-hand side is evaluated many
thousands of times by the implicit solver and, for 12 states, scalar `math` beats NumPy
call overhead.

Safeguard (specification section 4.9): saturating and Hill terms are evaluated with the
state CLIPPED AT ZERO. Stored states are never altered by this module.

All parameter defaults are exploratory placeholders; nothing here is a validation claim.
"""

from __future__ import annotations

import math
from typing import NamedTuple

from .params import EPS_S


# ---------------------------------------------------------------------------------------
# Elementary functions
# ---------------------------------------------------------------------------------------
def pos(x: float, eps: float = EPS_S) -> float:
    """Smooth positive part [x]+ = x^2/(x+eps) for x>0, else 0.

    Exactly zero for x <= 0 (so a baseline sitting on a threshold produces no drift) and
    C1-smooth at 0 (value 0, slope 0). For x >> eps it approaches x - eps.
    """
    return x * x / (x + eps) if x > 0.0 else 0.0


def sigmoid(z: float) -> float:
    """Numerically stable logistic function."""
    if z >= 0.0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)


def logit(p: float) -> float:
    """Inverse of the logistic function, p in (0, 1)."""
    return math.log(p / (1.0 - p))


def occupancy(c: float, K: float) -> float:
    """Hyperbolic occupancy c/(K + c) with c clipped at zero (receptor occupancy)."""
    c = c if c > 0.0 else 0.0
    return c / (K + c)


def hill2(c: float, K: float) -> float:
    """Hill function with coefficient 2, c^2/(K^2 + c^2), c clipped at zero."""
    c = c if c > 0.0 else 0.0
    return c * c / (K * K + c * c)


# ---------------------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------------------
def cortical_drive(eps: float, M: float, mu_g: float, mu_c: float, c_cue: float) -> float:
    """u(t) = (1 + mu_g*M) * [1 + c_cue*(1 + mu_c*M)*eps(t)]   (section 4.1).

    `M` is the abstract circuit-bias parameter (it scales BOTH tonic drive and cue gain,
    so a nonzero M shifts the baseline).
    """
    return (1.0 + mu_g * M) * (1.0 + c_cue * (1.0 + mu_c * M) * eps)


# ---------------------------------------------------------------------------------------
# All algebraic quantities at a state
# ---------------------------------------------------------------------------------------
class Algebraics(NamedTuple):
    d_tilde: float  # [D-1]+
    g_tilde: float  # [G-1]+
    u: float  # cortical drive
    r: float  # presynaptic release drive  r = u (1 - eps_pre a1)
    a1: float  # A1 occupancy
    a2a_n: float  # A2A occupancy used by D2-type MSNs
    a2a_m: float  # A2A occupancy used by microglia
    y12: float  # P2Y12-type sensing activation
    x7: float  # P2X7-type activation (normalized threshold, NOT calibrated)
    Mp: float  # microglial sensing/contact engagement
    c_hat: float  # saturating cytokine
    S_hat: float  # saturating stress
    g_C: float  # cytokine modulation of plasticity gain
    Gamma: float  # microglial A2A modulation of reactivity drive
    I1: float
    I2: float
    N1: float  # D1-type MSN firing rate (quasi-steady)
    N2: float  # D2-type MSN firing rate (quasi-steady)
    Nbar: float
    e1: float  # plasticity eligibility (activity above OWN baseline)
    e2: float
    s_DA: float  # dopamine gate
    P1: float
    Q1: float
    P2: float
    Q2: float


def algebraics(x, eps: float, mp, dv, N1_base: float, N2_base: float) -> Algebraics:
    """Evaluate every algebraic relation at state `x` and input value `eps` (0 or 1).

    Parameters
    ----------
    x : sequence of 12 states in the order of `state.STATE_NAMES`.
    eps : value of the pulse indicator eps(t) on the current integration segment.
    mp : ModelParams.  dv : Derived constants.
    N1_base, N2_base : the condition's OWN baseline firing rates (eligibility reference).
    """
    D, G, Ca, Nu, Ad, Mr, Cy, U, W1, W2, S, R = x

    d_tilde = pos(D - 1.0)  # [D-1]+
    g_tilde = pos(G - 1.0)  # [G-1]+

    u = cortical_drive(eps, mp.M, mp.mu_g, mp.mu_c, mp.c_cue)

    a1 = occupancy(Ad, mp.K_A1)
    a2a_n = occupancy(Ad, mp.K_A2A)
    a2a_m = occupancy(Ad, mp.K_A2A_m_eff)
    r = u * (1.0 - mp.eps_pre * a1)

    y12 = occupancy(Nu, mp.K_12)
    x7 = hill2(Nu, mp.K_7)

    Mr_c = Mr if Mr > 0.0 else 0.0
    Mp = mp.s_M * y12 * (1.0 - mp.nu * Mr_c)

    c_hat = occupancy(Cy, mp.K_c)
    S_hat = occupancy(S, mp.K_S)
    g_C = 1.0 + mp.iota_C * c_hat
    Gamma = 1.0 + mp.gamma_A2A * (a2a_m - dv.a2a_m0_ref)

    I1 = W1 * r * (1.0 + mp.beta1 * d_tilde) + mp.zeta * (G - 1.0)
    I2 = W2 * r / (1.0 + mp.beta2 * d_tilde * (1.0 - mp.omega * a2a_n)) + mp.zeta * (G - 1.0)
    N1 = sigmoid(mp.kappa_N * (I1 - dv.theta1 - mp.eps_A1 * a1))
    N2 = sigmoid(mp.kappa_N * (I2 - dv.theta2 - mp.eps_A1 * a1 + mp.eps_A2A * a2a_n))
    Nbar = 0.5 * (N1 + N2)

    e1 = pos(N1 - N1_base)
    e2 = pos(N2 - N2_base)
    s_DA = d_tilde / (mp.K_P + d_tilde)
    P1 = mp.kappa1 * e1 * s_DA
    Q1 = mp.lambda1 * e1 * (1.0 - s_DA)
    P2 = mp.psi2 * e2 * (1.0 - s_DA)
    Q2 = mp.lambda2 * e2 * s_DA

    return Algebraics(
        d_tilde, g_tilde, u, r, a1, a2a_n, a2a_m, y12, x7, Mp, c_hat, S_hat, g_C, Gamma,
        I1, I2, N1, N2, Nbar, e1, e2, s_DA, P1, Q1, P2, Q2,
    )

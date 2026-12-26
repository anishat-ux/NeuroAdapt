"""Right-hand side of the NeuroAdapt v1 ODE system (equations E1-E12).

`rhs` is the fast path used by the solver. `rhs_terms` returns every individual term of
every equation (for inspection, the equations-to-code mapping, and tests). A unit test
checks that the two agree.

Inputs
    eps : value of the pulse indicator eps(t) on the current integration segment (0 or 1).
          The solver integrates piecewise, so eps is CONSTANT inside each call.
    A   : dopamine challenge amplitude (protocol parameter).

All parameter values are exploratory placeholders unless the evidence registry says
otherwise. This module makes no validation claim.
"""

from __future__ import annotations

from typing import Dict, List

from .algebra import algebraics, pos
from .state import N_STATES


def rhs(x, eps: float, A: float, mp, dv, N1_base: float, N2_base: float) -> List[float]:
    """dx/dt for the 12-state system (E1-E12)."""
    D, G, Ca, Nu, Ad, Mr, Cy, U, W1, W2, S, R = x
    a = algebraics(x, eps, mp, dv, N1_base, N2_base)

    Gc = G if G > 0.0 else 0.0  # safeguard: saturating terms use clipped state
    Mr_c = Mr if Mr > 0.0 else 0.0
    Nu_c = Nu if Nu > 0.0 else 0.0

    # (E1) effective dopamine elevation (input filter)
    dD = (1.0 + A * eps - D) / mp.tau_D
    # (E2) ambient glutamate: release - astrocytic uptake - other loss
    dG = dv.s_G * a.r - mp.V_G * U * Gc / (mp.K_G + Gc) - mp.k_G * G
    # (E3) astrocytic calcium
    dCa = (
        -Ca
        + mp.phi_Ca
        * (
            mp.w_D * a.d_tilde / (mp.K_CaD + a.d_tilde)
            + (1.0 - mp.w_D) * a.g_tilde / (mp.K_CaG + a.g_tilde)
        )
    ) / mp.tau_Ca
    # (E4) extracellular nucleotide pool (ATP/ADP pooled)
    J_ect = mp.k_E * (1.0 + mp.eps_M * a.Mp) * Nu_c
    dNu = dv.a_0 + mp.a_N * a.Nbar + mp.rho_A * Ca + mp.a_S * a.S_hat - mp.k_T * Nu - J_ect
    # (E5) adenosine
    dAd = dv.a_Ad0 + dv.xi * J_ect - mp.k_Ad * Ad
    # (E6) microglial inflammatory reactivity
    dMr = (1.0 - Mr) * (mp.k_X7 * a.x7 + mp.k_Cy * a.c_hat + mp.k_MS * a.S_hat) * a.Gamma - mp.k_off * Mr
    # (E7) cytokine
    dCy = mp.q_M * Mr_c - mp.k_C * Cy
    # (E8) astrocytic uptake capacity
    H_D = a.d_tilde / (mp.K_UD + a.d_tilde)
    dU = (
        (1.0 - U) / mp.tau_U
        + mp.k_UG * pos(G - mp.G_a) * (mp.U_max - U)
        - U * (mp.k_UC * pos(a.c_hat - dv.c0_ref) + mp.k_UD * H_D)
    )
    # (E9, E10) synaptic strength, D1-type and D2-type
    dW1 = mp.eta1 * a.g_C * (a.P1 * (mp.W_max - W1) - a.Q1 * (W1 - mp.W_min)) - mp.inv_tau_W1 * (W1 - 1.0)
    dW2 = mp.eta2 * a.g_C * (a.P2 * (mp.W_max - W2) - a.Q2 * (W2 - mp.W_min)) - mp.inv_tau_W2 * (W2 - 1.0)
    # (E11) stress
    dS = (
        mp.sigma_G * pos(G - mp.G_S)
        + mp.sigma_N * pos(a.Nbar - mp.N_S)
        + mp.sigma_C * pos(Cy - mp.C_S)
        - mp.kappa0 * R * S
    )
    # (E12) reserve (acts on stress repair only)
    dR = mp.k_Rg * (1.0 - R) - mp.k_Ru * a.S_hat * R

    return [dD, dG, dCa, dNu, dAd, dMr, dCy, dU, dW1, dW2, dS, dR]


def rhs_terms(x, eps: float, A: float, mp, dv, N1_base: float, N2_base: float) -> Dict[str, Dict[str, float]]:
    """Every term of every equation, keyed by equation id then term name.

    The sum of the terms of each equation equals the corresponding entry of `rhs`.
    """
    D, G, Ca, Nu, Ad, Mr, Cy, U, W1, W2, S, R = x
    a = algebraics(x, eps, mp, dv, N1_base, N2_base)
    Gc = G if G > 0.0 else 0.0
    Mr_c = Mr if Mr > 0.0 else 0.0
    Nu_c = Nu if Nu > 0.0 else 0.0
    J_ect = mp.k_E * (1.0 + mp.eps_M * a.Mp) * Nu_c
    H_D = a.d_tilde / (mp.K_UD + a.d_tilde)
    return {
        "E1": {"target": (1.0 + A * eps) / mp.tau_D, "relax": -D / mp.tau_D},
        "E2": {
            "release": dv.s_G * a.r,
            "uptake": -mp.V_G * U * Gc / (mp.K_G + Gc),
            "other_loss": -mp.k_G * G,
        },
        "E3": {
            "relax": -Ca / mp.tau_Ca,
            "dopamine_drive": mp.phi_Ca * mp.w_D * a.d_tilde / (mp.K_CaD + a.d_tilde) / mp.tau_Ca,
            "glutamate_drive": mp.phi_Ca * (1.0 - mp.w_D) * a.g_tilde / (mp.K_CaG + a.g_tilde) / mp.tau_Ca,
        },
        "E4": {
            "tonic_a0": dv.a_0,
            "activity_release": mp.a_N * a.Nbar,
            "astro_release_rhoA": mp.rho_A * Ca,
            "stress_efflux": mp.a_S * a.S_hat,
            "loss_kT": -mp.k_T * Nu,
            "ectonucleotidase": -J_ect,
        },
        "E5": {"tonic_aAd0": dv.a_Ad0, "conversion": dv.xi * J_ect, "clearance": -mp.k_Ad * Ad},
        "E6": {
            "activation": (1.0 - Mr)
            * (mp.k_X7 * a.x7 + mp.k_Cy * a.c_hat + mp.k_MS * a.S_hat)
            * a.Gamma,
            "decay": -mp.k_off * Mr,
        },
        "E7": {"production": mp.q_M * Mr_c, "clearance": -mp.k_C * Cy},
        "E8": {
            "recovery": (1.0 - U) / mp.tau_U,
            "adaptive_up": mp.k_UG * pos(G - mp.G_a) * (mp.U_max - U),
            "cytokine_suppression": -U * mp.k_UC * pos(a.c_hat - dv.c0_ref),
            "exposure_suppression": -U * mp.k_UD * H_D,
        },
        "E9": {
            "potentiation": mp.eta1 * a.g_C * a.P1 * (mp.W_max - W1),
            "depression": -mp.eta1 * a.g_C * a.Q1 * (W1 - mp.W_min),
            "recovery": -mp.inv_tau_W1 * (W1 - 1.0),
        },
        "E10": {
            "potentiation": mp.eta2 * a.g_C * a.P2 * (mp.W_max - W2),
            "depression": -mp.eta2 * a.g_C * a.Q2 * (W2 - mp.W_min),
            "recovery": -mp.inv_tau_W2 * (W2 - 1.0),
        },
        "E11": {
            "glutamate": mp.sigma_G * pos(G - mp.G_S),
            "activity": mp.sigma_N * pos(a.Nbar - mp.N_S),
            "cytokine": mp.sigma_C * pos(Cy - mp.C_S),
            "repair": -mp.kappa0 * R * S,
        },
        "E12": {"refill": mp.k_Rg * (1.0 - R), "use": -mp.k_Ru * a.S_hat * R},
    }


def rhs_array(x, eps, A, mp, dv, N1_base, N2_base):
    """NumPy-returning wrapper (convenient for SciPy and finite-difference Jacobians)."""
    import numpy as np

    return np.asarray(rhs(x, eps, A, mp, dv, N1_base, N2_base), dtype=float)


assert N_STATES == 12

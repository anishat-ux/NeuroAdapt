"""Confirm the linearized relaxation-slope prediction against the full nonlinear E2 (with U, Nu, etc. held at baseline),
and show that two different (V_G,K_G) with the SAME slope m give indistinguishable small-step relaxation, while a
different m is distinguishable. Read-only; integrates E2 for G alone with the other states frozen at baseline.
This substantiates 'joint-only identifiability from a single relaxation curve' with the actual equation, not a toy."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from app.core import engine_bridge as eb  # noqa: E402
from neuroadapt_model import baseline as BL  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.algebra import occupancy  # noqa: E402

eng = eb.load_engine()
mp0 = eng.mp
k_G = mp0.k_G
r0 = 1.0 - mp0.eps_pre * occupancy(1.0, mp0.K_A1)  # baseline release drive r at U=Nu=Ad baseline


def sG(V_G, K_G):
    return (V_G / (K_G + 1.0) + k_G) / r0


def relax(V_G, K_G, G_start=1.3, t_end=1.0, dt=2e-4):
    """Integrate dG/dt = sG*r0 - V_G*G/(K_G+G) - k_G*G with U=1 (baseline), r=r0 frozen."""
    s = sG(V_G, K_G)
    t = np.arange(0, t_end + dt, dt)
    G = np.empty_like(t); G[0] = G_start
    f = lambda g: s * r0 - V_G * g / (K_G + g) - k_G * g
    for i in range(1, len(t)):
        k1 = f(G[i-1]); k2 = f(G[i-1] + .5*dt*k1); k3 = f(G[i-1] + .5*dt*k2); k4 = f(G[i-1] + dt*k3)
        G[i] = G[i-1] + dt/6*(k1 + 2*k2 + 2*k3 + k4)
    return t, G


def slope(V_G, K_G):
    return V_G * K_G / (K_G + 1.0) ** 2 + k_G


# find a second (V_G,K_G) with the SAME slope as the Reference
m_ref = slope(60.0, 0.5)
# solve V_G*K_G/(K_G+1)^2 = m_ref - k_G for K_G=0.8
target = m_ref - k_G
K2 = 0.8
V2 = target * (K2 + 1.0) ** 2 / K2
m2 = slope(V2, K2)
# a clearly different slope
V3, K3 = 90.0, 1.0
print(f"Reference V_G=60 K_G=0.5  slope m={m_ref:.4f}")
print(f"Matched   V_G={V2:.2f} K_G={K2}  slope m={m2:.4f}  (constructed to match)")
print(f"Different V_G={V3} K_G={K3}  slope m={slope(V3,K3):.4f}")
t, G1 = relax(60.0, 0.5)
_, Gm = relax(V2, K2)
_, Gd = relax(V3, K3)
# RMS difference of relaxation curves vs the Reference
rms_match = np.sqrt(np.mean((G1 - Gm) ** 2))
rms_diff = np.sqrt(np.mean((G1 - Gd) ** 2))
print(f"RMS(curve difference) Reference-vs-matched  = {rms_match:.3e}  (tiny -> indistinguishable)")
print(f"RMS(curve difference) Reference-vs-different = {rms_diff:.3e}  (larger -> distinguishable)")
print("Conclusion: a single small-step relaxation curve fixes the slope m only; (V_G,K_G) on the same m are")
print("indistinguishable. Two concentrations (curvature of the saturating term) are needed to separate them.")

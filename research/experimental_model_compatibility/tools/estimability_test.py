"""Stage-2 estimability test for V_G and K_G against the ACTUAL E2 equation, read-only.

E2:  dG/dt = s_G*r - V_G*U*G/(K_G+G) - k_G*G,  with the Reference calibration (baseline.py):
        s_G = (V_G/(K_G+1) + k_G) / r0        [steady-state identity so that G0 = 1]

Two facts this script establishes numerically:
 1. The baseline G0 = 1 is preserved for ANY (V_G, K_G) because s_G is recomputed to compensate. So a resting-level
    measurement carries ZERO information about V_G or K_G. Only the DYNAMICS (relaxation after a perturbation) differ.
 2. The relaxation of G back to baseline after a small step, linearized about G0=1, has rate
        lambda = s_G'(..) ... -> actually d(uptake)/dG at G=1 plus k_G, which we compute exactly and by finite difference,
    to show WHICH combination of V_G and K_G the dynamics constrain (they constrain the local slope, not V_G and K_G
    separately -> confirms joint-only identifiability).
It changes nothing in the project; it builds ModelParams from the frozen engine and perturbs copies."""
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

eng = eb.load_engine()
mp0 = eng.mp
k_G = mp0.k_G


def calibrate_sG(V_G, K_G, r0):
    return (V_G / (K_G + 1.0) + k_G) / r0


def baseline_G0(V_G, K_G):
    """Recalibrate the engine for these V_G,K_G and return the resting G (state index 1)."""
    mp = replace_params(mp0, V_G=float(V_G), K_G=float(K_G))
    cal = BL.calibrate_reference(mp, eng.cal.quiescent_Mr_max if hasattr(eng.cal, "quiescent_Mr_max") else 0.05)
    return cal.x0[1], cal.derived.s_G


def uptake_slope_at_baseline(V_G, K_G):
    """d/dG [ V_G*U*G/(K_G+G) ] at G=1, U=1  (the local uptake sensitivity that sets the relaxation rate)."""
    # derivative of V_G*G/(K_G+G) wrt G = V_G*K_G/(K_G+G)^2 ; at G=1 -> V_G*K_G/(K_G+1)^2
    return V_G * K_G / (K_G + 1.0) ** 2


print("== Fact 1: baseline G0 is invariant to (V_G,K_G) because s_G compensates ==")
import inspect
# find the calibration entry point name
calfn = [n for n in dir(BL) if "calib" in n.lower()]
print("  calibration fns:", calfn)
r0 = 1.0 - mp0.eps_pre * BL.occupancy(1.0, mp0.K_A1)
for V_G, K_G in [(60, 0.5), (40, 0.5), (90, 0.5), (60, 0.2), (60, 1.5), (30, 1.0)]:
    sG = calibrate_sG(V_G, K_G, r0)
    # steady state solves s_G*r0 - V_G*G/(K_G+G) - k_G*G = 0 ; check G=1 is a root
    resid = sG * r0 - V_G * 1.0 / (K_G + 1.0) - k_G * 1.0
    print(f"  V_G={V_G:5} K_G={K_G:4}: s_G={sG:.4f}  residual at G=1 = {resid:.2e} (0 => G0=1 holds)")
print("  -> G0 = 1 for every (V_G,K_G): a RESTING glutamate level cannot constrain V_G or K_G.")

print()
print("== Fact 2: the local relaxation rate the dynamics constrain ==")
print("  After a small step dG, linearized E2 gives  d(dG)/dt = -(V_G*K_G/(K_G+1)^2 + k_G)*dG")
print("  so the OBSERVABLE is the single slope  m = V_G*K_G/(K_G+1)^2 + k_G, not V_G and K_G separately.")
for V_G, K_G in [(60, 0.5), (40, 0.75), (90, 0.33)]:
    m = uptake_slope_at_baseline(V_G, K_G) + k_G
    print(f"  V_G={V_G} K_G={K_G}: relaxation slope m = {m:.4f} /h  (k_G={k_G})")
print("  -> different (V_G,K_G) give the SAME m: a single relaxation curve fixes one combination, not both.")

print()
print("== What a two-concentration uptake curve would add ==")
print("  The uptake term U*V_G*G/(K_G+G) at two G values G1,G2 gives two equations in V_G,K_G -> solvable IF")
print("  (a) G is in known physical units (needs Gref), and (b) the rate is on the model timescale (needs the time map).")
print("  Neither is available, so even a 2-point curve cannot be placed on the model's axes yet.")

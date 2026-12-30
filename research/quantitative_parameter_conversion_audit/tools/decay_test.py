"""Independent numerical check of whether NeuroAdapt's 'rate' parameters are genuine first-order time constants, so that a
measured decay time (in seconds/minutes) would convert to a model rate by nothing more than a unit change (x3600 for 1/s->1/h,
etc.). Read-only: it builds ModelParams/Derived from the frozen engine and integrates single equations by hand; it writes
nothing to the project. The point is to separate a VALID unit conversion from an INVALID biological equivalence.

For a pure linear decay dX/dt = -k X, the e-folding time is exactly 1/k and 'k in 1/h' = 3600 * 'k in 1/s'. The audit asks:
is each equation's relaxation actually of that form at the operating point, or is the parameter entangled with other terms
(production, saturating drives, coupling) so that 1/k is NOT the observable decay time?"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from app.core import engine_bridge as eb  # noqa: E402
from neuroadapt_model.state import IDX  # noqa: E402

eng = eb.load_engine()
mp, dv, cal = eng.mp, eng.cal.derived, eng.cal
x0 = np.array(cal.baseline().x, dtype=float)
N0 = cal.baseline().N1


def efold(series_t, series_y, y0, yinf):
    """time for |y-yinf| to fall to 1/e of |y0-yinf| (linear interp)."""
    amp = y0 - yinf
    target = yinf + amp / np.e
    for i in range(1, len(series_y)):
        a, b = series_y[i - 1], series_y[i]
        if (a - target) * (b - target) <= 0:
            f = (target - a) / (b - a) if b != a else 0.0
            return series_t[i - 1] + f * (series_t[i] - series_t[i - 1])
    return None


def integrate_scalar(deriv, y0, t_end, dt=1e-4):
    t = np.arange(0.0, t_end + dt, dt)
    y = np.empty_like(t)
    y[0] = y0
    for i in range(1, len(t)):
        k1 = deriv(y[i - 1])
        k2 = deriv(y[i - 1] + 0.5 * dt * k1)
        k3 = deriv(y[i - 1] + 0.5 * dt * k2)
        k4 = deriv(y[i - 1] + dt * k3)
        y[i] = y[i - 1] + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return t, y


print("== k_Ad: adenosine E5  dAd = a_Ad0 + xi*J_ect - k_Ad*Ad ==")
# At baseline J_ect and a_Ad0 are the production terms; perturb Ad above baseline and watch it relax with production held
# at the baseline value (so this is the cleanest possible 'decay' the model allows).
Ad0 = x0[IDX["Ad"]]
# baseline J_ect:
from neuroadapt_model.algebra import algebraics  # noqa: E402
a = algebraics(x0, 0.0, mp, dv, N0, N0)
J_ect = mp.k_E * (1.0 + mp.eps_M * a.Mp) * x0[IDX["Nu"]]
prod = dv.a_Ad0 + dv.xi * J_ect
Adinf = prod / mp.k_Ad
t, y = integrate_scalar(lambda Ad: prod - mp.k_Ad * Ad, 2 * Ad0, 2.0)
ef = efold(t, y, 2 * Ad0, Adinf)
print(f"  k_Ad={mp.k_Ad}/h  predicted 1/k_Ad={1/mp.k_Ad:.4f} h = {3600/mp.k_Ad:.1f} s; measured e-fold={ef:.4f} h; Adinf={Adinf:.4f} (baseline {Ad0:.4f})")
print(f"  -> pure linear decay: e-fold should equal 1/k_Ad. match={abs(ef-1/mp.k_Ad)<1e-3}")

print("== k_off: reactivity E6  dMr=(1-Mr)*(drive)*Gamma - k_off*Mr ==")
Mr0 = x0[IDX["Mr"]]
drive = (mp.k_X7 * a.x7 + mp.k_Cy * a.c_hat + mp.k_MS * a.S_hat) * a.Gamma   # baseline drive, held fixed
y_start = 5 * Mr0 + 0.05
t, y = integrate_scalar(lambda Mr: (1.0 - Mr) * drive - mp.k_off * Mr, y_start, 60.0)
Mrinf = drive / (drive + mp.k_off)
ef = efold(t, y, y_start, Mrinf)
ef = ef if ef is not None else float("nan")
# the linear relaxation rate of this logistic-type ODE about Mrinf is (drive + k_off), NOT k_off
lin_rate = drive + mp.k_off
print(f"  k_off={mp.k_off}/h  naive 1/k_off={1/mp.k_off:.3f} h; TRUE local relax rate=drive+k_off={lin_rate:.4f}/h -> 1/rate={1/lin_rate:.4f} h; measured e-fold={ef:.4f} h")
print(f"  -> decay time is NOT 1/k_off because the (1-Mr) production term adds to the relaxation rate. drive={drive:.5f}/h")

print("== tau_Ca: E3  dCa=(-Ca + phi_Ca*drive)/tau_Ca ==")
Ca0 = x0[IDX["Ca"]]
# hold the drive at its baseline value; this IS a clean linear relaxation with time constant tau_Ca
cadrive = mp.phi_Ca * (mp.w_D * a.d_tilde / (mp.K_CaD + a.d_tilde) + (1 - mp.w_D) * a.g_tilde / (mp.K_CaG + a.g_tilde))
t, y = integrate_scalar(lambda Ca: (-Ca + cadrive) / mp.tau_Ca, Ca0 + 1.0, 1.0)
ef = efold(t, y, Ca0 + 1.0, cadrive)
print(f"  tau_Ca={mp.tau_Ca} h = {mp.tau_Ca*3600:.0f} s; measured e-fold={ef:.5f} h; match={abs(ef-mp.tau_Ca)<1e-4}")
print("  -> tau_Ca IS a genuine first-order time constant (clean relaxation).")

print("== k_E: E4 ectonucleotidase is ONE loss term among several (release a_0,a_N*Nbar,a_S*S_hat; loss k_T*Nu + J_ect) ==")
print(f"  k_E={mp.k_E}/h enters J_ect=k_E*(1+eps_M*Mp)*Nu; Nu also lost at k_T={mp.k_T}/h and produced by a_0+a_N*Nbar.")
print("  -> the Nu pool's observable decay rate ~ k_T + k_E*(1+eps_M*Mp); k_E alone is not an e-folding time.")

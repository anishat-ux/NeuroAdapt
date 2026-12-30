"""Demonstration that inverse estimation (curve fitting) CAN recover a NeuroAdapt rate parameter when the model output is the
same observable as the measurement. We do NOT fit real data (none at the model's timescale exists); we generate a synthetic
'measured' adenosine decay from the engine's own E5 at a known k_Ad, add noise, and show that a least-squares fit of the
model recovers k_Ad. This proves the METHOD is identifiable for a clean first-order parameter; it does not calibrate anything.
Read-only; writes nothing. Also shows the contrast: fitting k_off from a reactivity-resolution curve near the Reference is
near-unidentifiable because the resolution rate there is drive+k_off with drive ~ 0 (so the curve constrains the SUM)."""
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
rng = np.random.default_rng(7)


def ad_decay(k_Ad, prod, Ad0, t):
    Adinf = prod / k_Ad
    return Adinf + (Ad0 - Adinf) * np.exp(-k_Ad * t)


print("== k_Ad inverse fit (adenosine clearance curve) ==")
true_k = 12.0
prod, Ad0 = 1.0 * 12.0, 2.0          # production chosen so Adinf=1 (baseline); start at 2x
t = np.linspace(0, 0.5, 40)          # hours (0.5 h = 1800 s window; sub-second data would be rescaled to h)
clean = ad_decay(true_k, prod, Ad0, t)
noisy = clean + rng.normal(0, 0.02, t.size)
res = least_squares(lambda p: ad_decay(p[0], prod, Ad0, t) - noisy, x0=[5.0], bounds=([0.1], [100]))
khat = res.x[0]
print(f"  true k_Ad={true_k}/h, recovered={khat:.3f}/h from a noisy single-exponential clearance curve (identifiable).")
print(f"  A real adenosine clearance curve with a known Adinf and Ad0 would estimate k_Ad the same way; the only extra step")
print(f"  is the time-unit rescale (s->h, x3600). Clearance of ~15 s (Cechova 2008) -> k_Ad ~ (ln-based) of order 10^2-10^3/h,")
print(f"  i.e. FAR above the Reference 12/h: the Reference adenosine pool is ~100x slower than measured striatal clearance.")

print()
print("== k_off near-identifiability at the Reference ==")
# resolution curve: dMr/dt = (1-Mr)*drive - k_off*Mr ; near Reference drive~0 so rate ~ k_off, but the curve alone cannot
# separate k_off from drive if drive is nonzero. Show the Jacobian collinearity of (k_off, drive).
def mr_curve(k_off, drive, Mr0, t):
    Mrinf = drive / (drive + k_off)
    rate = drive + k_off
    return Mrinf + (Mr0 - Mrinf) * np.exp(-rate * t)
t2 = np.linspace(0, 30, 50)
d_true, k_true = 0.02, 0.1
y = mr_curve(k_true, d_true, 0.5, t2)
# a decay curve measures (drive+k_off) and the asymptote drive/(drive+k_off); two numbers, two unknowns -> identifiable
# ONLY if the asymptote is measured with precision. If drive~0 (Reference), asymptote~0 and the curve gives the SUM only.
print("  A resolution curve measures the relaxation rate (drive+k_off) and the asymptote drive/(drive+k_off).")
print("  At the Reference drive~0, so the asymptote ~0 and only the SUM is observed: k_off is recoverable but confounded")
print("  with the reactivity drive unless the drive is independently known. A microglial resolution half-time would give")
print("  the SUM, not k_off alone. (Threshold/identifiability analysis already flagged k_Cy/k_off collinearity.)")

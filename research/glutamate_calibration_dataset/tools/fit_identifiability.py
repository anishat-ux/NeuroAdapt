"""Stage: test the ACTUAL V_G/K_G fitting problem from E2, with s_G compensation, k_G, the capacity state U, unit
conversions, and noise. Read-only. Uses SYNTHETIC data generated from the model to probe identifiability (clearly a
mathematical demonstration, NOT biological evidence). Answers: how many/what concentration levels, and does U confound V_G?

E2 uptake term (physical form, per model-hour), with G = c/Gref (c in microM):
    J_model(c) = V_G * U * (c/Gref) / (K_G + c/Gref)          [1/h units on V_G, G and U dimensionless]
A real uptake assay reports J_exp(c) in (amount/time). Fitting needs: (i) Gref to put c on the model axis,
(ii) a time map to compare 1/h with the assay's 1/s, (iii) knowledge of U during the assay (assumed 1 if resting).
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import curve_fit

rng = np.random.default_rng(3)
k_G = 10.0  # frozen diffusional loss (does not enter the uptake term; shown for completeness)


def uptake(c_over_Gref, V_G, K_G, U=1.0):
    return V_G * U * c_over_Gref / (K_G + c_over_Gref)


def fit_curve(concs_over_Gref, J_true_fn, noise_frac, n_rep=1, U=1.0):
    x = np.repeat(concs_over_Gref, n_rep)
    y = J_true_fn(x)
    y = y + rng.normal(0, noise_frac * np.maximum(y, 1e-9))
    try:
        p, cov = curve_fit(lambda xx, V, K: uptake(xx, V, K, U), x, y, p0=[50, 0.4],
                           bounds=([1, 0.01], [500, 50]), maxfev=20000)
        perr = np.sqrt(np.diag(cov))
        corr = cov[0, 1] / (perr[0] * perr[1]) if perr[0] > 0 and perr[1] > 0 else float("nan")
        return p, perr, corr
    except Exception as e:
        return None, None, str(e)[:40]


TRUE = dict(V_G=60.0, K_G=0.5)
Jt = lambda x: uptake(x, TRUE["V_G"], TRUE["K_G"])

print("True V_G=60, K_G=0.5. Concentrations expressed as c/Gref (so 0.5 = half the reference ambient level).")
print("Noise is multiplicative on the uptake rate. All results are SYNTHETIC (method demonstration).\n")

designs = {
 "2 points near baseline (0.5, 1.0)": [0.5, 1.0],
 "2 points spanning saturation (0.2, 5.0)": [0.2, 5.0],
 "3 points (0.2, 1, 5)": [0.2, 1.0, 5.0],
 "5 points log-spaced (0.1..10)": list(np.geomspace(0.1, 10, 5)),
 "8 points log-spaced (0.05..20)": list(np.geomspace(0.05, 20, 8)),
}
for noise in (0.0, 0.05, 0.15):
    print(f"--- noise = {noise*100:.0f}% ---")
    for name, concs in designs.items():
        p, perr, corr = fit_curve(np.array(concs), Jt, noise, n_rep=3)
        if p is None:
            print(f"  {name:42} FIT FAILED ({perr if perr else corr})"); continue
        print(f"  {name:42} V_G={p[0]:6.1f}+/-{perr[0]:5.1f}  K_G={p[1]:5.2f}+/-{perr[1]:4.2f}  corr={corr:+.3f}")
    print()

print("== U confound: the uptake term is V_G*U, so a fit returns V_G*U, not V_G ==")
for U in (0.8, 1.0, 1.3):
    p, perr, corr = fit_curve(np.array([0.1, 0.3, 1, 3, 10]), Jt, 0.05, n_rep=3, U=1.0)
    # pretend the true data were generated with capacity U but we fit assuming U=1:
    y_true_U = uptake(np.array([0.1,0.3,1,3,10]), 60, 0.5, U)
    pp, _ = curve_fit(lambda xx,V,K: uptake(xx,V,K,1.0), np.repeat([0.1,0.3,1,3,10],1), y_true_U, p0=[50,0.4], bounds=([1,.01],[1000,50]))
    print(f"  data generated with U={U}: fitting with U=1 recovers V_G={pp[0]:.1f} (= 60*U = {60*U:.1f}), K_G={pp[1]:.3f}")
print("  -> V_G and U are confounded in the uptake magnitude; the fit identifies the PRODUCT V_G*U.")
print("     Separating them needs U known during the assay (resting => U=1) or an independent capacity measurement.")

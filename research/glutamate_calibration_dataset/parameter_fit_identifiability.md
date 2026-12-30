# Parameter fit identifiability

Research only. Tests the ACTUAL V_G/K_G fitting problem, not the naive "two points suffice". All fits here use SYNTHETIC data generated from the model (a mathematical demonstration of the method and its limits, NOT biological evidence). Reproduced by `tools/fit_identifiability.py`.

## Design

Synthetic uptake `J(c/Gref) = V_G*U*(c/Gref)/(K_G + c/Gref)` with true V_G = 60, K_G = 0.5, U = 1, multiplicative noise. Each design repeats concentrations 3x. I report the fitted V_G, K_G, their standard errors, and the V_G-K_G correlation from the covariance.

## Result 1: number of points is not the criterion; placement relative to the knee is

| Design (c/Gref) | 5% noise | 15% noise |
|---|---|---|
| 2 points near baseline (0.5, 1.0) | V_G 58.5+/-7.8, K_G 0.52+/-0.17, corr +0.98 | V_G 125+/-77, K_G 1.79+/-1.62, corr +1.00 |
| 2 points spanning saturation (0.2, 5.0) | V_G 59.2+/-1.1, K_G 0.49+/-0.04, corr +0.63 | V_G 62+/-6, K_G 0.44+/-0.17 |
| 3 points (0.2, 1, 5) | V_G 59.4+/-2.2, K_G 0.48+/-0.07 | V_G 56+/-3, K_G 0.42+/-0.09 |
| 5 points log (0.1..10) | V_G 58.0+/-1.0, K_G 0.47+/-0.03 | V_G 57.6+/-2.4, K_G 0.45+/-0.08 |
| 8 points log (0.05..20) | V_G 59.7+/-1.1, K_G 0.47+/-0.04 | V_G 66+/-2.5, K_G 0.58+/-0.09 |

Reading:
- **Two points both near/below the knee are near-useless under noise** (V_G 125+/-77, correlation ~1.0: essentially one combination, exactly the Stage-2 result that a single curve fixes only a combination).
- **Two points that straddle the knee** (one well below K_G, one well above) already identify both at 15% noise.
- **3-5 log-spaced points** give stable, lower-correlation estimates.
- **Minimum viable design:** at least one concentration clearly **below** K_G*Gref and one clearly **above** (spanning the saturation), ideally 4-5 log-spaced points with replication; the exact concentrations depend on Gref, which is unknown.

## Result 2: V_G and U are confounded (answers final question 6)

The uptake term is `V_G*U*...`, so a fit assuming U = 1 returns the **product V_G*U**:

| data generated with U | fit (U assumed 1) returns V_G | = 60*U ? |
|---|---|---|
| 0.8 | 48.0 | 48.0 yes |
| 1.0 | 60.0 | 60.0 yes |
| 1.3 | 78.0 | 78.0 yes |

So **U is confounded with V_G**. Separating them needs either (a) the assay performed at the resting capacity (U = 1, e.g. initial-rate uptake in an unperturbed preparation) or (b) an independent measurement of U during the assay. K_G is unaffected by U (it is a ratio), so K_G remains identifiable from the curve shape.

## What this means for the real data

- A real fit requires a concentration curve **straddling the knee**, on the model's normalized axis (needs Gref), on the model timescale (needs the time map), at known U. No retrieved dataset meets all four.
- Schlag 1998 has a true Vmax/Km curve but in cortical culture, fold-only in the abstract, and off the model axis - so it supports a **relative** change (2x Vmax and 2x Km), not absolute V_G/K_G.
- Dvorzhak/Thomas are single-point and the wrong compartment/timescale.

## Honest status

- **Method works** on synthetic data when the design straddles the knee (demonstration only).
- **No real fit is justified**, because no real dataset supplies a knee-spanning uptake curve on the model's axis at known U with a defensible time map. The missing pieces are specific and named (Gref, time map, a striatal astrocytic concentration curve, U), not vague.

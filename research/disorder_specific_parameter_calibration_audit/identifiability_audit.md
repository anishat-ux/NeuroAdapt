# Identifiability audit

Independent check of the identifiability claims against the equations and the re-run verification scripts. Scripts were executed read-only this stage.

## Re-run results (read-only)

`research/experimental_model_compatibility/tools/estimability_test.py` and `relaxation_check.py` reproduce:
- **s_G auto-recompute:** residual at G=1 is 0 to ~3.6e-15 across V_G∈{30..90}, K_G∈{0.2..1.5} → a resting glutamate level carries zero information about V_G/K_G.
- **Single-curve observability:** only the slope `m = V_G·K_G/(K_G+1)² + k_G` is observable; V_G=60/K_G=0.5 and V_G=54/K_G=0.8 share m=23.33/h and give relaxation curves differing by RMS 3.0e-4 (indistinguishable); a genuinely different m (V_G=90/K_G=1.0, m=32.5) differs by RMS 1.0e-2.

These confirm the V_G/K_G joint-identifiability and s_G claims.

## Claim-by-claim verdict

| Claim | Equation basis | Verdict |
|---|---|---|
| **V_G·U product confound** | E2 uptake is `V_G·U·G/(K_G+G)`; V_G and U appear only as the product V_G·U | **Correct.** V_G cannot be separated from capacity U. |
| **V_G/K_G joint identifiability** | linearization gives single slope m; verified by script | **Correct.** Separation needs a ≥2-concentration curve on a physical axis (Gref) + time map. |
| **eta2/lambda2 structural degeneracy** | E10 with `P2 = psi2·e2·(…)`, `Q2 = lambda2·e2·s_DA`; psi2=0 (confirmed tier-H default) ⇒ E10 reduces to `eta2·g_C·(−Q2·(W2−W_min))` = `−eta2·lambda2·g_C·e2·s_DA·(W2−W_min)` plus recovery | **Correct and exact.** With psi2=0, eta2 and lambda2 enter only as the product eta2·lambda2. Separate values are unidentifiable. |
| **r7/k_X7 near-degeneracy near Reference** | r7 enters the P2X7 activation `x7` (normalized threshold ratio, default 300, uncalibrated); k_X7 scales x7 in E6 | **Plausible/local, correctly scoped.** The package qualifies it as "local, near Reference," consistent with a near-flat x7 sensitivity at default; not claimed as exact. Acceptable. |
| **k_E with frozen k_T** | E4: `… − k_T·Nu − J_ect`, `J_ect = k_E·(1+eps_M·Mp)·Nu`; both act on the Nu pool | **Correct.** A single steady Nu pool mixes k_E-driven conversion and k_T turnover; they are not separable from pool level alone. k_T is frozen (not in the 17). |
| **k_Cy/k_off confounding** | E6: k_Cy multiplies the drive `(1−Mr)·ĉ·Gamma`; k_off multiplies `−Mr` | **OVERSTATED.** These enter **structurally distinct terms** (a saturable drive term vs a linear decay term), so they are **not exactly degenerate** like eta2·lambda2. They can trade off for a given steady Mr, but a transient would in principle distinguish them. The summary table's phrasing "only a combination is observable" is too strong. |

## Finding

- **ID-1 (minor/wording):** The claim that "k_Cy and k_off are jointly confounded — only a combination is observable from a reactivity relaxation" (in `parameter_translation_and_identifiability.md`, microglia section and the summary-confounds table) **overstates** the degeneracy. Unlike eta2·lambda2 (exact, verified) and V_G·U (exact product), k_Cy and k_off enter different functional forms in E6 and are not strictly non-identifiable; they are only *practically* confounded at steady state. The prior cross-disorder stage described k_off as "conditionally" confounded — the more accurate wording.
- This overstatement does **not** change any classification: MDD/BD/SCZ/ADHD k_Cy and k_off are E or D for evidence reasons (a cytokine level can't set a gain) regardless of the exact degeneracy, so the conclusion is unaffected.

## Everything else

The V_G·U, V_G/K_G, eta2·lambda2, r7/k_X7, and k_E/k_T statements accurately describe the implemented equations, and the two scripts independently confirm the glutamate claims. The identifiability structure genuinely blocks independent estimation of V_G, K_G, eta2, lambda2 (and, with frozen partners, k_E) before any evidence question — so the identifiability-based half of the "no A/B" argument is sound.

## Verdict

Identifiability claims are correct except for the single overstated k_Cy/k_off "only a combination observable" phrasing, which should be softened to "practically confounded at steady state (not an exact structural degeneracy)." No classification or conclusion depends on the overstatement.

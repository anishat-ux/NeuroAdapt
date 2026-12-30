# Parameter translation and identifiability

Research only. Equation-level mapping for the 17 adjustable parameters, the translation each would require, the confounds that block independent estimation, and the four-way distinction between measurable / identifiable / estimable / calibrated. Equations read from `src/neuroadapt_model/`; identifiability facts re-confirmed this stage by re-running `research/experimental_model_compatibility/tools/estimability_test.py` and `relaxation_check.py`.

## The four distinct properties (not interchangeable)

For any parameter to receive a defensible disorder value, all four must hold:
1. **Biologically measurable** — a real experiment can measure the quantity.
2. **Mathematically identifiable in NeuroAdapt** — the parameter is not confounded with another into a single observable.
3. **Estimable from available evidence** — a specific existing measurement, in the right process/compartment/units, pins it.
4. **Calibrated and validated** — the value is set and checked against independent data.

Across all 17 parameters, **no cell satisfies (3)** for any disorder, and several fail (2). None reaches (4).

## Registry (authoritative: defaults and units)

| Parameter | Unit | Reference default | Equation it enters |
|---|---|---|---|
| V_G | 1/h | 60.0 | E2 uptake `V_G*U*G/(K_G+G)` |
| K_G | – | 0.5 | E2 half-saturation |
| phi_Ca | – | 1.0 | E3 calcium gain (observational) |
| tau_Ca | h | 0.05 | E3 calcium time constant (observational) |
| a_N | 1/h | 3.0 | E4 nucleotide release |
| k_E | 1/h | 6.0 | E4/E5 ectonucleotidase conversion |
| k_Ad | 1/h | 12.0 | E5 adenosine clearance |
| r7 | – | 300.0 | E6 P2X7/P2Y12 threshold ratio |
| s_M | – | 1.0 | E6 microglial sensing capacity |
| k_X7 | 1/h | 0.5 | E6 P2X7-type drive to reactivity |
| k_Cy | 1/h | 0.02 | E6 cytokine feedback to reactivity |
| k_off | 1/h | 0.1 | E6 reactivity decay |
| eta1 | 1/h | 0.2 | E9 D1 plasticity rate |
| kappa1 | – | 1.0 | E9 D1 potentiation gain |
| eta2 | 1/h | 0.2 | E10 D2 plasticity rate |
| lambda2 | – | 0.5 | E10 D2 depression gain |
| M_bias (M) | – | 0.0 | abstract circuit-bias |

## Glutamate parameters V_G, K_G (E2)

Equation: `dG/dt = s_G*r - V_G*U*G/(K_G+G) - k_G*G`, G normalized (G0=1).

- **Translation required:** physical uptake `Vmax*[Glu]/(Km+[Glu])` maps to the model only with `K_G = Km/Gref` and `V_G = Vmax/Gref` (per model-hour). Both scaling constants — the physical resting ambient glutamate **Gref** and the **model-hour-to-real-time** mapping — are unknown.
- **Identifiability (re-confirmed):** `s_G` is auto-recomputed so `dG/dt=0` at G=1 for *any* (V_G, K_G) — verified: residual at G=1 is 0 to ~3.6e-15 across V_G∈{30..90}, K_G∈{0.2..1.5}. So a resting level carries zero information. A single relaxation curve observes only `m = V_G*K_G/(K_G+1)^2 + k_G` — verified: V_G=60/K_G=0.5 and V_G=54/K_G=0.8 share m=23.33/h and give curves differing by RMS 3.0e-4 (indistinguishable). V_G also enters only as the product `V_G*U`, confounding it with capacity.
- **Why no disorder reaches A/B:** MDD expression-decrease and SCZ data are not uptake kinetics, are the wrong compartment/region, lack Gref and the time map, and (MDD) have a sign conflict with MRS. Even a perfect two-concentration uptake curve could not be placed on the model's axes without Gref and the time mapping.

## Calcium parameters phi_Ca, tau_Ca (E3)

Observational: the calcium-to-circuit coupling rho_A=0, so Ca feeds nothing. Even a measured calcium gain or time constant could not be validated against any model outcome, and a measured ms/s time constant is not the model's hour-scale tau_Ca. No disorder data anyway. **All E.**

## Purinergic parameters a_N, k_E, k_Ad, r7 (E4/E5/E6)

- **a_N** (release), **k_E** (conversion), **k_Ad** (clearance) are first-order rates in 1/h with no matching disorder measurement in the right compartment.
- **k_E with frozen k_T:** nucleotide dynamics mix conversion (k_E) and a frozen turnover (k_T); a single pool measurement cannot separate them.
- **r7** is a normalized P2X7/P2Y12 threshold ratio (default 300, explicitly uncalibrated). A receptor expression level (e.g. MDD P2Y12 protein up, Böttcher 2020) is not a threshold ratio. **All E.**

## Microglia/cytokine parameters s_M, k_X7, k_Cy, k_off (E6/E7)

- **s_M** (sensing capacity), **k_X7** (P2X7 drive): a transcript, a marker, or a TSPO-PET binding value is not a sensing capacity or a drive rate; Mr is an abstract scalar.
- **k_Cy** (cytokine feedback gain): Cy = q_M*Mr − k_C*Cy with **q_M and k_C frozen**; at steady state a cytokine *level* reflects q_M*Mr/k_C and cannot identify the feedback gain k_Cy.
- **k_Cy and k_off are practically confounded at steady state** — they trade off for a given resting Mr. This is **not** an exact structural degeneracy (unlike eta2·lambda2): in E6, k_Cy multiplies the saturable drive `(1−Mr)·ĉ·Gamma` while k_off multiplies the linear decay `−Mr`, so they enter distinct terms and a transient could in principle distinguish them. No disorder data constrains either way.
- Disorder evidence is levels/binding that do not map to these parameters and conflict across PET vs postmortem. Best cases reach only D (contradictory: MDD s_M, MDD k_X7, SCZ s_M). **No A/B.**

## Plasticity parameters eta1, kappa1, eta2, lambda2 (E9/E10)

- **eta2 and lambda2 are exactly structurally degenerate** (enter E10 only as a product, psi2=0): only the product is identifiable, so separate values can never be assigned from any evidence.
- **r7/k_X7** are additionally locally near-degenerate near the Reference.
- Plasticity rates/gains are in model units with no measured counterpart; MDD reward imaging/behavioral RL parameters (Keren 2018, Huys 2013) are not a rate or gain in model-hours (directional C for kappa1 at most). **No A/B.**

## M_bias (M)

Abstract circuit-bias knob (default 0). The robust disorder dopamine findings (SCZ presynaptic elevation; ADHD DAT) map to the *frozen* dopamine coupling, not to M_bias or any adjustable parameter. **E.**

## Summary of blocking confounds

| Confound | Parameters | Effect |
|---|---|---|
| s_G auto-recompute | V_G, K_G | resting level uninformative |
| single-curve slope m only | V_G, K_G | only the combination identifiable |
| product V_G·U | V_G, U | V_G confounded with capacity |
| frozen q_M, k_C | k_Cy | a cytokine level can't set the gain |
| k_Cy–k_off (practical, not exact) | k_Cy, k_off | trade off at steady state; distinct terms in E6, so not an exact degeneracy |
| eta2·lambda2 exact | eta2, lambda2 | separate values impossible |
| r7–k_X7 local | r7, k_X7 | near-degenerate at Reference |
| k_E with frozen k_T | k_E | conversion not separable from turnover |
| frozen dopamine coupling | (M_bias) | dopamine evidence has no adjustable target |

## Conclusion

Every adjustable parameter fails at least one of (measurable / identifiable / estimable), and none is calibrated-and-validated for any disorder. The identifiability structure alone blocks A/B for V_G, K_G, eta2, lambda2 (exact confounds/degeneracies) and, with frozen partners, k_E and r7 even before the evidence gap; k_Cy and k_off are additionally only practically separable; the evidence gap blocks the rest. No disorder–parameter cell supports a defensible numerical change.

# Module trace and parameter-label audit (UI refinement)

No equation, parameter value, protocol, reference condition, hash, finding or experiment configuration was changed
(`src/`, `configs/`, `experiments/`, `evidence/`, `docs/` are byte-identical before and after; checked by sha256).

## "P1, P2, P3" identifiers
No adjustable parameter is named P1-P3. Generic identifiers that did appear in the UI:
| Where | What it really is | Change |
|---|---|---|
| Chart markers "P1, P2..." | stimulation pulse numbers | "Pulse k" (or "#k" when n > 4) |
| `kappa1`, `lambda2` equation text "algebra P1 / Q2" | derived drives in `algebra.py` (not parameters) | named: D1 potentiation drive P1, D2 depression drive Q2; glossary in Tutorial > Parameter dictionary |
| "G1-G4" | glial presets (`scenarios.PRESETS`) | shown with the engine's own description, e.g. "G1 · astrocytic glutamate-uptake capacity (V_G)" |
| Fixed-parameter table | raw symbols | registry description (verbatim) first, symbol second |
| Protocol dicts `{'n': 4, ...}` | protocol values | "Number of stimulation pulses (n) = 4; ..." |

Derived quantities (source `algebra.py`): P1 = kappa1·e1·s_DA; Q1 = lambda1·e1·(1 − s_DA); P2 = psi2·e2·(1 − s_DA)
(identically 0, psi2 = 0); Q2 = lambda2·e2·s_DA.

Label system: "Scientific name (symbol)" everywhere (`param_guide.display`), sliders "Name (symbol, unit)", symbol/unit/range
in small text under each slider, effect of increasing/decreasing in a popover and in the tooltip.

## Modules (trace result)
| Module | Status |
|---|---|
| Dopamine-related input (A, tau_p) | protocol input; changes E1 and everything downstream |
| Repeated input (n, T_int, T_rec) | protocol input; n/T_int change eps(t); T_rec only the horizon |
| Astrocytic glutamate uptake (V_G, K_G) | connected, E2 |
| Astrocytic calcium response (phi_Ca, tau_Ca) | computed but OBSERVATIONAL: only Ca changes (rho_A = 0) |
| Purinergic signaling (a_N, k_E, k_Ad, r7) | connected, E4/E5/x7 |
| Microglial state (s_M, k_X7, k_Cy, k_off) | connected, E6/E7/Mp |
| Synaptic plasticity (eta1, eta2, kappa1, lambda2) | connected, E9/E10 |
| Stress & repair reserve | always on (E11/E12), no adjustable control |

The Explore "Model module" selector (renamed "Variables shown (display only)") and the Visualize group selector are
display-only: they never reached the engine. The new **Model Modules** page runs the real engine (Reference vs modified).

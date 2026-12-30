# Slider functionality audit

Testing only; no slider ranges or behavior changed. Backend verification of the wiring the UI uses.

## Verified

- **Value fidelity:** slider values pass to the engine unchanged (V_G=40, K_G=1.2, k_Cy=0.05 all round-trip exactly as engine overrides).
- **Bounds:** slider option ranges equal the registry `sample_range` (V_G [20,100], k_Cy [0,0.2], eta2 [0.02,1]); the slider always includes the Reference value.
- **Expected effect:** a sensitive parameter changes outputs (V_G=55 -> peak stress 0.11 to 41.9); an observational one does not (phi_Ca=2.0 -> peak stress unchanged), matching the model documentation.
- **Preset vs manual:** a primary profile run from saved values lands in the "primary" comparison group; a run with unsaved slider changes is labeled "exploratory", so the two are distinguishable in storage and on the page.

## Known identifiability facts, checked against the live engine

| Issue | Check | Result |
|---|---|---|
| eta2 / lambda2 structural degeneracy | two settings with the same eta2*lambda2 product | identical trajectory hash -> confirmed inseparable |
| V_G / K_G joint identifiability + abrupt boundary | V_G=55 vs Reference | S_peak jumps 0.11 -> 41.9 (abrupt boundary; documented) |
| r7 / k_X7 local near-degeneracy | documented in prior research; near-silent at Reference | consistent (not separately re-run here) |
| V_G / U capacity confounding | uptake term is V_G*U (prior stage) | documented; UI does not expose U as a slider |
| trace-limited effects (phi_Ca, tau_Ca, eta1/kappa1) | phi_Ca observational check | confirmed no outcome change at rho_A=0 |

## User-facing explanations

Each adjustable parameter has a verified guide entry (`app/core/param_guide.py`) with a plain-language name, where it enters the equations, what it represents, the effect of increasing/decreasing, and an explicit **limitation** line (e.g. "normalized to baseline, not a concentration"; "OBSERVATIONAL ... no downstream effect at rho_A=0"; "a normalized ratio, NOT an experimentally established affinity"). These are accurate and do not overclaim.

## Gaps (all P3/optional)

- The sliders do not actively warn when a user moves a confounded pair together (V_G+K_G, eta2+lambda2, k_Cy+k_off) or crosses a class boundary; the information exists in the per-parameter limitation text but not as a live prompt (I05).
- The interface conveys that ranges are exploratory via the per-parameter limitation text and the About page, rather than a single prominent banner on the slider panel. Adequate, could be stronger.

## Verdict

Sliders behave as intended: correct values, respected bounds, expected effects, and honest explanations including the degeneracy/confounding cases. No P0/P1; the improvements are optional live hints.

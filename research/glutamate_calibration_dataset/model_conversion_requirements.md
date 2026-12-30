# Model-to-experiment conversion requirements

Research only. Verified directly against `src/neuroadapt_model/equations.py` and `baseline.py`.

## Verified equation facts

- **Uptake term (E2, rhs):** `dG = s_G*r - V_G*U*G/(K_G+G) - k_G*G`. The uptake is `V_G * U * G/(K_G+G)` - a Michaelis-Menten (Hill-1) saturation in G, **scaled by the capacity state U**. So V_G and U enter the uptake magnitude **as a product V_G*U**.
- **U (E8):** `dU = (1-U)/tau_U + k_UG*[G-G_a]+*(U_max-U) - U*(k_UC*[c-c0]+ + k_UD*H_D)`. U is a dynamical state, baseline 1, that rises with sustained high glutamate and falls with cytokines/exposure. During a protocol U moves; at rest U = 1.
- **k_G:** a separate linear diffusional loss `-k_G*G` (default 10/h, frozen). It does NOT enter the uptake term; it adds to the baseline balance and to the relaxation slope.
- **s_G recalculation (baseline.py):** `s_G = (V_G/(K_G+1) + k_G)/r0`. This is the steady-state identity that forces `dG = 0` at the Reference (G = U = 1, r = r0). It is recomputed for whatever V_G, K_G are set.
- **Normalization:** G0 = U0 = 1 are **imposed** (baseline.py, `x0 = (1,1,0,1,1,...)`). G0 = 1 is a definition, not a measured concentration.
- **Nature of the term:** it is an **effective/phenomenological** Michaelis-Menten uptake of an ambient pool, not a mechanistic transporter-cycle model. Its "Km" (K_G) is a half-saturation of the normalized ambient pool, not a transporter affinity.

## The conversion, step by step

Physical astrocytic uptake: `J_phys(c) = Vmax * c/(Km + c)`, c in concentration, Vmax in concentration/time.
Define `G = c/Gref`, with Gref the physical resting ambient glutamate that the model pins to G0 = 1. Substitute:
```
J_phys = Vmax * (G*Gref)/(Km + G*Gref) = Vmax * G/(Km/Gref + G)
```
Match to the model uptake at U = 1, `V_G * G/(K_G + G)`:
```
K_G       = Km / Gref                         (dimensionless)
V_G*Gref  = Vmax   per model-hour             => V_G = Vmax/Gref, in 1/(model-hour)
```

## Required conversion factors (and their status)

| Factor | Needed for | Status |
|---|---|---|
| **Gref** (physical resting ambient glutamate) | K_G = Km/Gref; V_G = Vmax/Gref | **Unknown.** G0 = 1 is defined, not measured. Candidates span 25 nM (sensor, Herman 2007) to 1.5-4 microM (microdialysis, Thomas 2009): a ~60-160x range. No single defensible striatal value. |
| **Model-time-to-physical-time map** | converting Vmax (per second) to V_G (per model-hour) | **Unknown.** The engine runs in hours; assays report per second. No defensible mapping, and one must not be chosen just to make V_G "look right". |
| **U during the assay** | the fit returns V_G*U, not V_G | Known only if the assay is at rest (U = 1). An activated/perturbed preparation confounds V_G with U. |
| **Background clearance k_G** | it adds to the resting balance and relaxation, not to the uptake isotherm | Frozen at 10/h; a steady-state or relaxation fit must account for it; an isotherm (initial-rate uptake vs c) does not involve it. |

## Consequences

1. **Gref is not defensibly known**, so neither K_G (= Km/Gref) nor V_G (= Vmax/Gref) can be placed on the model axis from a physical Km/Vmax.
2. **The time map is not defensibly known**, so an absolute V_G cannot be set even with Gref.
3. **V_G and U are confounded** in the uptake magnitude (verified numerically, see `parameter_fit_identifiability.md`): a fit returns V_G*U.
4. **G0 = 1 must not be read as a measured concentration.** The model's half-saturation K_G = 0.5 means "half the resting ambient level", which is three to four orders below the transporter Km across the plausible Gref range - so a transporter Km is the wrong quantity for K_G.

A defensible conversion therefore needs, at minimum, a measured Gref, a justified time map, an assay at known U, and a concentration-resolved uptake curve. None of the four is currently available.

# Glutamate calibration: exact derivation

Research only. No equation, engine, Reference, profile, slider, UI or experiment file was changed. Numbers reproduced by `tools/estimability_test.py` and `tools/relaxation_check.py`.

## 1. The physical Michaelis-Menten uptake

Astrocytic transporter uptake of glutamate:
```
J_phys([Glu]) = Vmax * [Glu] / (Km + [Glu])          Vmax in (concentration / time), Km in concentration
```

## 2. The actual NeuroAdapt glutamate equation (E2)

From `src/neuroadapt_model/equations.py`:
```
dG/dt = s_G * r  -  V_G * U * G / (K_G + G)  -  k_G * G
```
where `G` is the normalized ambient extracellular glutamate (baseline `G0 = 1`), `U` the normalized astrocytic uptake capacity (baseline 1), `r` the presynaptic release drive (baseline `r0 = 1 - eps_pre*a1_0`), `s_G` a derived release scale, `k_G` a diffusional loss rate. Units: `V_G`, `k_G` in 1/h; `K_G`, `G`, `U` dimensionless.

## 3. The Reference calibration constraint (this is the key fact)

From `src/neuroadapt_model/baseline.py`, `s_G` is not free; it is solved so that `dG/dt = 0` at the Reference (`G = U = 1`, `r = r0`):
```
s_G = ( V_G / (K_G + 1) + k_G ) / r0                 [E2 steady-state identity]
```
Substituting back, `dG/dt = 0` at `G = 1` holds **for any (V_G, K_G)**: `s_G` absorbs the choice. Verified numerically (`estimability_test.py`): the steady-state residual at `G = 1` is 0 (to rounding) for V_G in {30..90} and K_G in {0.2..1.5}.

**Consequence 1.** The resting glutamate level (G0 = 1) carries **zero information** about `V_G` or `K_G`. Any resting-level measurement is consistent with every (V_G, K_G) pair. Only the **dynamics** (relaxation after a perturbation) differ.

## 4. Normalized form and the required scales

Write the physical ambient glutamate as `[Glu] = G * Gref`, where `Gref` is the (unknown) physical resting ambient concentration that the model pins to `G0 = 1`. Substitute into the physical Michaelis-Menten uptake and compare term-by-term with E2's uptake `V_G * U * G / (K_G + G)` (at `U = 1`):
```
K_G   = Km / Gref                              (K_G is the Km measured in units of Gref)
V_G   = Vmax / Gref      (per model-hour)      (so Vmax_phys = V_G * Gref per model-hour)
```
Two scaling constants are therefore required, and both are missing:
- **Gref** — the physical resting ambient glutamate. The model DEFINES `G0 = 1`; it is not measured. Plausible values span ~25 nM (sensor, Herman & Jahr 2007) to ~1.5-4 microM (microdialysis, Thomas 2009), a ~60-160x range.
- **The model-time-to-physical-time mapping** — to compare a measured rate (per second) with `V_G` (per model-hour).

Measured vs unknown:
| Quantity | Measured? | Source |
|---|---|---|
| Km (transporter) | yes, 18-97 microM | Arriza 1994 (cloned human EAAT) |
| Vmax (fold change) | yes, 2x under cAMP | Schlag 1998 (cortical astrocyte culture) |
| Uptake fraction | yes, 40-80% | Petr 2015 (cell-type KO) |
| Clearance TauD | yes, 3.39 ms (WT) | Dvorzhak 2019 (striatum, cleft) |
| Gref | NO (defined as 1) | — |
| model-time mapping | NO | — |

## 5. Can the existing measurements compute V_G or K_G?

- From `K_G = Km/Gref`: with Km = 18-97 microM and the plausible Gref = 25 nM-4 microM, `K_G` would be 4.5-3880 (if Km is taken as the operative half-saturation). The model's K_G = 0.5 corresponds to Km = 0.5*Gref = 12.5 nM-2 microM, i.e. the model's half-saturation sits at **half the ambient level**, three to four orders of magnitude below the transporter Km. So the transporter Km is simply not the quantity K_G represents, and plugging it in is invalid.
- From `V_G = Vmax/Gref`: Vmax is not reported in absolute model-compatible units in the striatal/ambient compartment; only a fold change (Schlag) and fractions (Petr) exist. Without Gref and the time map, no absolute V_G.

**Neither V_G nor K_G can be computed from the existing measurements.** The essential missing scales are Gref and the time mapping; and the one directly scale-free quantity (transporter Km) is on the wrong scale.

## 6. Can V_G and K_G be estimated independently?

No - not even jointly from a single curve. Linearizing E2 about the baseline (small step dG, U and r frozen):
```
d(dG)/dt = -( V_G*K_G/(K_G+1)^2 + k_G ) * dG
```
so a single relaxation curve observes only the slope
```
m = V_G*K_G/(K_G+1)^2 + k_G.
```
Different (V_G, K_G) with the same `m` are indistinguishable. Verified with the full nonlinear E2 (`relaxation_check.py`): V_G=60/K_G=0.5 and V_G=54/K_G=0.8 share m = 23.33/h and give relaxation curves differing by RMS 3.0e-4 (indistinguishable), whereas V_G=90/K_G=1.0 (m = 32.5/h) differs by RMS 1.0e-2 (distinguishable).

To separate V_G and K_G you need the **curvature** of the saturating term, i.e. the uptake at (at least) two different glutamate concentrations - two equations in two unknowns. That requires G on a physical axis (Gref) and the time mapping. So:
- **One relaxation/clearance curve** -> fixes the combination `m` only.
- **A two-or-more-concentration uptake curve + Gref + time map** -> could fix V_G and K_G jointly.
Neither dataset exists in the model's compartment and timescale.

## 7. Summary

- `V_G`: not computable, not independently estimable now. Convertible only once Gref, the time map, and a concentration-resolved uptake curve exist.
- `K_G`: same; and the transporter Km is the wrong scale for it.
- The baseline `G0 = 1` is a definition, not a measurement, and the calibration makes it uninformative for these two parameters.

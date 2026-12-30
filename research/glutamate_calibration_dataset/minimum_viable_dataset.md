# Minimum viable dataset

Research only. The minimum real dataset that would make a defensible V_G/K_G fit possible, stated as required measurements (not a lab protocol). Derived from `model_conversion_requirements.md` and `parameter_fit_identifiability.md`.

## Essential measurements (all required)

1. **Compartment: astrocytic uptake of ambient extracellular glutamate.** Not synaptic-cleft transients, not total tissue clearance, not transporter expression. The model's G is an ambient extrasynaptic pool cleared by astrocytic capacity.
2. **A concentration series spanning the saturation knee.** At least one glutamate concentration clearly **below** and one clearly **above** the half-saturation, so the curve's curvature is sampled; 4-5 log-spaced concentrations with replication are strongly preferred (two points both below the knee do not identify the parameters under realistic noise).
3. **Uptake rate measured at each concentration, in absolute units** (amount per time per tissue/cell measure), so Vmax and Km can be fitted - not a single operating point and not a fold change alone.
4. **Astrocytic uptake distinguished from neuronal uptake and other clearance** (e.g. selective transporter block such as DHK/TFB-TBOA, or a cell-type-specific preparation), because E2's uptake is astrocytic-capacity-scaled.
5. **The resting ambient glutamate concentration Gref in the same preparation**, to place the model's G0 = 1 on a physical axis (K_G = Km/Gref, V_G = Vmax/Gref). Without Gref the curve cannot be mapped to the model.
6. **Time information: the assay's time base and a justified mapping to the model hour**, so a per-second Vmax becomes a per-model-hour V_G. If the model timescale is instead treated as an explicit modeling choice, that choice must be stated, not fitted to make V_G look plausible.
7. **Replication and uncertainty** (n, SD/SE per concentration), so the fit returns a joint confidence region and the V_G-K_G correlation.

## Helpful but not essential

- **An independent estimate of the uptake-capacity state U during the assay** (or confirmation that the preparation is at rest, U = 1). Because the fit returns the product V_G*U, knowing U separates V_G from U; otherwise only V_G*U is identified. Initial-rate uptake in an unperturbed preparation gives U = 1 by construction, which is the simplest way to satisfy this.
- **Striatal / nucleus-accumbens tissue** specifically. A comparable corticostriatal region is acceptable if striatal data are unavailable, but regional match raises confidence.
- **The same preparation measured under a controlled perturbation** (to anchor a relative disorder-direction target as well as the absolute Reference).

## Why each essential item is essential

- Items 2-3 are what mathematically separates V_G from K_G (the knee-spanning curve); without them only a combination is identifiable.
- Items 1 and 4 are what make the measured process the SAME process as E2's astrocytic ambient uptake; without them the data describe a different compartment.
- Items 5-6 are the two conversion factors (Gref, time map) that place the curve on the model's normalized, hours axis; without them a fit has no units in common with the model.
- Item 7 is what turns a fit into a defensible estimate with stated uncertainty rather than a point number.

## Minimal summary

A **striatal (or corticostriatal) astrocyte-specific initial-rate glutamate-uptake curve**, 4-5 concentrations straddling the half-saturation, in absolute rate units, with the resting ambient glutamate measured in the same preparation and the assay at rest (U = 1), plus a stated model-time mapping and per-concentration replication. That single dataset would allow a joint V_G/K_G fit (with V_G identified because U = 1), reported with uncertainty and correlation.

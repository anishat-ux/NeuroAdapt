# Scientific evidence summary

Consolidated from the existing research folders (evidence audit, quantitative reconstruction, conversion audit, dataset acquisition, model compatibility, cross-disorder evidence). No new searches; no new numbers. Sources and verification live in those folders.

## 1. Direct experimental evidence (measured, but on the wrong compartment/scale for direct calibration)

- Cloned human glutamate-transporter Km, roughly 18-28 microM (oocytes) and 48-97 microM (mammalian cells) (Arriza 1994) - transporter affinity, not the model's normalized ambient half-saturation.
- Striatal glutamate clearance: resting ~1.5 microM, uptake rate ~7.4 microM/s, T80 ~3.2 s (Thomas 2009) - applied-bolus, seconds timescale.
- Single-synapse perisynaptic glutamate decay TauD 3.4 ms (WT) vs 11.3 ms (Huntington) (Dvorzhak 2019) - synaptic cleft, milliseconds; the best regional match but not the ambient pool.
- Astrocytic glutamate-uptake Vmax and Km both roughly doubled by cAMP (Schlag 1998) - a functional direction, fold-only.
- Cell-type uptake split: ~80% astrocytic, ~40% neuronal Vmax reduction on deletion (Petr 2015) - relative.
- Disorder proxies (expression/level, not rate/function): MDD transporter mRNA down ~0.65-0.85 fold (Choudary 2005); MDD CSF IL-6/TNF and TSPO higher (Enache 2019); schizophrenia functional uptake unchanged (O'Donovan 2024, null); contradictory astrocyte-profile and TSPO findings across studies.

## 2. Published computational-model evidence

- Astrocytic glutamate models use an explicit transporter cycle (Flanagan 2018) - incompatible structure with the model's single lumped term.
- Neuroinflammation ODE models separate M1/M2 and named cytokines (Vaughan 2018, TBI) - different state partition.
- Cortico-striatal plasticity frameworks support the three-factor (dopamine-gated D1/D2) *form* (Gurney 2015; Shen 2008) - no transferable rate.
- None supplies a parameter value transferable into NeuroAdapt's units.

## 3. Mathematical properties verified IN NeuroAdapt (hold regardless of biology)

- The Reference calibration recomputes the glutamate release scale so resting glutamate stays at 1 for any V_G, K_G - so a resting level cannot constrain them.
- A single relaxation/clearance curve constrains only the combination V_G*K_G/(K_G+1)^2 + k_G, not V_G and K_G separately; separating them needs multiple concentrations spanning the saturation knee.
- Uptake depends on the product V_G*U, so V_G is confounded with the capacity state U.
- eta2 and lambda2 enter only as their product (with psi2 off): structurally inseparable.
- r7 and k_X7 are locally near-degenerate and nearly silent near the Reference.
- V_G and K_G sit near an abrupt recovery/persistent boundary; small changes can flip the outcome.
- k_Ad and tau_Ca are clean first-order rate/time constants mathematically (convertible in principle, but no matching measurement).

## 4. Exploratory assumptions (chosen, not measured)

- Every Reference parameter value is an exploratory placeholder giving a self-consistent baseline.
- The model timescale (model hours) and the glutamate reference concentration (baseline = 1) are modeling choices, not measurements.
- Astrocytic calcium is observational (its downstream coupling rho_A is off).
- The four disorder-inspired profiles equal the Reference by decision, pending evidence.

## 5. Unknown or uncalibrated biological quantities

- Absolute V_G and K_G on a physical scale; the physical ambient glutamate (Gref); the capacity U during any assay.
- CNS cytokine-feedback and reactivity-decay rates (only levels/phenotypes are measured).
- Disorder-specific functional (not expression) measurements in striatum.
- Plasticity rates in the model's synaptic-strength units.

## 6. Most important evidence gaps and the measurements that would resolve them

| Gap | Measurement that would resolve it |
|---|---|
| V_G / K_G not on a physical scale | striatal astrocyte-specific glutamate-uptake curve across >=2 concentrations spanning the knee, in absolute units, with the resting ambient level in the same tissue, at rest (U=1) |
| Model time not mapped to real time | a decision/derivation mapping one model hour to a physiological interval |
| V_G vs U confound | an independent measurement of uptake capacity during the uptake assay |
| Disorder direction vs magnitude | functional (not expression) disorder-specific striatal measurements, subgroup-resolved |
| Cytokine/microglial rates | CNS cytokine or reactivity *rate* measurements, not levels |

## Bottom line

The *forms* of the model's mechanisms are standard and literature-grounded; the *numbers* are exploratory and currently uncalibratable, and no disorder-specific value is defensible. This is stated consistently in the application and the research record.

# Calibration recommendation

Research only. No engine, Reference/calibration, profile, slider, UI or experiment file was changed; no parameter value assigned; nothing committed. This is the final recommendation for the glutamate subsystem.

## Recommendation

**Do not calibrate V_G or K_G now, and leave the Reference values unchanged.** No retrieved real dataset can place a knee-spanning astrocytic uptake curve on the model's normalized, hours-scale axis at known capacity U, so a fit would be unjustified. A failed/declined fit is the correct outcome here; forcing numbers would manufacture false precision.

## Answers to the final questions

1. **Did you find a real dataset that can quantitatively constrain the actual E2 uptake equation?** No. The retrieved studies are either the wrong compartment/timescale (Dvorzhak cleft-ms; Thomas applied-bolus seconds), the wrong scale (Arriza transporter Km), relative-only (Petr fractions; Schlag fold), or not tissue uptake (Wadiche turnover; Trinco archaeal mechanism; Ryan review).
2. **Can any existing dataset independently estimate V_G and K_G?** No. A single operating point (Thomas) or a single transient (Dvorzhak) fixes only a combination; Schlag's curve is off the model axis and fold-only. And even an ideal curve returns V_G*U, not V_G, unless U is known.
3. **If not, what exact missing information prevents it?** Four named items: (a) Gref, the physical resting ambient glutamate that sets G0 = 1 (unknown; candidates span 25 nM-4 microM); (b) a model-time-to-physical-time mapping; (c) a concentration-resolved astrocytic uptake curve spanning the saturation knee, in absolute units, in the right compartment; (d) the capacity U during the assay (to separate V_G from U). See `minimum_viable_dataset.md`.
4. **Strongest existing dataset and what it genuinely constrains?** Two, for different reasons. **Schlag 1998** (rat cortical astrocyte culture) is the only true Vmax/Km concentration curve and genuinely constrains a **relative** change (dbcAMP doubles both Vmax and Km); it cannot set absolutes (culture, off-axis, fold-only in the abstract). **Dvorzhak 2019** is the strongest **regional** match (striatum) and genuinely constrains a **relative** clearance change (TauD 3.3x longer under uptake block), but it is a cleft-ms process, not the ambient pool. Neither constrains an absolute V_G or K_G.
5. **Minimum viable dataset?** A striatal/corticostriatal astrocyte-specific initial-rate uptake curve, 4-5 concentrations straddling the half-saturation, absolute rate units, resting ambient glutamate measured in the same preparation, assay at rest (U = 1), a stated time mapping, and per-concentration replication (`minimum_viable_dataset.md`).
6. **Can U be independently estimated, or is it confounded?** Confounded with V_G: the uptake term is V_G*U, so a fit returns the product (verified: data at U = 1.3 fit to V_G = 78 = 60*1.3). U is separable only if the assay is at rest (U = 1) or U is measured independently. K_G (a ratio) is not affected by U.
7. **Which conclusions are real vs mathematical?** Real (from measurements): transporter Km 18-97 microM (Arriza); 2x Vmax/Km change under cAMP (Schlag); 40-80% astrocytic/neuronal uptake split (Petr); striatal TauD 3.39/11.28 ms (Dvorzhak); striatal clearance 7.4 microM/s, T80 3.2 s (Thomas); ambient glutamate ~25 nM-4 microM. Mathematical demonstrations only (synthetic): the fitting-design and V_G-U-confound results in `parameter_fit_identifiability.md`. The s_G compensation and the "single curve fixes a combination" facts are properties of the actual equations (not fits), verified in Stage 2 and here.
8. **Should the Reference values remain unchanged?** Yes. There is no defensible basis to change V_G or K_G, and the Reference calibration (s_G compensation) in any case keeps the resting state consistent for any values, so changing them would alter dynamics with no empirical support.

## Limitations

- Search was Europe PMC plus targeted title queries; classic tissue kinetic papers are sparsely indexed and some may hold usable concentration curves not surfaced here. Extracting Schlag 1998's full-text Vmax/Km figures is the most promising follow-up, though it would still be cortical culture and off-axis.
- Gref and the time mapping are modeling decisions as much as measurements; settling them is the single highest-leverage step and is prior to any fit.
- All synthetic results are method demonstrations and carry no biological weight.

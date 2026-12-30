# Calibration feasibility report

Research only. Builds on the dimensional and biological-transferability audits (`research/quantitative_parameter_conversion_audit/`) and the datasets in `experimental_measurements.csv`. No engine, Reference, profile, slider, UI or experiment code was changed; nothing committed. No arbitrary parameter tuning was performed.

## Preserved constraints (carried, not re-derived)

- V_G and K_G interact strongly and must be fitted jointly (boundary V* ~= 45.4 + 19.7 K_G).
- The model's glutamate reference concentration Gref is defined (G0 = 1), not experimentally anchored.
- eta2 and lambda2 are structurally degenerate while psi2 = 0 (only the product enters).
- r7 and k_X7 are locally near-degenerate at the Reference and near-silent there.
- k_Ad and tau_Ca are mathematically convertible but biologically uncalibrated.
- k_off is conditionally curve-fittable but has no clearly equivalent measurement.
- Simulation sensitivity is not biological validity.

## Candidate fitting targets, specified

### V_G and K_G (joint) - the only genuinely promising target

- **Model output:** the uptake term in E2, `V_G*U*G/(K_G+G)`, and the resulting ambient-G relaxation after a glutamate perturbation.
- **Measurement:** a glutamate clearance/uptake curve at several concentrations. The best regional data (Dvorzhak 2019 TauD in striatum; Thomas 2009 striatal clearance) are single-condition and on a ms/s cleft timescale, not the model's ambient hours pool.
- **Fit:** nonlinear least squares of the model uptake term (in physical units via Gref) against J([Glu]), or of the ambient-G decay against a clearance curve.
- **Parameters fitted:** V_G and K_G together. **Fixed:** Gref (a chosen scale), k_G (diffusional loss), U (capacity dynamics), the time mapping. **Confounded:** V_G with K_G; both with k_Ad/k_off/k_Cy only through the stress pathway, not the uptake term.
- **Time points:** at minimum two glutamate concentrations (to separate Vmax from Km); a full curve is better.
- **Uncertainty:** parameter covariance from the fit Jacobian, inflated for the Gref and time-mapping assumptions; report V_G and K_G as a joint confidence region, not two independent error bars.
- **Multiple conditions needed?** Yes - one operating point cannot fit two parameters, and the collinearity means even one curve gives an elongated joint region.
- **Realistic verdict:** calibratable **in principle**; the data at the model's compartment and timescale do not exist. What exists (Dvorzhak, Thomas) can anchor a **relative** change target (for example, a fractional TauD or uptake-rate change), not absolute V_G/K_G.

### tau_Ca

- **Model output:** E3 relaxation of the lumped Ca variable. **Measurement:** a fitted single-exponential astrocyte Ca2+ decay. None found for the lumped process; the data are microdomain/population durations.
- Fittable in principle from one clean decay curve, but (a) no such curve exists for the lumped process and (b) Ca is uncoupled at rho_A = 0, so the fit would change no outcome. **Not worth pursuing until rho_A is reconsidered.**

### k_Ad

- **Model output:** E5 single-exponential adenosine clearance (verified first-order). **Measurement:** a fitted extracellular adenosine clearance constant. None exists - the FSCV data are transient durations (Cechova, Nguyen), the one decay number is diffusion-confounded (Diez), and Dunwiddie measures formation. **Numerically fittable, biologically uncalibrated; no suitable data.**

### k_off (and k_Cy)

- **Model output:** E6 reactivity decay; observed rate is (drive + k_off). **Measurement:** a reactivity-resolution curve for a single index. The resolution literature measures transcriptome switching, motility and efferocytosis over days (different processes). **Fittable only if** a single-index resolution curve existed and the drive were known independently; confounded with k_Cy. **Not feasible now.**

### eta1, kappa1 (and eta2, lambda2)

- **Model output:** W1/W2 trajectories under paired stimulation. **Measurement:** LTP/LTD magnitude-time curves (Shen, Pawlak, Yagishita). These give direction and timing, not a rate in model units, and the model's W magnitude scale is not mapped to a physical one. eta1 and kappa1 are partly separable; **eta2 and lambda2 are not** (product only). **Form-supported, not fittable to a rate.**

## Demonstration policy

A synthetic fit of k_Ad was shown in the prior stage (`../quantitative_parameter_conversion_audit/tools/inverse_fit_demo.py`): it recovered the true value from model-generated data, demonstrating **numerical feasibility only, not biological calibration**. I did **not** repeat it here, and I did **not** fit any real dataset, because no real dataset in this inventory matches a model process closely enough to justify a fit (the closest, Dvorzhak TauD, is a cleft-ms process against the model's ambient-hours pool). Running a fit against it would produce a number with no defensible meaning. That restraint is the honest outcome of the feasibility assessment, not a gap left unexamined.

## Summary

| Parameter | Fitting target exists? | Suitable data available? | Realistic class now |
|---|---|---|---|
| V_G, K_G | yes (joint uptake curve) | no (wrong timescale/scale; single conditions) | C in principle; relative-change anchor only |
| tau_Ca | yes (Ca decay) | no (lumped-process tau absent); uncoupled | E (moot at rho_A=0) |
| k_Ad | yes (clearance curve) | no (durations/formation/diffusion only) | E (numerically B, biologically uncalibrated) |
| k_off, k_Cy | conditional | no (different processes) | E |
| eta1, kappa1 | form only | no rate data | D |
| eta2, lambda2 | no (degenerate) | n/a | E |
| r7, k_X7, s_M, a_N, phi_Ca, M_bias | no | no | E |

**No parameter can be given a defensible numerical value from the data in hand.** The most progress available is a **relative-change target** for glutamate clearance (Dvorzhak's 3.3x TauD prolongation under uptake impairment; Schlag's 2x Vmax/Km; Petr's 40-80% uptake fractions), usable to test *directions* of a joint V_G/K_G move once Gref and the time mapping are set, not to set an absolute value.

# Real-data fitting feasibility

Research only. Tests whether any existing real dataset can be fitted to an existing NeuroAdapt output without changing the equations. No engine/Reference/profile/slider/UI/experiment file changed; no real fit was run (reasons below). Synthetic demonstrations from earlier stages are kept separate and are not repeated.

## Candidate 1 - Dvorzhak 2019 TauD vs ambient G relaxation (the closest regional dataset)

- **Experimental observable:** perisynaptic glutamate decay time constant TauD = 3.39 ms (WT), 11.28 ms (HD), at single corticostriatal synapses in striatum (iGluSnFR).
- **Model output:** relaxation of the ambient G state (E2) after a perturbation.
- **Parameters to fit / fix:** would fit V_G, K_G; fix k_G, U, Gref, time map.
- **Identifiability:** a single decay constant fixes only the slope `m = V_G*K_G/(K_G+1)^2 + k_G` (derived and verified: `tools/relaxation_check.py` shows V_G=60/K_G=0.5 and V_G=54/K_G=0.8 are indistinguishable).
- **Why a real fit is NOT justified:** TauD is a synaptic-cleft, millisecond process; G is an ambient, extrasynaptic, hours-scale pool. Fitting 3.39 ms to the ambient relaxation would require a valid cleft-to-ambient and ms-to-hours mapping, which does not exist. The task explicitly forbids this fit, and the mathematics agrees: the two are different observables. **Do not fit.**
- **What it CAN support:** the *relative* change (TauD 3.3x longer under uptake impairment) as a directional target for a joint V_G/K_G move, once a compartment/timescale bridge exists.

## Candidate 2 - Thomas 2009 striatal clearance vs E2

- **Observable:** applied-bolus clearance (uptake 7.4 microM/s, T80 3.2 s) in striatum; **Model output:** E2 uptake.
- **Identifiability:** one operating point; cannot separate V_G and K_G.
- **Why not justified:** seconds-scale applied bolus vs hours-scale ambient homeostasis; absolute microM rate ~440x the model's baseline uptake (computed in the prior audit). Different observable. **Do not fit.** Usable only as a relative anchor.

## Candidate 3 - Schlag 1998 / Petr 2015 fold or fractional changes

- **Observable:** Vmax and Km each ~2x under cAMP (Schlag); 40-80% uptake fractions (Petr).
- **Model output:** the uptake term's magnitude.
- **Feasibility:** these are **relative** quantities, so they sidestep Gref and the time map. A fractional change in uptake could be imposed as a fractional change in V_G in an exploratory perturbation and the model behaviour compared qualitatively.
- **Why still not a calibration:** a fold change does not set an absolute value, and Schlag's doubling of *both* Vmax and Km has partly offsetting effects on the operative slope `m`, so even the direction of the net model change is not obvious without the absolute scale. **Usable as a relative/qualitative comparison, not a calibration.**

## Candidate 4 - adenosine, calcium, microglia, plasticity

- Adenosine: no clean clearance curve (durations/formation/diffusion only). **No fit.**
- Calcium: no fitted lumped-relaxation tau, and Ca is uncoupled (rho_A=0). **No fit.**
- Microglia/cytokine: resolution is a different process; cytokine data are peripheral levels. **No fit.**
- Plasticity: direction/timing only; eta2/lambda2 degenerate. **No fit.**

## General fitting objective (for the record, if suitable data appeared)

For a glutamate uptake curve J([Glu]) at concentrations {G_i} with Gref and the time map fixed:
```
minimize  sum_i [ V_G * Gref * G_i/Gref / (K_G + G_i/Gref) - J_i ]^2   over (V_G, K_G)
```
with uncertainty from the fit covariance (2x2 Jacobian^T Jacobian inverse), inflated for the Gref and time-map assumptions, and reported as a joint confidence region (the collinearity makes marginal error bars misleading).

## Verdict

**No existing real dataset can be legitimately fitted to a NeuroAdapt output under the current equations.** The closest (Dvorzhak) fails the compartment/timescale test; the rest fail mechanism, scale or compartment. The achievable use of the real data is **relative-change / directional** targets for a joint V_G/K_G exploration, explicitly labelled as such, not a numerical calibration. This restraint is the scientifically correct outcome of the feasibility test, reached after working the actual equations, not a gap left unexamined.

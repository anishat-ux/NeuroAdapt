# Remaining data requirements

Research only. For each parameter, the exact measurement still missing before a defensible numerical calibration is possible. No files other than this research folder were touched.

## Global prerequisites (block every rate/time parameter)

1. **Model-time-to-physiology mapping.** What one model hour represents. Until set, no measured rate (1/s, 1/min) can be compared with a model rate (1/h), and the protocol's day-scale span cannot be related to second-scale measurements. This is a modeling decision, not a wet experiment.
2. **Glutamate reference concentration Gref.** The physical ambient glutamate that G0 = 1 denotes. Partly available (striatal resting ~1.5 microM, Thomas 2009; sensor ambient ~25 nM, Herman 2007), but not fixed. Needed to interpret K_G (= Km/Gref) and V_G (Vmax = V_G*Gref).

## Per parameter

| Parameter | Missing measurement | Why the data in hand are insufficient |
|---|---|---|
| V_G | striatal astrocytic Vmax on the model's ambient timescale, with Gref fixed | existing data are cleft-ms (Dvorzhak), applied-bolus seconds (Thomas), or fold/fraction (Schlag, Petr) |
| K_G | a half-saturation on the ambient scale (not the transporter Km) | cloned Km (18-97 microM) is far above ambient; K_G sits at half ambient |
| V_G, K_G (joint) | a multi-concentration uptake curve in striatum | one operating point cannot separate two collinear parameters |
| phi_Ca | a disorder/region Ca2+ amplitude with a defined coupling | no downstream effect while rho_A = 0; cannot be calibrated usefully |
| tau_Ca | a fitted single-exponential Ca2+ decay for the lumped process, in region | existing data are microdomain/population durations, not one relaxation tau |
| a_N | an isolated activity-to-nucleotide-release rate | no isolated observable; entangled in E4 |
| k_E | ectonucleotidase conversion separable from k_T | Dunwiddie measures formation half-time; Nu pool decay = k_T + k_E term |
| k_Ad | a fitted extracellular adenosine clearance constant, formation/diffusion separated | FSCV gives transient durations; Diez biosensor is diffusion-confounded |
| r7 | separate calibration of K_12 and K_7 | r7 is a normalized ratio; receptor EC50/Kd cannot enter it |
| s_M | a functional microglial sensing capacity (not a transcript) | only transcript/affinity proxies; confounded with k_E |
| k_X7 | an isolated P2X7-to-reactivity gain | near-silent at Reference; one of three drives |
| k_Cy | a cytokine-feedback gain distinct from cytokine level | q_M and k_C are frozen, so a level cannot identify the gain |
| k_off | a single-index reactivity decay with a known drive | resolution literature measures phenotype/transcriptome switching over days |
| eta1, kappa1 | LTP magnitude/rate in model W units, with the W scale mapped | slice data give direction and timing, not a rate |
| eta2, lambda2 | an experiment that breaks the eta2*lambda2 product (e.g. psi2 != 0) | structurally degenerate in the current configuration; no data can separate them |
| M_bias | none exists (abstract device) | no biological counterpart |

## Disorder-specific requirements

For any disorder-specific V_G (the only parameter with even a directional case):
- a **functional** striatal glutamate-uptake measurement in the disorder (or a validated model), not expression;
- a justified **expression-to-capacity bridge** if only expression is available;
- **subgroup/state resolution** (inflammation status, mood state, medication), because the group averages are heterogeneous and partly contradictory (e.g. schizophrenia: mRNA down but function null).

For k_Cy/k_off disorder changes: a CNS (not peripheral) cytokine or reactivity **rate** measurement; current disorder data are levels (CSF cytokines, TSPO PET).

Until these exist, no parameter and no disorder reaches a defensible numerical value; the achievable progress is a **relative-change direction target** for glutamate clearance, nothing more.

# Reference calibration assessment

Research only. The Reference configuration was read, not changed. Sources: `configs/reference.yaml`, `src/neuroadapt_model/registry.py`, `baseline.py`, and the measurement rows in `experimental_measurements.csv`.

## 1. Where the Reference values come from

The registry is explicit: every model default is value-class **X (exploratory placeholder)** unless marked D (derived by calibration) or C (constrained by a validity condition). None of the 16 adjustable parameters is D or C except k_Cy (class C: constrained so the baseline stays low-reactivity). The config file header states the same: "Every value below is an EXPLORATORY placeholder, not an empirically measured value."

So the origin of each adjustable Reference value is **researcher-chosen exploratory placeholder**, not a measurement or a published-model import. The calibration in `baseline.py` does not fit the free parameters to data; it imposes the baseline anchors (G0 = Nu0 = Ad0 = U0 = W0 = 1, N1_0 = N2_0 = 0.2) and then solves for the *derived* constants (s_G, a_0, xi, a_Ad0, theta1, theta2) and the one coupled pair Mr0-Cy0 so that the chosen parameters produce a self-consistent resting state.

## 2. Is a mathematically stable Reference biologically realistic?

Not automatically. The calibration guarantees a valid resting state and the validity checks (s_G > 0, xi <= 1, Cy0 <= C_S, and so on) guarantee internal consistency. They say nothing about whether the numbers match a brain. Two independent reasons to treat the Reference as a convention:
- The model has **two** stable no-input states, and the Reference ends in different ones under different protocols (recovers under A-secondary, persistent under the five-pulse Experiment B). "Baseline" therefore depends on the protocol chosen, not on a protocol-independent healthy value.
- The Reference sits close to two class boundaries (V_G 7.9% above its transition, k_off 33% above its transition), so the resting behaviour is near a qualitative edge.

## 3. Parameter-by-parameter: origin, comparable evidence, and whether recalibration is warranted

"Defensible" below means the **order of magnitude or direction** is physiologically plausible, never that the number is measured.

| Param | Reference | Origin | Comparable evidence (measurement) | Order/direction defensible? | Recalibrate eventually? |
|---|---|---|---|---|---|
| V_G | 60 /h | placeholder | saturable uptake form (Arriza 1994; Flanagan 2018); striatal clearance rate exists (Thomas 2009) but in microM/s | form yes; value no | yes - choose its position relative to the boundary deliberately, jointly with K_G |
| K_G | 0.5 (norm.) | placeholder | no disorder/tissue half-saturation measured | not testable (normalized) | yes - jointly with V_G |
| phi_Ca | 1.0 | placeholder | astrocyte Ca2+ responds to dopamine (Corkrum 2020) | direction only; no effect at rho_A off | low priority (observational) |
| tau_Ca | 0.05 h | placeholder | astrocyte Ca2+ transients are seconds; model = 3 min | order plausible (slow side) | optional |
| a_N | 3 /h | placeholder | ATP release established, no weight measured | not testable | no basis to change |
| k_E | 6 /h | placeholder | conversion T1/2 ~200 ms (Dunwiddie 1997) | direction (fast) only | yes if the timescale mapping is settled |
| k_Ad | 12 /h | placeholder | striatal adenosine clears ~15 s (Cechova 2008) | direction (fast) only | yes - high leverage, no anchor |
| r7 | 300 (norm.) | placeholder, "high-threshold regime" | P2X7 low-affinity vs P2Y12 high-affinity (Donnelly-Roberts 2009; Gachet 2012) | direction (>> 1) yes | no number available; keep regime |
| s_M | 1.0 | placeholder | P2Y12 is the sensing receptor (Haynes 2006) | not testable | no basis |
| k_X7 | 0.5 /h | placeholder | P2X7 drives reactivity (Davalos 2005) | not testable | no basis |
| k_Cy | 0.02 /h | placeholder (class C) | cytokine levels differ in MDD (Enache 2019), not a gain | not testable (level != gain) | no basis |
| k_off | 0.1 /h | placeholder | no reactivity-decay measurement | not testable | yes - high leverage, no anchor |
| eta1 | 0.2 /h | placeholder | three-factor D1 rule (Shen 2008; Pawlak 2008) | form yes; rate no | optional |
| eta2 | 0.2 /h | placeholder | - | product-only with lambda2 | no (not separable) |
| kappa1 | 1.0 | placeholder | D1 LTP with dopamine (Shen 2008) | form yes; gain no | optional |
| lambda2 | 0.5 | placeholder | - | product-only | no |
| M_bias | 0.0 | fixed Reference; abstract | none | not applicable | keep at 0 |

## 4. Physiological observations that could jointly constrain a parameter (calibration targets)

The task asks which observations, used through the actual equations, could constrain each parameter. The realistic targets, and the obstacle for each:

| Target observation | Would constrain | Obstacle in the current model |
|---|---|---|
| Striatal glutamate clearance time / rate (Thomas 2009: T80 ~3.2 s; uptake 7.4 microM/s) | V_G (via the E2 clearance timescale) | the model's G is a normalized, minutes-to-hours ambient pool; needs a timescale and concentration mapping first |
| Ambient glutamate level (Herman Jahr 2007 ~25 nM; microdialysis microM) | the meaning of G0 = 1 | compartment ambiguity (sensor nM vs dialysis microM) |
| Astrocyte Ca2+ transient decay (seconds) | tau_Ca | Ca has no downstream effect at rho_A off; low value |
| Adenosine clearance time (Cechova 2008 ~15 s) | k_Ad | hours-scale lumped rate vs seconds measurement |
| Nucleotide->adenosine conversion (Dunwiddie 1997 ~200 ms) | k_E | same timescale mismatch |
| Microglial response/resolution time (Davalos 2005, minutes; no decay number) | k_off | no quantitative resolution-time measurement |
| D1/D2 LTP/LTD magnitude and timing | eta1/kappa1, eta2/lambda2 | slice data give direction and timing windows, not rates in model units |
| Circuit stress/recovery trajectory | the stress/recovery block jointly | no empirical recovery-after-repeated-reward dataset exists |

**The single most important calibration step** is the timescale mapping: does one model hour correspond to a defensible physiological interval? Every 1/h parameter (k_E, k_Ad, k_off, V_G) inherits its meaning from that choice, and until it is fixed, no fast measured rate can be compared with a model rate. This is prior to any disorder work.

Joint constraint: where two observations bear on one parameter (for example striatal clearance rate *and* ambient level for V_G), they should be used together, not singly, once the mappings above exist. None can be used yet.

## 5. Recommendation

- Do not recalibrate the Reference in this stage (and the task forbids it).
- Record that the Reference is a self-consistent exploratory configuration whose order of magnitude and direction are plausible for tau_Ca and r7, whose *forms* are supported for E2/E9/E10, and whose remaining values are unanchored placeholders.
- Before any future recalibration: (1) fix the model-time-to-physiology mapping; (2) decide V_G and K_G jointly relative to the class boundary; (3) treat k_Ad and k_off as the high-leverage, unanchored parameters that most need an anchor or an explicit "exploratory" label.

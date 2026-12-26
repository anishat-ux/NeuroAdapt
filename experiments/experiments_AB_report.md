# Experiments A and B (frozen Reference calibration)

EXPLORATORY. Emergent behaviour of exploratory parameters; **not** evidence that typical human neural systems, or bipolar disorder, behave this way. Glial presets are hypothetical perturbations; `M_bias` is an abstract circuit-bias parameter. The altered cells may be better, worse, neutral, or mixed; nothing is imposed.

- Config hash `57c5fec3b47f18f3bc6e0df3dd7b0d261dfa1d9d6d1c0390f0b1c6c65e5cdaf6`; solver Radau rtol 1e-06 atol 1e-08.
- Experiment B: n=5, A=2, T_int=24 h, tau_p=0.5 h, T_rec=168 h.
- Experiment A (secondary; Amendment 2, declared before altered runs): n=4, A=2, T_int=24 h, tau_p=0.25 h, T_rec=336 h.
- Experiment A (PROVISIONAL, from the pre-specified rule, Reference-only): n=5, A=2, T_int=24 h, tau_p=0.1 h, T_rec=336 h.

## Preserved record: `Reference_five_pulse_persistent_state`

The original five-pulse Reference result is preserved in `experiments/Reference_five_pulse_persistent_state.json` (output hash `d6c80b17e58d9d08...`; end state S = 36.76, recovery censored = True). It is an emergent result of exploratory parameters and is not evidence that typical human neural systems undergo the same transition.

## Experiment A: primary comparison (same protocol in all four cells)

Protocol: n=5, A=2, T_int=24 h, tau_p=0.1 h, T_rec=336 h.

Repeated-input outcomes (and single-input for context). `cell` order: c00 Reference M/Reference glia; c10 Altered M/Reference glia; c01 Reference M/Altered glia; c11 Altered M/Altered glia. All values are relative to each cell's OWN baseline; raw differences from c00 are shown with neutral-band labels at 1/5/10%.

### Experiment A: G1 (reduce), M_alt = +0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | persistent (S=54) | recovered | 0.6264 | 0.5336 | 2.577 | 53.9 | 1.685e+04 | 0.1158 | 0.004699 | 0.4138 | censored |
| c11 | no_stable_baseline | - | - | - | - | - | - | - | - | - | - | - |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | -0.1648 | lower | lower | lower |
| peak_N1_max | both | - | no stable baseline (not comparable) | | |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | +0.1777 | higher | higher | higher |
| peak_N2_max | both | - | no stable baseline (not comparable) | | |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | +1.413 | higher | higher | higher |
| G_peak | both | - | no stable baseline (not comparable) | | |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | +53.9 | worse | worse | worse |
| S_peak | both | - | no stable baseline (not comparable) | | |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | +1.685e+04 | worse | worse | worse |
| S_AUC | both | - | no stable baseline (not comparable) | | |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | +0.09688 | worse | worse | worse |
| W1_D_max | both | - | no stable baseline (not comparable) | | |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | +0.003967 | worse | worse | worse |
| W2_D_max | both | - | no stable baseline (not comparable) | | |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +0.4138 | worse | worse | worse |
| res_abs_U | both | - | no stable baseline (not comparable) | | |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | both | - | no stable baseline (not comparable) | | |

2x2 effects (repeated run): S_AUC: M censored, glia censored, interaction censored; W1_D_max: M censored, glia censored, interaction censored; W2_D_max: M censored, glia censored, interaction censored; peak_N1_max: M censored, glia censored, interaction censored

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G1 (reduce), M_alt = -0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | persistent (S=54) | recovered | 0.6264 | 0.5336 | 2.577 | 53.9 | 1.685e+04 | 0.1158 | 0.004699 | 0.4138 | censored |
| c11 | quiescent | recovered | recovered | 0.773 | 0.1949 | 0.8276 | 0.0004502 | 0.01994 | 0.0171 | 0.0001466 | 2.992e-07 | 134.9 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | -0.1648 | lower | lower | lower |
| peak_N1_max | both | -0.01816 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | +0.1777 | higher | higher | higher |
| peak_N2_max | both | -0.161 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | +1.413 | higher | higher | higher |
| G_peak | both | -0.3373 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | +53.9 | worse | worse | worse |
| S_peak | both | -0.001862 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | +1.685e+04 | worse | worse | worse |
| S_AUC | both | -0.0778 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | +0.09688 | worse | worse | worse |
| W1_D_max | both | -0.001833 | better | better | neutral |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | +0.003967 | worse | worse | worse |
| W2_D_max | both | -0.0005847 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | +0.4138 | worse | worse | worse |
| res_abs_U | both | -1.445e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | both | +5.369 | worse | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -8427, glia 8427, interaction -1.685e+04; W1_D_max: M -0.05166, glia 0.04983, interaction -0.09412; W2_D_max: M -0.002615, glia 0.00203, interaction -0.003874; peak_N1_max: M 0.06585, glia -0.084, interaction 0.1615

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G1 (increase), M_alt = +0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.8472 | 0.2918 | 0.7046 | 0 | 0 | 0.01772 | 0.000237 | 2.069e-07 | 138.2 |
| c11 | quiescent | recovered | recovered | 0.7764 | 0.521 | 1.353 | 0.004058 | 0.1785 | 0.01859 | 0.001419 | 3.878e-06 | 136.1 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | +0.05608 | higher | higher | neutral |
| peak_N1_max | both | -0.01468 | lower | neutral | neutral |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | -0.06411 | lower | lower | lower |
| peak_N2_max | both | +0.1651 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | -0.4604 | lower | lower | lower |
| G_peak | both | +0.1885 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | -0.002313 | better | better | better |
| S_peak | both | +0.001746 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | -0.09774 | better | better | better |
| S_AUC | both | +0.08078 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | -0.00122 | better | better | neutral |
| W1_D_max | both | -0.0003456 | neutral | neutral | neutral |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | -0.0004943 | neutral | neutral | neutral |
| W2_D_max | both | +0.0006874 | neutral | neutral | neutral |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | both | +2.134e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +8.652 | worse | worse | neutral |
| rec_overall | both | +6.485 | worse | worse | neutral |

2x2 effects (repeated run): S_AUC: M 7096, glia -7095, interaction -1.419e+04; W1_D_max: M 0.0598, glia -0.06014, interaction -0.1178; W2_D_max: M 0.002675, glia -0.001988, interaction -0.002987; peak_N1_max: M -0.1203, glia 0.1056, interaction 0.09914

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G1 (increase), M_alt = -0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.8472 | 0.2918 | 0.7046 | 0 | 0 | 0.01772 | 0.000237 | 2.069e-07 | 138.2 |
| c11 | quiescent | recovered | recovered | 0.7054 | 0.1042 | 0.3264 | 0 | 0 | 0.01142 | 2.702e-05 | 2.069e-07 | 120.8 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | +0.05608 | higher | higher | neutral |
| peak_N1_max | both | -0.08577 | lower | lower | lower |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | -0.06411 | lower | lower | lower |
| peak_N2_max | both | -0.2517 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | -0.4604 | lower | lower | lower |
| G_peak | both | -0.8386 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | -0.002313 | better | better | better |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | -0.09774 | better | better | better |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | -0.00122 | better | better | neutral |
| W1_D_max | both | -0.007512 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | -0.0004943 | neutral | neutral | neutral |
| W2_D_max | both | -0.0007043 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | both | -1.537e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | +8.652 | worse | worse | neutral |
| rec_overall | both | -8.73 | better | better | neutral |

2x2 effects (repeated run): S_AUC: M -0.04887, glia -0.04887, interaction 0.09774; W1_D_max: M -0.005446, glia -0.002066, interaction -0.001691; W2_D_max: M -0.0004439, glia -0.0002604, interaction 0.0004678; peak_N1_max: M -0.07838, glia -0.007386, interaction -0.1269

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G2 (increase), M_alt = +0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x1.5, k_Cy x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7912 | 0.3577 | 1.175 | 0.002527 | 0.1018 | 0.01871 | 0.0007404 | 4.336e-06 | 139.1 |
| c11 | quiescent | persistent (S=52.6) | recovered | 0.6212 | 0.5787 | 3.324 | 52.39 | 1.487e+04 | 0.1378 | 0.005501 | 0.4245 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | +8.689e-05 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1699 | lower | lower | lower |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | +0.00185 | neutral | neutral | neutral |
| peak_N2_max | both | +0.2228 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | +0.01002 | neutral | neutral | neutral |
| G_peak | both | +2.159 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | +0.0002144 | neutral | neutral | neutral |
| S_peak | both | +52.39 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | +0.004106 | neutral | neutral | neutral |
| S_AUC | both | +1.487e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | -0.0002219 | neutral | neutral | neutral |
| W1_D_max | both | +0.1189 | worse | worse | worse |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | +9.12e-06 | neutral | neutral | neutral |
| W2_D_max | both | +0.004769 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +2.592e-06 | neutral | neutral | neutral |
| res_abs_U | both | +0.4245 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +9.511 | worse | worse | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.453e+04, glia 341.7, interaction 683.3; W1_D_max: M 0.1189, glia -3.503e-05, interaction 0.0003737; W2_D_max: M 0.004464, glia 0.000305, interaction 0.0005918; peak_N1_max: M -0.1699, glia 5.586e-05, interaction -6.206e-05

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G2 (increase), M_alt = -0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x1.5, k_Cy x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.7912 | 0.3577 | 1.175 | 0.002527 | 0.1018 | 0.01871 | 0.0007404 | 4.336e-06 | 139.1 |
| c11 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.069e-07 | 130.7 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | +8.689e-05 | neutral | neutral | neutral |
| peak_N1_max | both | -0.01492 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | +0.00185 | neutral | neutral | neutral |
| peak_N2_max | both | -0.2201 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | +0.01002 | neutral | neutral | neutral |
| G_peak | both | -0.5627 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | +0.0002144 | neutral | neutral | neutral |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | +0.004106 | neutral | neutral | neutral |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | -0.0002219 | neutral | neutral | neutral |
| W1_D_max | both | -0.004601 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | +9.12e-06 | neutral | neutral | neutral |
| W2_D_max | both | -0.0006778 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | +2.592e-06 | neutral | neutral | neutral |
| res_abs_U | both | -1.537e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | +9.511 | worse | worse | neutral |
| rec_overall | both | +1.164 | neutral | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -0.09979, glia 0.002053, interaction -0.004106; W1_D_max: M -0.00449, glia -0.0001109, interaction 0.0002219; W2_D_max: M -0.0006824, glia 4.56e-06, interaction -9.12e-06; peak_N1_max: M -0.01497, glia 4.363e-05, interaction -8.652e-05

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G2 (reduce), M_alt = +0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x0.6667, k_Cy x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7911 | 0.3552 | 1.161 | 0.002234 | 0.09612 | 0.01902 | 0.0007277 | 1.195e-06 | 132 |
| c11 | quiescent | persistent (S=52.1) | recovered | 0.6212 | 0.5594 | 2.91 | 51.87 | 1.379e+04 | 0.1376 | 0.004506 | 0.4239 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | -3.307e-05 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1699 | lower | lower | lower |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | -0.000698 | neutral | neutral | neutral |
| peak_N2_max | both | +0.2035 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | -0.003787 | neutral | neutral | neutral |
| G_peak | both | +1.745 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | -7.896e-05 | neutral | neutral | neutral |
| S_peak | both | +51.87 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | -0.001623 | neutral | neutral | neutral |
| S_AUC | both | +1.379e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | +8.738e-05 | neutral | neutral | neutral |
| W1_D_max | both | +0.1186 | worse | worse | worse |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | -3.587e-06 | neutral | neutral | neutral |
| W2_D_max | both | +0.003775 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -5.483e-07 | neutral | neutral | neutral |
| res_abs_U | both | +0.4239 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +2.42 | worse | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.399e+04, glia -201.9, interaction -403.9; W1_D_max: M 0.1186, glia -8.54e-06, interaction -0.0001918; W2_D_max: M 0.003973, glia -0.0001987, interaction -0.0003903; peak_N1_max: M -0.1699, glia -2.473e-05, interaction 1.669e-05

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G2 (reduce), M_alt = -0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x0.6667, k_Cy x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.7911 | 0.3552 | 1.161 | 0.002234 | 0.09612 | 0.01902 | 0.0007277 | 1.195e-06 | 132 |
| c11 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.072e-07 | 130.7 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | -3.307e-05 | neutral | neutral | neutral |
| peak_N1_max | both | -0.01492 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | -0.000698 | neutral | neutral | neutral |
| peak_N2_max | both | -0.2201 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | -0.003787 | neutral | neutral | neutral |
| G_peak | both | -0.5627 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | -7.896e-05 | neutral | neutral | neutral |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | -0.001623 | neutral | neutral | neutral |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | +8.738e-05 | neutral | neutral | neutral |
| W1_D_max | both | -0.004601 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | -3.587e-06 | neutral | neutral | neutral |
| W2_D_max | both | -0.0006778 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | -5.483e-07 | neutral | neutral | neutral |
| res_abs_U | both | -1.537e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | +2.42 | worse | neutral | neutral |
| rec_overall | both | +1.16 | neutral | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -0.09693, glia -0.0008113, interaction 0.001623; W1_D_max: M -0.004644, glia 4.369e-05, interaction -8.739e-05; W2_D_max: M -0.000676, glia -1.794e-06, interaction 3.587e-06; peak_N1_max: M -0.01491, glia -1.656e-05, interaction 3.302e-05

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G3 (reduce), M_alt = +0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7872 | 0.3593 | 1.175 | 0.0027 | 0.1132 | 0.01881 | 0.0007422 | 2.156e-06 | 126.7 |
| c11 | quiescent | persistent (S=52.7) | recovered | 0.6139 | 0.5659 | 3.142 | 52.44 | 1.443e+04 | 0.1374 | 0.00502 | 0.4232 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | -0.003909 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1772 | lower | lower | lower |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | +0.003432 | neutral | neutral | neutral |
| peak_N2_max | both | +0.21 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | +0.00975 | neutral | neutral | neutral |
| G_peak | both | +1.977 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | +0.0003877 | neutral | neutral | neutral |
| S_peak | both | +52.44 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | +0.01542 | worse | worse | worse |
| S_AUC | both | +1.443e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | -0.0001217 | neutral | neutral | neutral |
| W1_D_max | both | +0.1185 | worse | worse | worse |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | +1.089e-05 | neutral | neutral | neutral |
| W2_D_max | both | +0.004288 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +4.128e-07 | neutral | neutral | neutral |
| res_abs_U | both | +0.4232 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | -2.851 | better | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.431e+04, glia 120.6, interaction 241.1; W1_D_max: M 0.1187, glia -0.0001735, interaction -0.0001035; W2_D_max: M 0.004223, glia 6.547e-05, interaction 0.0001092; peak_N1_max: M -0.1716, glia -0.005629, interaction -0.003439

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G3 (reduce), M_alt = -0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.7872 | 0.3593 | 1.175 | 0.0027 | 0.1132 | 0.01881 | 0.0007422 | 2.156e-06 | 126.7 |
| c11 | quiescent | recovered | recovered | 0.7782 | 0.1378 | 0.6058 | 0 | 0 | 0.01447 | 5.407e-05 | 2.072e-07 | 131.1 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | -0.003909 | neutral | neutral | neutral |
| peak_N1_max | both | -0.01294 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | +0.003432 | neutral | neutral | neutral |
| peak_N2_max | both | -0.2181 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | +0.00975 | neutral | neutral | neutral |
| G_peak | both | -0.5592 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | +0.0003877 | neutral | neutral | neutral |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | +0.01542 | worse | worse | worse |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | -0.0001217 | neutral | neutral | neutral |
| W1_D_max | both | -0.004467 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | +1.089e-05 | neutral | neutral | neutral |
| W2_D_max | both | -0.0006773 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | +4.128e-07 | neutral | neutral | neutral |
| res_abs_U | both | -1.536e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | -2.851 | better | neutral | neutral |
| rec_overall | both | +1.5 | worse | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -0.1054, glia 0.007708, interaction -0.01542; W1_D_max: M -0.004473, glia 6.048e-06, interaction 0.0002555; W2_D_max: M -0.000683, glia 5.719e-06, interaction -1.035e-05; peak_N1_max: M -0.01197, glia -0.0009613, interaction 0.005896

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G3 (increase), M_alt = +0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7951 | 0.3524 | 1.155 | 0.001946 | 0.08293 | 0.01904 | 0.0007206 | 1.377e-06 | 132 |
| c11 | quiescent | persistent (S=51.9) | recovered | 0.6288 | 0.5685 | 3.004 | 51.69 | 1.396e+04 | 0.1377 | 0.004787 | 0.4252 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | +0.004001 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1623 | lower | lower | lower |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | -0.003542 | neutral | neutral | neutral |
| peak_N2_max | both | +0.2126 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | -0.009733 | neutral | neutral | neutral |
| G_peak | both | +1.839 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | -0.0003668 | neutral | neutral | neutral |
| S_peak | both | +51.69 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | -0.01481 | better | better | better |
| S_AUC | both | +1.396e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | +0.0001043 | neutral | neutral | neutral |
| W1_D_max | both | +0.1188 | worse | worse | worse |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | -1.069e-05 | neutral | neutral | neutral |
| W2_D_max | both | +0.004056 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -3.669e-07 | neutral | neutral | neutral |
| res_abs_U | both | +0.4252 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +2.396 | worse | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.407e+04, glia -116.4, interaction -232.8; W1_D_max: M 0.1187, glia 9.941e-05, interaction -9.878e-06; W2_D_max: M 0.004117, glia -6.165e-05, interaction -0.0001019; peak_N1_max: M -0.1681, glia 0.00581, interaction 0.003618

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G3 (increase), M_alt = -0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.7951 | 0.3524 | 1.155 | 0.001946 | 0.08293 | 0.01904 | 0.0007206 | 1.377e-06 | 132 |
| c11 | quiescent | recovered | recovered | 0.7739 | 0.1337 | 0.5985 | 0 | 0 | 0.01419 | 5.298e-05 | 2.072e-07 | 130.4 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | +0.004001 | neutral | neutral | neutral |
| peak_N1_max | both | -0.01719 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | -0.003542 | neutral | neutral | neutral |
| peak_N2_max | both | -0.2222 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | -0.009733 | neutral | neutral | neutral |
| G_peak | both | -0.5665 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | -0.0003668 | neutral | neutral | neutral |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | -0.01481 | better | better | better |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | +0.0001043 | neutral | neutral | neutral |
| W1_D_max | both | -0.004744 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | -1.069e-05 | neutral | neutral | neutral |
| W2_D_max | both | -0.0006783 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | -3.669e-07 | neutral | neutral | neutral |
| res_abs_U | both | -1.537e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | +2.396 | worse | neutral | neutral |
| rec_overall | both | +0.7841 | neutral | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -0.09033, glia -0.007405, interaction 0.01481; W1_D_max: M -0.004724, glia -1.932e-05, interaction -0.0002473; W2_D_max: M -0.0006727, glia -5.618e-06, interaction 1.014e-05; peak_N1_max: M -0.01806, glia 0.000867, interaction -0.006268

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G4 (increase), M_alt = +0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.743e-06 | 129.6 |
| c11 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | +1.33e-09 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1699 | lower | lower | lower |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | +2.696e-08 | neutral | neutral | neutral |
| peak_N2_max | both | +0.2112 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | +1.46e-07 | neutral | neutral | neutral |
| G_peak | both | +1.904 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | +6.898e-09 | neutral | neutral | neutral |
| S_peak | both | +52.08 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | +4.375e-07 | neutral | neutral | neutral |
| S_AUC | both | +1.419e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | -2.467e-09 | neutral | neutral | neutral |
| W1_D_max | both | +0.1187 | worse | worse | worse |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | +1.13e-10 | neutral | neutral | neutral |
| W2_D_max | both | +0.004168 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -8.478e-10 | neutral | neutral | neutral |
| res_abs_U | both | +0.4241 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | -0.0001936 | neutral | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.419e+04, glia 0.0001549, interaction 0.0003089; W1_D_max: M 0.1187, glia -1.261e-09, interaction 2.413e-09; W2_D_max: M 0.004168, glia 1.133e-10, interaction 6.598e-13; peak_N1_max: M -0.1699, glia 6.804e-10, interaction -1.299e-09

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G4 (increase), M_alt = -0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.743e-06 | 129.6 |
| c11 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.069e-07 | 130.7 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | +1.33e-09 | neutral | neutral | neutral |
| peak_N1_max | both | -0.01492 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | +2.696e-08 | neutral | neutral | neutral |
| peak_N2_max | both | -0.2201 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | +1.46e-07 | neutral | neutral | neutral |
| G_peak | both | -0.5627 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | +6.898e-09 | neutral | neutral | neutral |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | +4.375e-07 | neutral | neutral | neutral |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | -2.467e-09 | neutral | neutral | neutral |
| W1_D_max | both | -0.004601 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | +1.13e-10 | neutral | neutral | neutral |
| W2_D_max | both | -0.0006778 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | -8.478e-10 | neutral | neutral | neutral |
| res_abs_U | both | -1.537e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | -0.0001936 | neutral | neutral | neutral |
| rec_overall | both | +1.164 | neutral | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -0.09774, glia 2.188e-07, interaction -4.375e-07; W1_D_max: M -0.004601, glia -1.263e-09, interaction 2.408e-09; W2_D_max: M -0.0006778, glia -1.975e-10, interaction -6.209e-10; peak_N1_max: M -0.01492, glia 3.581e-10, interaction -1.944e-09

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G4 (reduce), M_alt = +0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.745e-06 | 129.6 |
| c11 | quiescent | persistent (S=52.3) | recovered | 0.6212 | 0.5671 | 3.069 | 52.08 | 1.419e+04 | 0.1377 | 0.0049 | 0.4241 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1699 | lower | lower | lower |
| peak_N1_max | glia | -3.698e-10 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1699 | lower | lower | lower |
| peak_N2_max | M_bias | +0.2112 | higher | higher | higher |
| peak_N2_max | glia | -9.057e-09 | neutral | neutral | neutral |
| peak_N2_max | both | +0.2112 | higher | higher | higher |
| G_peak | M_bias | +1.904 | higher | higher | higher |
| G_peak | glia | -4.915e-08 | neutral | neutral | neutral |
| G_peak | both | +1.904 | higher | higher | higher |
| S_peak | M_bias | +52.08 | worse | worse | worse |
| S_peak | glia | +9.566e-10 | neutral | neutral | neutral |
| S_peak | both | +52.08 | worse | worse | worse |
| S_AUC | M_bias | +1.419e+04 | worse | worse | worse |
| S_AUC | glia | -2.369e-07 | neutral | neutral | neutral |
| S_AUC | both | +1.419e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.1187 | worse | worse | worse |
| W1_D_max | glia | +2.075e-09 | neutral | neutral | neutral |
| W1_D_max | both | +0.1187 | worse | worse | worse |
| W2_D_max | M_bias | +0.004168 | worse | worse | worse |
| W2_D_max | glia | -7.05e-11 | neutral | neutral | neutral |
| W2_D_max | both | +0.004168 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +1.531e-09 | neutral | neutral | neutral |
| res_abs_U | both | +0.4241 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +3.028e-05 | neutral | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.419e+04, glia -0.0006196, interaction -0.001239; W1_D_max: M 0.1187, glia 1.033e-09, interaction -2.084e-09; W2_D_max: M 0.004168, glia -1.201e-09, interaction -2.262e-09; peak_N1_max: M -0.1699, glia -2.108e-10, interaction 3.18e-10

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

### Experiment A: G4 (reduce), M_alt = -0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.744e-06 | 129.6 |
| c10 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.07e-07 | 130.7 |
| c01 | quiescent | recovered | recovered | 0.7911 | 0.3559 | 1.165 | 0.002313 | 0.09774 | 0.01894 | 0.0007313 | 1.745e-06 | 129.6 |
| c11 | quiescent | recovered | recovered | 0.7762 | 0.1358 | 0.6022 | 0 | 0 | 0.01434 | 5.353e-05 | 2.073e-07 | 130.7 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.01492 | lower | neutral | neutral |
| peak_N1_max | glia | -3.698e-10 | neutral | neutral | neutral |
| peak_N1_max | both | -0.01492 | lower | neutral | neutral |
| peak_N2_max | M_bias | -0.2201 | lower | lower | lower |
| peak_N2_max | glia | -9.057e-09 | neutral | neutral | neutral |
| peak_N2_max | both | -0.2201 | lower | lower | lower |
| G_peak | M_bias | -0.5627 | lower | lower | lower |
| G_peak | glia | -4.915e-08 | neutral | neutral | neutral |
| G_peak | both | -0.5627 | lower | lower | lower |
| S_peak | M_bias | -0.002313 | better | better | better |
| S_peak | glia | +9.566e-10 | neutral | neutral | neutral |
| S_peak | both | -0.002313 | better | better | better |
| S_AUC | M_bias | -0.09774 | better | better | better |
| S_AUC | glia | -2.369e-07 | neutral | neutral | neutral |
| S_AUC | both | -0.09774 | better | better | better |
| W1_D_max | M_bias | -0.004601 | better | better | better |
| W1_D_max | glia | +2.075e-09 | neutral | neutral | neutral |
| W1_D_max | both | -0.004601 | better | better | better |
| W2_D_max | M_bias | -0.0006778 | neutral | neutral | neutral |
| W2_D_max | glia | -7.05e-11 | neutral | neutral | neutral |
| W2_D_max | both | -0.0006778 | neutral | neutral | neutral |
| res_abs_U | M_bias | -1.537e-06 | neutral | neutral | neutral |
| res_abs_U | glia | +1.531e-09 | neutral | neutral | neutral |
| res_abs_U | both | -1.536e-06 | neutral | neutral | neutral |
| rec_overall | M_bias | +1.161 | neutral | neutral | neutral |
| rec_overall | glia | +3.028e-05 | neutral | neutral | neutral |
| rec_overall | both | +1.157 | neutral | neutral | neutral |

2x2 effects (repeated run): S_AUC: M -0.09774, glia -1.184e-07, interaction 2.369e-07; W1_D_max: M -0.004601, glia 1.176e-09, interaction -1.797e-09; W2_D_max: M -0.0006778, glia -3.004e-10, interaction -4.599e-10; peak_N1_max: M -0.01492, glia -1.288e-10, interaction 4.82e-10

Reference repeated-vs-single: peak N1 difference +0.0009179 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference +1.436e-05.

## Experiment A (secondary): primary comparison (same protocol in all four cells)

Protocol: n=4, A=2, T_int=24 h, tau_p=0.25 h, T_rec=336 h.

Repeated-input outcomes (and single-input for context). `cell` order: c00 Reference M/Reference glia; c10 Altered M/Reference glia; c01 Reference M/Altered glia; c11 Altered M/Altered glia. All values are relative to each cell's OWN baseline; raw differences from c00 are shown with neutral-band labels at 1/5/10%.

### Experiment A (secondary): G1 (reduce), M_alt = +0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | persistent (S=54) | persistent (S=54) | 0.6277 | 0.5319 | 3.197 | 53.9 | 1.675e+04 | 0.1158 | 0.01112 | 0.4138 | censored |
| c11 | no_stable_baseline | - | - | - | - | - | - | - | - | - | - | - |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | -0.1716 | lower | lower | lower |
| peak_N1_max | both | - | no stable baseline (not comparable) | | |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | +0.08326 | higher | higher | higher |
| peak_N2_max | both | - | no stable baseline (not comparable) | | |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | +1.137 | higher | higher | higher |
| G_peak | both | - | no stable baseline (not comparable) | | |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | +53.79 | worse | worse | worse |
| S_peak | both | - | no stable baseline (not comparable) | | |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | +1.674e+04 | worse | worse | worse |
| S_AUC | both | - | no stable baseline (not comparable) | | |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | +0.07597 | worse | worse | worse |
| W1_D_max | both | - | no stable baseline (not comparable) | | |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | +0.00763 | worse | worse | worse |
| W2_D_max | both | - | no stable baseline (not comparable) | | |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +0.4137 | worse | worse | worse |
| res_abs_U | both | - | no stable baseline (not comparable) | | |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | both | - | no stable baseline (not comparable) | | |

2x2 effects (repeated run): S_AUC: M censored, glia censored, interaction censored; W1_D_max: M censored, glia censored, interaction censored; W2_D_max: M censored, glia censored, interaction censored; peak_N1_max: M censored, glia censored, interaction censored

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G1 (reduce), M_alt = -0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | persistent (S=54) | persistent (S=54) | 0.6277 | 0.5319 | 3.197 | 53.9 | 1.675e+04 | 0.1158 | 0.01112 | 0.4138 | censored |
| c11 | quiescent | recovered | recovered | 0.8178 | 0.2515 | 1.355 | 0.0521 | 1.345 | 0.04176 | 0.0007192 | 5.241e-05 | 171.3 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | -0.1716 | lower | lower | lower |
| peak_N1_max | both | +0.01852 | higher | neutral | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | +0.08326 | higher | higher | higher |
| peak_N2_max | both | -0.197 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | +1.137 | higher | higher | higher |
| G_peak | both | -0.7046 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | +53.79 | worse | worse | worse |
| S_peak | both | -0.05558 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | +1.674e+04 | worse | worse | worse |
| S_AUC | both | -1.296 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | +0.07597 | worse | worse | worse |
| W1_D_max | both | +0.001914 | worse | neutral | neutral |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | +0.00763 | worse | worse | worse |
| W2_D_max | both | -0.002771 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | +0.4137 | worse | worse | worse |
| res_abs_U | both | -3.787e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | both | -46.48 | better | better | better |

2x2 effects (repeated run): S_AUC: M -8374, glia 8373, interaction -1.674e+04; W1_D_max: M -0.033, glia 0.03491, interaction -0.08212; W2_D_max: M -0.006921, glia 0.00415, interaction -0.006962; peak_N1_max: M 0.1283, glia -0.1098, interaction 0.1236

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G1 (increase), M_alt = +0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.8684 | 0.292 | 0.7588 | 0 | 0 | 0.05136 | 0.0002232 | 3.918e-07 | 138.3 |
| c11 | quiescent | recovered | recovered | 0.7778 | 0.5571 | 2.121 | 0.07882 | 1.811 | 0.04174 | 0.004487 | 7.031e-05 | 181.2 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | +0.06907 | higher | higher | neutral |
| peak_N1_max | both | -0.02147 | lower | neutral | neutral |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | -0.1566 | lower | lower | lower |
| peak_N2_max | both | +0.1085 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | -1.301 | lower | lower | lower |
| G_peak | both | +0.0614 | higher | neutral | neutral |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | -0.1077 | better | better | better |
| S_peak | both | -0.02886 | better | better | better |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | -2.64 | better | better | better |
| S_AUC | both | -0.8293 | better | better | better |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | +0.01152 | worse | worse | worse |
| W1_D_max | both | +0.001895 | worse | neutral | neutral |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | -0.003267 | better | better | better |
| W2_D_max | both | +0.0009967 | neutral | neutral | neutral |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | both | -1.996e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | -79.4 | better | better | better |
| rec_overall | both | -36.5 | better | better | better |

2x2 effects (repeated run): S_AUC: M 7874, glia -7875, interaction -1.574e+04; W1_D_max: M 0.04409, glia -0.0422, interaction -0.1074; W2_D_max: M 0.007548, glia -0.006551, interaction -0.006569; peak_N1_max: M -0.1342, glia 0.1127, interaction 0.08734

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G1 (increase), M_alt = -0.5

*G1: astrocytic glutamate-uptake capacity (V_G); multipliers: V_G x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.8684 | 0.292 | 0.7588 | 0 | 0 | 0.05136 | 0.0002232 | 3.918e-07 | 138.3 |
| c11 | quiescent | recovered | recovered | 0.8546 | 0.1043 | 0.3319 | 0 | 0 | 0.04383 | 2.542e-05 | 3.917e-07 | 146.4 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | +0.06907 | higher | higher | neutral |
| peak_N1_max | both | +0.05534 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | -0.1566 | lower | lower | lower |
| peak_N2_max | both | -0.3443 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | -1.301 | lower | lower | lower |
| G_peak | both | -1.728 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | -0.1077 | better | better | better |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | -2.64 | better | better | better |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | +0.01152 | worse | worse | worse |
| W1_D_max | both | +0.003983 | worse | worse | neutral |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | -0.003267 | better | better | better |
| W2_D_max | both | -0.003465 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | -79.4 | better | better | better |
| rec_overall | both | -71.38 | better | better | better |

2x2 effects (repeated run): S_AUC: M -1.32, glia -1.32, interaction 2.64; W1_D_max: M 0.000262, glia 0.003721, interaction -0.01559; W2_D_max: M -0.001819, glia -0.001646, interaction 0.003242; peak_N1_max: M 0.0264, glia 0.02894, interaction -0.08026

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G2 (increase), M_alt = +0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x1.5, k_Cy x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7994 | 0.4678 | 2.175 | 0.1245 | 2.942 | 0.03879 | 0.003902 | 0.0001647 | 242.4 |
| c11 | quiescent | persistent (S=52.6) | recovered | 0.6214 | 0.5846 | 4.347 | 52.44 | 1.591e+04 | 0.1378 | 0.01443 | 0.4245 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | +6.959e-05 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1779 | lower | lower | lower |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | +0.01924 | higher | neutral | neutral |
| peak_N2_max | both | +0.136 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | +0.1154 | higher | higher | neutral |
| G_peak | both | +2.287 | higher | higher | higher |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | +0.01682 | worse | worse | worse |
| S_peak | both | +52.34 | worse | worse | worse |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | +0.301 | worse | worse | worse |
| S_AUC | both | +1.591e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | -0.001055 | better | neutral | neutral |
| W1_D_max | both | +0.09796 | worse | worse | worse |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | +0.0004121 | neutral | neutral | neutral |
| W2_D_max | both | +0.01094 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +7.446e-05 | neutral | neutral | neutral |
| res_abs_U | both | +0.4244 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +24.68 | worse | worse | worse |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.583e+04, glia 82.35, interaction 164.1; W1_D_max: M 0.09841, glia -0.0004518, interaction 0.001207; W2_D_max: M 0.01068, glia 0.0002613, interaction -0.0003017; peak_N1_max: M -0.1779, glia 3.389e-05, interaction -7.14e-05

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G2 (increase), M_alt = -0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x1.5, k_Cy x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.7994 | 0.4678 | 2.175 | 0.1245 | 2.942 | 0.03879 | 0.003902 | 0.0001647 | 242.4 |
| c11 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.92e-07 | 143.5 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | +6.959e-05 | neutral | neutral | neutral |
| peak_N1_max | both | +0.06653 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | +0.01924 | higher | neutral | neutral |
| peak_N2_max | both | -0.3126 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | +0.1154 | higher | higher | neutral |
| G_peak | both | -1.37 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | +0.01682 | worse | worse | worse |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | +0.301 | worse | worse | worse |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | -0.001055 | better | neutral | neutral |
| W1_D_max | both | +0.008058 | worse | worse | worse |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | +0.0004121 | neutral | neutral | neutral |
| W2_D_max | both | -0.00344 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | +7.446e-05 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | +24.68 | worse | worse | worse |
| rec_overall | both | -74.25 | better | better | better |

2x2 effects (repeated run): S_AUC: M -2.791, glia 0.1505, interaction -0.301; W1_D_max: M 0.008585, glia -0.0005276, interaction 0.001055; W2_D_max: M -0.003646, glia 0.0002061, interaction -0.0004121; peak_N1_max: M 0.0665, glia 3.475e-05, interaction -6.969e-05

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G2 (reduce), M_alt = +0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x0.6667, k_Cy x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7992 | 0.4373 | 1.991 | 0.09841 | 2.471 | 0.04045 | 0.003258 | 6.843e-05 | 202.4 |
| c11 | quiescent | persistent (S=52.1) | recovered | 0.6214 | 0.584 | 4.332 | 51.98 | 1.563e+04 | 0.1376 | 0.01424 | 0.4239 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | -4.624e-05 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1779 | lower | lower | lower |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | -0.01134 | lower | neutral | neutral |
| peak_N2_max | both | +0.1355 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | -0.06873 | lower | neutral | neutral |
| G_peak | both | +2.273 | higher | higher | higher |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | -0.009266 | better | better | neutral |
| S_peak | both | +51.88 | worse | worse | worse |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | -0.1694 | better | better | neutral |
| S_AUC | both | +1.563e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | +0.0006025 | neutral | neutral | neutral |
| W1_D_max | both | +0.0977 | worse | worse | worse |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | -0.000232 | neutral | neutral | neutral |
| W2_D_max | both | +0.01075 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -2.185e-05 | neutral | neutral | neutral |
| res_abs_U | both | +0.4238 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | -15.34 | better | better | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.569e+04, glia -59.06, interaction -117.8; W1_D_max: M 0.09746, glia 0.0002491, interaction -0.0007067; W2_D_max: M 0.01091, glia -0.0001574, interaction 0.0001492; peak_N1_max: M -0.1779, glia -2.311e-05, interaction 4.626e-05

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G2 (reduce), M_alt = -0.5

*G2: microglial inflammatory sensitivity (k_X7, k_Cy); multipliers: k_X7 x0.6667, k_Cy x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.7992 | 0.4373 | 1.991 | 0.09841 | 2.471 | 0.04045 | 0.003258 | 6.843e-05 | 202.4 |
| c11 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.916e-07 | 143.5 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | -4.624e-05 | neutral | neutral | neutral |
| peak_N1_max | both | +0.06653 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | -0.01134 | lower | neutral | neutral |
| peak_N2_max | both | -0.3126 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | -0.06873 | lower | neutral | neutral |
| G_peak | both | -1.37 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | -0.009266 | better | better | neutral |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | -0.1694 | better | better | neutral |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | +0.0006025 | neutral | neutral | neutral |
| W1_D_max | both | +0.008058 | worse | worse | worse |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | -0.000232 | neutral | neutral | neutral |
| W2_D_max | both | -0.00344 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | -2.185e-05 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | -15.34 | better | better | neutral |
| rec_overall | both | -74.25 | better | better | better |

2x2 effects (repeated run): S_AUC: M -2.556, glia -0.08472, interaction 0.1694; W1_D_max: M 0.007757, glia 0.0003012, interaction -0.0006025; W2_D_max: M -0.003324, glia -0.000116, interaction 0.000232; peak_N1_max: M 0.06656, glia -2.311e-05, interaction 4.626e-05

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G3 (reduce), M_alt = +0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.795 | 0.4555 | 2.096 | 0.1139 | 2.801 | 0.03915 | 0.003631 | 9.404e-05 | 222.3 |
| c11 | quiescent | persistent (S=52.7) | recovered | 0.614 | 0.5796 | 4.35 | 52.52 | 1.588e+04 | 0.1374 | 0.01426 | 0.4232 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | -0.004301 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1852 | lower | lower | lower |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | +0.006931 | higher | neutral | neutral |
| peak_N2_max | both | +0.131 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | +0.03655 | higher | neutral | neutral |
| G_peak | both | +2.29 | higher | higher | higher |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | +0.006246 | worse | worse | neutral |
| S_peak | both | +52.41 | worse | worse | worse |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | +0.1607 | worse | worse | neutral |
| S_AUC | both | +1.587e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | -0.0006933 | neutral | neutral | neutral |
| W1_D_max | both | +0.09758 | worse | worse | worse |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | +0.0001404 | neutral | neutral | neutral |
| W2_D_max | both | +0.01077 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +3.771e-06 | neutral | neutral | neutral |
| res_abs_U | both | +0.4231 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +4.528 | worse | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.581e+04, glia 64.14, interaction 128; W1_D_max: M 0.09804, glia -0.0004593, interaction 0.000468; W2_D_max: M 0.01073, glia 3.825e-05, interaction -0.0002043; peak_N1_max: M -0.1794, glia -0.005834, interaction -0.003064

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G3 (reduce), M_alt = -0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x0.7. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.795 | 0.4555 | 2.096 | 0.1139 | 2.801 | 0.03915 | 0.003631 | 9.404e-05 | 222.3 |
| c11 | quiescent | recovered | recovered | 0.8651 | 0.138 | 0.6946 | 0 | 0 | 0.04802 | 5.097e-05 | 3.917e-07 | 143.2 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | -0.004301 | neutral | neutral | neutral |
| peak_N1_max | both | +0.06583 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | +0.006931 | higher | neutral | neutral |
| peak_N2_max | both | -0.3106 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | +0.03655 | higher | neutral | neutral |
| G_peak | both | -1.365 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | +0.006246 | worse | worse | neutral |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | +0.1607 | worse | worse | neutral |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | -0.0006933 | neutral | neutral | neutral |
| W1_D_max | both | +0.008177 | worse | worse | worse |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | +0.0001404 | neutral | neutral | neutral |
| W2_D_max | both | -0.003439 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | +3.771e-06 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | +4.528 | worse | neutral | neutral |
| rec_overall | both | -74.49 | better | better | better |

2x2 effects (repeated run): S_AUC: M -2.721, glia 0.08035, interaction -0.1607; W1_D_max: M 0.008464, glia -0.0002872, interaction 0.0008121; W2_D_max: M -0.00351, glia 7.045e-05, interaction -0.0001399; peak_N1_max: M 0.06833, glia -0.002501, interaction 0.003601

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G3 (increase), M_alt = +0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.8037 | 0.4411 | 2.021 | 0.1014 | 2.476 | 0.04055 | 0.003345 | 8.629e-05 | 212.7 |
| c11 | quiescent | persistent (S=51.9) | recovered | 0.629 | 0.5891 | 4.327 | 51.79 | 1.561e+04 | 0.1377 | 0.01438 | 0.4252 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | +0.00443 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1702 | lower | lower | lower |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | -0.007453 | lower | neutral | neutral |
| peak_N2_max | both | +0.1406 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | -0.03862 | lower | neutral | neutral |
| G_peak | both | +2.267 | higher | higher | higher |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | -0.006277 | better | better | neutral |
| S_peak | both | +51.68 | worse | worse | worse |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | -0.1645 | better | better | neutral |
| S_AUC | both | +1.561e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | +0.0007039 | neutral | neutral | neutral |
| W1_D_max | both | +0.0979 | worse | worse | worse |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | -0.0001448 | neutral | neutral | neutral |
| W2_D_max | both | +0.01089 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -3.988e-06 | neutral | neutral | neutral |
| res_abs_U | both | +0.4251 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | -4.987 | better | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.568e+04, glia -69.48, interaction -138.6; W1_D_max: M 0.0975, glia 0.0003992, interaction -0.0006094; W2_D_max: M 0.01094, glia -4.23e-05, interaction 0.0002049; peak_N1_max: M -0.1763, glia 0.006033, interaction 0.003207

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G3 (increase), M_alt = -0.5

*G3: microglial nucleotide sensing (s_M); multipliers: s_M x1.429. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.8037 | 0.4411 | 2.021 | 0.1014 | 2.476 | 0.04055 | 0.003345 | 8.629e-05 | 212.7 |
| c11 | quiescent | recovered | recovered | 0.8665 | 0.134 | 0.6842 | 0 | 0 | 0.04777 | 4.994e-05 | 3.917e-07 | 143.7 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | +0.00443 | neutral | neutral | neutral |
| peak_N1_max | both | +0.06717 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | -0.007453 | lower | neutral | neutral |
| peak_N2_max | both | -0.3146 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | -0.03862 | lower | neutral | neutral |
| G_peak | both | -1.376 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | -0.006277 | better | better | neutral |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | -0.1645 | better | better | neutral |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | +0.0007039 | neutral | neutral | neutral |
| W1_D_max | both | +0.007925 | worse | worse | worse |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | -0.0001448 | neutral | neutral | neutral |
| W2_D_max | both | -0.00344 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | -3.988e-06 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | -4.987 | better | neutral | neutral |
| rec_overall | both | -74.02 | better | better | better |

2x2 effects (repeated run): S_AUC: M -2.558, glia -0.08227, interaction 0.1645; W1_D_max: M 0.00764, glia 0.0002857, interaction -0.0008365; W2_D_max: M -0.003368, glia -7.264e-05, interaction 0.0001442; peak_N1_max: M 0.06464, glia 0.002533, interaction -0.003793

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G4 (increase), M_alt = +0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c11 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | -5.818e-11 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1779 | lower | lower | lower |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | -1.386e-08 | neutral | neutral | neutral |
| peak_N2_max | both | +0.1357 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | -8.273e-08 | neutral | neutral | neutral |
| G_peak | both | +2.279 | higher | higher | higher |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | +1.394e-07 | neutral | neutral | neutral |
| S_peak | both | +52.06 | worse | worse | worse |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | +1.331e-06 | neutral | neutral | neutral |
| S_AUC | both | +1.575e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | +4.433e-10 | neutral | neutral | neutral |
| W1_D_max | both | +0.09781 | worse | worse | worse |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | -1.045e-10 | neutral | neutral | neutral |
| W2_D_max | both | +0.01083 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | -1.966e-10 | neutral | neutral | neutral |
| res_abs_U | both | +0.4241 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +5.342e-05 | neutral | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.575e+04, glia 0.0002003, interaction 0.0003979; W1_D_max: M 0.09781, glia 2.249e-10, interaction -4.369e-10; W2_D_max: M 0.01083, glia 8.877e-11, interaction 3.865e-10; peak_N1_max: M -0.1779, glia -2.861e-11, interaction 5.914e-11

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G4 (increase), M_alt = -0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x1.5. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c11 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.92e-07 | 143.5 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | -5.818e-11 | neutral | neutral | neutral |
| peak_N1_max | both | +0.06653 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | -1.386e-08 | neutral | neutral | neutral |
| peak_N2_max | both | -0.3126 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | -8.273e-08 | neutral | neutral | neutral |
| G_peak | both | -1.37 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | +1.394e-07 | neutral | neutral | neutral |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | +1.331e-06 | neutral | neutral | neutral |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | +4.433e-10 | neutral | neutral | neutral |
| W1_D_max | both | +0.008058 | worse | worse | worse |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | -1.045e-10 | neutral | neutral | neutral |
| W2_D_max | both | -0.00344 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | -1.966e-10 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | +5.342e-05 | neutral | neutral | neutral |
| rec_overall | both | -74.25 | better | better | better |

2x2 effects (repeated run): S_AUC: M -2.64, glia 6.654e-07, interaction -1.331e-06; W1_D_max: M 0.008058, glia 4.687e-10, interaction 5.08e-11; W2_D_max: M -0.00344, glia -6.268e-11, interaction 8.364e-11; peak_N1_max: M 0.06653, glia 1.27e-11, interaction 1.418e-10

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G4 (reduce), M_alt = +0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |
| c01 | quiescent | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c11 | quiescent | persistent (S=52.3) | recovered | 0.6214 | 0.5843 | 4.339 | 52.17 | 1.575e+04 | 0.1377 | 0.01432 | 0.4241 | censored |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | -0.1779 | lower | lower | lower |
| peak_N1_max | glia | +3.615e-11 | neutral | neutral | neutral |
| peak_N1_max | both | -0.1779 | lower | lower | lower |
| peak_N2_max | M_bias | +0.1357 | higher | higher | higher |
| peak_N2_max | glia | +5.603e-09 | neutral | neutral | neutral |
| peak_N2_max | both | +0.1357 | higher | higher | higher |
| G_peak | M_bias | +2.279 | higher | higher | higher |
| G_peak | glia | +3.319e-08 | neutral | neutral | neutral |
| G_peak | both | +2.279 | higher | higher | higher |
| S_peak | M_bias | +52.06 | worse | worse | worse |
| S_peak | glia | +7.074e-09 | neutral | neutral | neutral |
| S_peak | both | +52.06 | worse | worse | worse |
| S_AUC | M_bias | +1.575e+04 | worse | worse | worse |
| S_AUC | glia | +1.545e-07 | neutral | neutral | neutral |
| S_AUC | both | +1.575e+04 | worse | worse | worse |
| W1_D_max | M_bias | +0.09781 | worse | worse | worse |
| W1_D_max | glia | +2.249e-09 | neutral | neutral | neutral |
| W1_D_max | both | +0.09781 | worse | worse | worse |
| W2_D_max | M_bias | +0.01083 | worse | worse | worse |
| W2_D_max | glia | -2.137e-10 | neutral | neutral | neutral |
| W2_D_max | both | +0.01083 | worse | worse | worse |
| res_abs_U | M_bias | +0.4241 | worse | worse | worse |
| res_abs_U | glia | +6.012e-10 | neutral | neutral | neutral |
| res_abs_U | both | +0.4241 | worse | worse | worse |
| rec_overall | M_bias | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |
| rec_overall | glia | +9.59e-06 | neutral | neutral | neutral |
| rec_overall | both | n/a (censored) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) | worse (alt not recovered; reference recovered) |

2x2 effects (repeated run): S_AUC: M 1.575e+04, glia 0.01324, interaction 0.02648; W1_D_max: M 0.09781, glia 1.117e-09, interaction -2.265e-09; W2_D_max: M 0.01083, glia 2.264e-08, interaction 4.571e-08; peak_N1_max: M -0.1779, glia 4.269e-11, interaction 1.308e-11

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

### Experiment A (secondary): G4 (reduce), M_alt = -0.5

*G4: astrocytic calcium response gain (phi_Ca); multipliers: phi_Ca x0.6667. Hypothetical parameter perturbation; not an established bipolar disorder profile and not derived from transcriptomic effect sizes.*

| cell | baseline | repeated: end state | single: end state | peak_N1_max | peak_N2_max | G_peak | S_peak | S_AUC | W1_D_max | W2_D_max | res_abs_U | rec_overall |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| c00 | identical_to_reference | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c10 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.917e-07 | 143.5 |
| c01 | quiescent | recovered | recovered | 0.7993 | 0.4486 | 2.06 | 0.1077 | 2.64 | 0.03985 | 0.00349 | 9.027e-05 | 217.7 |
| c11 | quiescent | recovered | recovered | 0.8658 | 0.136 | 0.6895 | 0 | 0 | 0.0479 | 5.046e-05 | 3.92e-07 | 143.5 |

Raw difference from c00 (repeated run) and labels at 1% / 5% / 10%:

| outcome | contrast | raw difference | 1% | 5% | 10% |
|---|---|---|---|---|---|
| peak_N1_max | M_bias | +0.06653 | higher | higher | neutral |
| peak_N1_max | glia | +3.615e-11 | neutral | neutral | neutral |
| peak_N1_max | both | +0.06653 | higher | higher | neutral |
| peak_N2_max | M_bias | -0.3126 | lower | lower | lower |
| peak_N2_max | glia | +5.603e-09 | neutral | neutral | neutral |
| peak_N2_max | both | -0.3126 | lower | lower | lower |
| G_peak | M_bias | -1.37 | lower | lower | lower |
| G_peak | glia | +3.319e-08 | neutral | neutral | neutral |
| G_peak | both | -1.37 | lower | lower | lower |
| S_peak | M_bias | -0.1077 | better | better | better |
| S_peak | glia | +7.074e-09 | neutral | neutral | neutral |
| S_peak | both | -0.1077 | better | better | better |
| S_AUC | M_bias | -2.64 | better | better | better |
| S_AUC | glia | +1.545e-07 | neutral | neutral | neutral |
| S_AUC | both | -2.64 | better | better | better |
| W1_D_max | M_bias | +0.008058 | worse | worse | worse |
| W1_D_max | glia | +2.249e-09 | neutral | neutral | neutral |
| W1_D_max | both | +0.008058 | worse | worse | worse |
| W2_D_max | M_bias | -0.00344 | better | better | better |
| W2_D_max | glia | -2.137e-10 | neutral | neutral | neutral |
| W2_D_max | both | -0.00344 | better | better | better |
| res_abs_U | M_bias | -8.988e-05 | neutral | neutral | neutral |
| res_abs_U | glia | +6.012e-10 | neutral | neutral | neutral |
| res_abs_U | both | -8.988e-05 | neutral | neutral | neutral |
| rec_overall | M_bias | -74.25 | better | better | better |
| rec_overall | glia | +9.59e-06 | neutral | neutral | neutral |
| rec_overall | both | -74.25 | better | better | better |

2x2 effects (repeated run): S_AUC: M -2.64, glia 7.723e-08, interaction -1.545e-07; W1_D_max: M 0.008058, glia 1.425e-09, interaction -1.648e-09; W2_D_max: M -0.00344, glia 1.424e-10, interaction 7.122e-10; peak_N1_max: M 0.06653, glia 1.633e-10, interaction 2.543e-10

Reference repeated-vs-single: peak N1 difference +0.0008845 (ratio 1.001); S_AUC additivity index censored; W1 signed end difference -0.0001847.

## Experiment B: threshold and bistability

For every condition, the protocol of Experiment B is varied one axis at a time and the first value at which the end state is **persistent** is reported (`none` = recovers over the whole scanned range). Conditions: c00 plus, for each preset/direction and M_alt, the altered cells c10, c01, c11.

| preset (dir) | M_alt | cell | baseline | stable eq. | saddles | critical n | critical tau_p (h) | persistent at T_int <= (h) | critical A | Experiment B end state |
|---|---|---|---|---|---|---|---|---|---|---|
| - (-) | - | c00 | identical_to_reference | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=38.5) |
| - (-) | 0.5 | c10 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=52.3) |
| - (-) | -0.5 | c10 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G1 (reduce) | - | c01 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=54) |
| G1 (reduce) | 0.5 | c11 | no stable low-stress baseline | - | - | - | - | - | - | - |
| G1 (reduce) | -0.5 | c11 | quiescent | 2 | 1 | 4 | 0.5 | 48 | 0.25 | persistent (S=39.3) |
| G1 (increase) | - | c01 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G1 (increase) | 0.5 | c11 | quiescent | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=33.3) |
| G1 (increase) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G2 (increase) | - | c01 | quiescent | 2 | 1 | 3 | 0.5 | 72 | 0.25 | persistent (S=38.7) |
| G2 (increase) | 0.5 | c11 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=52.6) |
| G2 (increase) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G2 (reduce) | - | c01 | quiescent | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=38.3) |
| G2 (reduce) | 0.5 | c11 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=52.1) |
| G2 (reduce) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G3 (reduce) | - | c01 | quiescent | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=38.7) |
| G3 (reduce) | 0.5 | c11 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=52.7) |
| G3 (reduce) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G3 (increase) | - | c01 | quiescent | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=38.2) |
| G3 (increase) | 0.5 | c11 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=51.9) |
| G3 (increase) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G4 (increase) | - | c01 | quiescent | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=38.5) |
| G4 (increase) | 0.5 | c11 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=52.3) |
| G4 (increase) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |
| G4 (reduce) | - | c01 | quiescent | 2 | 1 | 3 | 0.5 | 48 | 0.25 | persistent (S=38.5) |
| G4 (reduce) | 0.5 | c11 | quiescent | 2 | 1 | 1 | 0.1 | 72 | 0.25 | persistent (S=52.3) |
| G4 (reduce) | -0.5 | c11 | quiescent | 2 | 1 | none | none | none | none | recovered |

The saddle count comes from a multi-start search seeded with recovery-path states; where a cell has two stable equilibria and 0 saddles listed, the search may have missed the saddle (a saddle need not be reachable from the seeds), so treat 0 as 'not found'. Reading the table: a smaller critical n, a longer critical pulse duration, or persistence at a longer interval means the cell crosses its own basin boundary more easily; the reverse means harder. `none` means no persistence within the scanned range. Threshold shifts are properties of this exploratory model.

### Hysteresis

Hysteresis here means state dependence at fixed parameters. (i) For every cell with two stable equilibria, the persistent state remains after the input stops: once across the boundary, removing the input does not restore the baseline (a no-input run from the persistent state is stationary; see `multiple_equilibria_report.md` section 5). (ii) Along the tonic-drive parameter M_bias and the uptake parameter V_G, the Reference has an interval where both branches coexist (low branch lost at M ~ 0.963, or at V_G ~ 37.3 for M = 0; see section 7 of that report), so lowering a parameter that crossed the fold does not retrace the path. (iii) Once in the persistent state, resetting any ONE of S (with R), Mr and Cy, or U back to baseline did not restore the baseline for the Reference (that report's section 5); combined resets were not tested.


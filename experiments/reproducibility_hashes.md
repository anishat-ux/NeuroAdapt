# Reproducibility hashes (frozen Reference configuration)

- Config `configs/reference.yaml` hash: `57c5fec3b47f18f3bc6e0df3dd7b0d261dfa1d9d6d1c0390f0b1c6c65e5cdaf6`
- Solver: Radau, rtol 1e-08, atol 1e-10
- Versions: python 3.13.7, numpy 2.5.5, scipy 1.18.1, pyyaml 6.0.5

| Run | exact hash (sha256, first 16) | rounded hash (first 16) | repeated run identical |
|---|---|---|---|
| Reference_single_input_n1_T168 | `d9dff0e6d199ad6d` | `f03b8215b0a04b7d` | True |
| Reference_two_pulse_n2_T336 | `7a2792336c6ee2af` | `098a9bd8db7a208e` | True |
| Reference_five_pulse_persistent_state (Experiment B) | `d6c80b17e58d9d08` | `b22df7c663b49ddc` | True |
| Experiment_A | `7048f7c5ff9d0c87` | `b32e8985c918d867` | True |
| Experiment_A_secondary | `03e87f640e07781d` | `7a28dd10cec13e74` | True |

Exact hashes cover the float64 bytes of the node times and states and only reproduce on the same library versions; the rounded hash (states resampled on a fixed grid, rounded to 9 decimals) is the portable check.

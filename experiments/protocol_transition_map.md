# Protocol transition map (Reference condition only; parameters frozen)

EXPLORATORY. Emergent behaviour of exploratory parameters; not evidence about human neural systems. Altered conditions are not used in this scan. Recovery horizon after the last pulse: 600 h (long enough to separate slow recovery from a persistent state: the slowest linear mode at baseline is 0.02 /h, so deviations shrink by e^-12 in 600 h); the end state is classified by integrating the no-input system to its attractor.

- Config hash `57c5fec3b47f18f3...`; attractors: low-stress S = 4.7e-21, high-stress S = 38.47.

## 1. Pulse count x amplitude

### n x A (T_int=24 h, tau_p=0.5 h)

Rows: n; columns: A; fixed: n=5, A=2, T_int=24, tau_p=0.5. `R a` = recovered, a = boundary ratio of the LAST post-pulse state (`>max` = no flip within the feasible ray); `P k=m a` = persistent, first post-pulse state beyond the boundary at pulse m (boundary ratio of that state).

| n \ A | 0.25 | 0.5 | 1 | 1.5 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|
| 1 | R >max | R >max | R >max | R >max | R >max | R >max | R >max | R >max |
| 2 | R 1.06 | R 1.09 | R 1.17 | R 1.23 | R 1.28 | R >max | R >max | R >max |
| 3 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |
| 4 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |
| 5 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |
| 6 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |
| 8 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |
| 10 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |
| 14 | P k=3 0.62 | P k=3 0.63 | P k=3 0.67 | P k=3 0.69 | P k=3 0.72 | P k=3 0.74 | P k=3 0.75 | P k=3 0.75 |

## 2. Pulse count x inter-pulse interval

### n x T_int (A=2, tau_p=0.5 h)

Rows: n; columns: T_int; fixed: n=5, A=2, T_int=24, tau_p=0.5. `R a` = recovered, a = boundary ratio of the LAST post-pulse state (`>max` = no flip within the feasible ray); `P k=m a` = persistent, first post-pulse state beyond the boundary at pulse m (boundary ratio of that state).

| n \ T_int | 3 | 6 | 12 | 24 | 48 | 72 |
|---|---|---|---|---|---|---|
| 1 | R >max | R >max | R >max | R >max | R >max | R >max |
| 2 | R >max | R >max | R 1.41 | R 1.28 | R 1.37 | R >max |
| 3 | R 1.07 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | R 1.32 |
| 4 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | R 1.16 |
| 5 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | R 1.08 |
| 6 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | R 1.04 |
| 8 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | P k=8 0.97 |
| 10 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | P k=8 0.97 |
| 14 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | P k=8 0.97 |

## 3. Pulse count x pulse duration

### n x tau_p (A=2, T_int=24 h)

Rows: n; columns: tau_p; fixed: n=5, A=2, T_int=24, tau_p=0.5. `R a` = recovered, a = boundary ratio of the LAST post-pulse state (`>max` = no flip within the feasible ray); `P k=m a` = persistent, first post-pulse state beyond the boundary at pulse m (boundary ratio of that state).

| n \ tau_p | 0.1 | 0.25 | 0.5 | 1 | 2 | 4 |
|---|---|---|---|---|---|---|
| 1 | R >max | R >max | R >max | R 1.45 | P k=1 0.70 | P k=1 0.34 |
| 2 | R >max | R >max | R 1.28 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 3 | R >max | R >max | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 4 | R >max | R >max | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 5 | R >max | R 1.33 | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 6 | R >max | R 1.09 | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 8 | R >max | P k=7 0.93 | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 10 | R >max | P k=7 0.93 | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |
| 14 | R >max | P k=7 0.93 | P k=3 0.72 | P k=2 0.47 | P k=1 0.70 | P k=1 0.34 |

## 4. Amplitude x inter-pulse interval (n = 5)

### A x T_int (n=5, tau_p=0.5 h)

Rows: A; columns: T_int; fixed: n=5, A=2, T_int=24, tau_p=0.5. `R a` = recovered, a = boundary ratio of the LAST post-pulse state (`>max` = no flip within the feasible ray); `P k=m a` = persistent, first post-pulse state beyond the boundary at pulse m (boundary ratio of that state).

| A \ T_int | 3 | 6 | 12 | 24 | 48 | 72 |
|---|---|---|---|---|---|---|
| 0.25 | P k=3 0.88 | P k=3 0.80 | P k=3 0.68 | P k=3 0.62 | P k=3 0.76 | P k=5 0.80 |
| 0.5 | P k=3 0.91 | P k=3 0.82 | P k=3 0.70 | P k=3 0.63 | P k=3 0.78 | P k=5 0.94 |
| 1 | P k=3 0.98 | P k=3 0.88 | P k=3 0.75 | P k=3 0.67 | P k=3 0.82 | R 1.01 |
| 1.5 | P k=4 0.74 | P k=3 0.93 | P k=3 0.79 | P k=3 0.69 | P k=3 0.85 | R 1.05 |
| 2 | P k=4 0.77 | P k=3 0.97 | P k=3 0.81 | P k=3 0.72 | P k=3 0.88 | R 1.08 |
| 3 | P k=4 0.79 | P k=3 1.00 | P k=3 0.84 | P k=3 0.74 | P k=3 0.91 | R 1.13 |
| 4 | P k=4 0.79 | P k=3 1.00 | P k=3 0.85 | P k=3 0.75 | P k=3 0.92 | R 1.15 |
| 5 | P k=4 0.79 | P k=3 0.99 | P k=3 0.85 | P k=3 0.75 | P k=3 0.93 | R 1.16 |

## 5. Experiment A selection (rule fixed in `docs/protocol_selection_rule.md` before any altered run)

- **Experiment B** (threshold challenge): n=5, A=2, T_int=24 h, tau_p=0.5 h -> Reference end fate **high** (persistent; preserved as `Reference_five_pulse_persistent_state`); first post-pulse state beyond the boundary at pulse **3**.

Stage 1: 9 scanned protocols recover with last-pulse boundary ratio >= 1.5 (or no flip within the feasible ray).

Stage 2 (candidates ordered by fewest changes from Experiment B, then largest margin; criteria 1-5 of the rule, T_rec = 336 h; Amendment 1):

| n | A | T_int | tau_p | changes vs B | recovers (uncensored, T_rec=336) | min alpha* over all post-pulse states | neighbourhood failures (of 27) | non-trivial response | Reference recovery time (h) | peak N1 | S_peak | qualifies |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2 | 24 | 0.1 | 1 | True | inf | 0 | True | 129.6 | 0.791 | 0.0023 | **yes** |
| 3 | 2 | 24 | 0.1 | 2 | True | inf | 0 | True | 126.3 | 0.791 | 0.0021 | **yes** |
| 3 | 2 | 24 | 0.25 | 2 | True | inf | 0 | True | 193.5 | 0.799 | 0.0737 | **yes** |
| 4 | 2 | 24 | 0.1 | 2 | True | inf | 0 | True | 128.8 | 0.791 | 0.0022 | **yes** |
| 4 | 2 | 24 | 0.25 | 2 | True | inf | 0 | True | 217.7 | 0.799 | 0.1077 | **yes** |
| 6 | 2 | 24 | 0.1 | 2 | True | inf | 0 | True | 129.7 | 0.791 | 0.0024 | **yes** |
| 8 | 2 | 24 | 0.1 | 2 | True | inf | 0 | True | 129.3 | 0.791 | 0.0024 | **yes** |
| 10 | 2 | 24 | 0.1 | 2 | True | inf | 0 | True | 128.9 | 0.791 | 0.0025 | **yes** |
| 14 | 2 | 24 | 0.1 | 2 | True | inf | 0 | True | 128.4 | 0.791 | 0.0025 | **yes** |

**Nominated Experiment A protocol** (first by the rule; Reference only): n = 5, A = 2, T_int = 24 h, tau_p = 0.1 h, T_rec = 336 h; min alpha* = inf; 1 parameter(s) differ from Experiment B. This nomination is provisional until the user reviews it.

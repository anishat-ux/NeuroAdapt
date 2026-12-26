# Data source of every plotted variable

Generated from `app/core/variables.py` by `app/tools/make_viz_docs.py`. Every plotted value comes from the frozen engine through `app/core/engine_bridge.run`; nothing is synthetic. Time is model time in hours. All other quantities are dimensionless model variables (no physical units are implied).

Recovery chart (group E): deviation |x(t) - x_base| divided by the engine's per-variable scale s_x, with the engine's tolerance band tol/s_x and recovery time, all taken from `outcomes.compute_outcomes(...)['recovery_primary']`.

## A · Neuronal activity

| variable | kind | scale | expression | data source |
|---|---|---|---|---|
| Dopamine D (`D`) | state | x Reference baseline | `tau_D dD/dt = 1 + A eps - D` | State D (equation E1, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| D1-type activity N1 (`N1`) | algebraic | fraction (0-1) | `N1 = sigmoid(kappa_N (I1 - theta1 - eps_A1 a1))` | Algebraic `N1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| D2-type activity N2 (`N2`) | algebraic | fraction (0-1) | `N2 = sigmoid(kappa_N (I2 - theta2 - eps_A1 a1 + eps_A2A a2a_n))` | Algebraic `N2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| Population activity N-bar (`Nbar`) | algebraic | fraction (0-1) | `Nbar = (N1 + N2) / 2` | Algebraic `Nbar` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| D1 pathway input drive I1 (`I1`) | algebraic | dimensionless index | `I1 = W1 r (1 + beta1 d~) + zeta (G - 1)` | Algebraic `I1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| D2 pathway input drive I2 (`I2`) | algebraic | dimensionless index | `I2 = W2 r / (1 + beta2 d~ (1 - omega a2a_n)) + zeta (G - 1)` | Algebraic `I2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| D1-type synaptic strength W1 (`W1`) | state | x Reference baseline | `dW1/dt = eta1 g_C(P1(W_max-W1) - Q1(W1-W_min)) - (W1-1)/tau_W1` | State W1 (equation E9, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| D2-type synaptic strength W2 (`W2`) | state | x Reference baseline | `dW2/dt = eta2 g_C(P2(W_max-W2) - Q2(W2-W_min)) - (W2-1)/tau_W2` | State W2 (equation E10, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Dopamine plasticity gate s_DA (`s_DA`) | algebraic | fraction (0-1) | `s_DA = d~ / (K_P + d~), d~ = [D - 1]+` | Algebraic `s_DA` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| D1 plasticity eligibility e1 (`e1`) | algebraic | dimensionless index | `e1 = [N1 - N1_base]+` | Algebraic `e1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| D2 plasticity eligibility e2 (`e2`) | algebraic | dimensionless index | `e2 = [N2 - N2_base]+` | Algebraic `e2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |

## B · Astrocytic activity

| variable | kind | scale | expression | data source |
|---|---|---|---|---|
| Extracellular glutamate G (`G`) | state | x Reference baseline | `dG/dt = s_G r - V_G U G/(K_G+G) - k_G G` | State G (equation E2, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Glutamate-uptake capacity U (`U`) | state | x Reference baseline | `dU/dt = (1-U)/tau_U + k_UG[G-G_a]+(U_max-U) - U(k_UC[c_hat-c0_ref]+ + k_UD H_D)` | State U (equation E8, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Astrocytic calcium Ca (observational) (`Ca`) | state | dimensionless index | `tau_Ca dCa/dt = -Ca + phi_Ca[w_D d~/(K_CaD+d~) + (1-w_D) g~/(K_CaG+g~)]` | State Ca (equation E3, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |

## C · Purinergic signaling

| variable | kind | scale | expression | data source |
|---|---|---|---|---|
| Extracellular nucleotide pool Nu (`Nu`) | state | x Reference baseline | `dNu/dt = a_0 + a_N Nbar + rho_A Ca + a_S S_hat - k_T Nu - J_ect` | State Nu (equation E4, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Extracellular adenosine Ad (`Ad`) | state | x Reference baseline | `dAd/dt = a_Ad0 + xi J_ect - k_Ad Ad` | State Ad (equation E5, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| A1 receptor occupancy a1 (`a1`) | algebraic | fraction (0-1) | `a1 = Ad / (K_A1 + Ad)` | Algebraic `a1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| P2Y12-type signaling y12 (`y12`) | algebraic | fraction (0-1) | `y12 = Nu / (K_12 + Nu)` | Algebraic `y12` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| P2X7-type activation x7 (`x7`) | algebraic | fraction (0-1) | `x7 = Nu^2 / (K_7^2 + Nu^2), K_7 = r7 K_12` | Algebraic `x7` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |

## D · Microglial and inflammatory activity

| variable | kind | scale | expression | data source |
|---|---|---|---|---|
| Microglial reactivity Mr (`Mr`) | state | fraction (0-1) | `dMr/dt = (1-Mr)(k_X7 x7 + k_Cy c_hat + k_MS S_hat) Gamma - k_off Mr` | State Mr (equation E6, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Cytokine state Cy (`Cy`) | state | dimensionless index | `dCy/dt = q_M Mr - k_C Cy` | State Cy (equation E7, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Microglial sensing engagement Mp (`Mp`) | algebraic | dimensionless index | `Mp = s_M y12 (1 - nu Mr)` | Algebraic `Mp` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |
| Saturating cytokine signal c_hat (`c_hat`) | algebraic | fraction (0-1) | `c_hat = Cy / (K_c + Cy)` | Algebraic `c_hat` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |

## E · Stress and recovery

| variable | kind | scale | expression | data source |
|---|---|---|---|---|
| Accumulated stress S (`S`) | state | dimensionless index | `dS/dt = sigma_G[G-G_S]+ + sigma_N[Nbar-N_S]+ + sigma_C[Cy-C_S]+ - kappa0 R S` | State S (equation E11, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Repair reserve R (`R`) | state | fraction (0-1) | `dR/dt = k_Rg (1-R) - k_Ru S_hat R` | State R (equation E12, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8); sampled from the dense solution with `Trajectory.state_at`. |
| Saturating stress S_hat (`S_hat`) | algebraic | fraction (0-1) | `S_hat = S / (K_S + S)` | Algebraic `S_hat` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). |


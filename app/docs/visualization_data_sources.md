# Data source of every plotted variable

Generated from `app/core/variables.py` by `app/tools/make_viz_docs.py`. Every plotted value comes from the frozen engine through `app/core/engine_bridge.run`; nothing is synthetic. Time is model time in hours. All other quantities are dimensionless model variables (no physical units are implied).

Recovery chart (group E): deviation $\lvert x(t) - x_{\mathrm{base}}\rvert$ divided by the engine's per-variable scale $s_x$, with the engine's tolerance band $\mathrm{tol}/s_x$ and recovery time, all taken from `outcomes.compute_outcomes(...)['recovery_primary']`.

## A · Neuronal activity

| variable | kind | scale | equation | data source |
|---|---|---|---|---|
| Dopamine $D$ (`D`) | state | $\times$ Reference baseline | $\frac{dD}{dt} = \frac{1 + A\,\varepsilon(t) - D}{\tau_D}$ | State D (equation E1, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| D1-type activity $N_1$ (`N1`) | algebraic | fraction ($0$–$1$) | $N_1 = \operatorname{sigmoid}\!\big(\kappa_N\,(I_1 - \theta_1 - \varepsilon_{\mathrm{A1}}\,a_1)\big)$ | Algebraic `N1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| D2-type activity $N_2$ (`N2`) | algebraic | fraction ($0$–$1$) | $N_2 = \operatorname{sigmoid}\!\big(\kappa_N\,(I_2 - \theta_2 - \varepsilon_{\mathrm{A1}}\,a_1 + \varepsilon_{\mathrm{A2A}}\,a_{\mathrm{A2A},n})\big)$ | Algebraic `N2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| Population activity $\bar{N}$ (`Nbar`) | algebraic | fraction ($0$–$1$) | $\bar{N} = \frac{N_1 + N_2}{2}$ | Algebraic `Nbar` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| D1 pathway input drive $I_1$ (`I1`) | algebraic | dimensionless index | $I_1 = W_1\,r\,(1 + \beta_1\,\tilde{d}) + \zeta\,(G - 1)$ | Algebraic `I1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| D2 pathway input drive $I_2$ (`I2`) | algebraic | dimensionless index | $I_2 = \frac{W_2\,r}{1 + \beta_2\,\tilde{d}\,\big(1 - \omega\,a_{\mathrm{A2A},n}\big)} + \zeta\,(G - 1)$ | Algebraic `I2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| D1-type synaptic strength $W_1$ (`W1`) | state | $\times$ Reference baseline | $\frac{dW_1}{dt} = \eta_1\,g_C\,\big[P_1\,(W_{\max} - W_1) - Q_1\,(W_1 - W_{\min})\big] - \frac{W_1 - 1}{\tau_{W_1}}$ | State W1 (equation E9, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| D2-type synaptic strength $W_2$ (`W2`) | state | $\times$ Reference baseline | $\frac{dW_2}{dt} = \eta_2\,g_C\,\big[P_2\,(W_{\max} - W_2) - Q_2\,(W_2 - W_{\min})\big] - \frac{W_2 - 1}{\tau_{W_2}}$ | State W2 (equation E10, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Dopamine plasticity gate $s_{\mathrm{DA}}$ (`s_DA`) | algebraic | fraction ($0$–$1$) | $s_{\mathrm{DA}} = \frac{\tilde{d}}{K_P + \tilde{d}}$ | Algebraic `s_DA` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| D1 plasticity eligibility $e_1$ (`e1`) | algebraic | dimensionless index | $e_1 = [N_1 - N_{1,\mathrm{base}}]_+$ | Algebraic `e1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| D2 plasticity eligibility $e_2$ (`e2`) | algebraic | dimensionless index | $e_2 = [N_2 - N_{2,\mathrm{base}}]_+$ | Algebraic `e2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |

## B · Astrocytic activity

| variable | kind | scale | equation | data source |
|---|---|---|---|---|
| Extracellular glutamate $\mathrm{exG}$ (`G`) | state | $\times$ Reference baseline | $\frac{dG}{dt} = s_G\,r - \frac{V_G\,U\,G}{K_G + G} - k_G\,G$ | State G (equation E2, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Glutamate-uptake capacity $U$ (`U`) | state | $\times$ Reference baseline | $\frac{dU}{dt} = \frac{1 - U}{\tau_U} + k_{\mathrm{UG}}\,[G - G_a]_+\,(U_{\max} - U) - U\,\big(k_{\mathrm{UC}}\,[\hat{c} - c_0^{\mathrm{ref}}]_+ + k_{\mathrm{UD}}\,H_D\big),\qquad H_D = \frac{\tilde{d}}{K_{\mathrm{UD}} + \tilde{d}}$ | State U (equation E8, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Astrocytic calcium $\mathrm{Ca}$ (observational) (`Ca`) | state | dimensionless index | $\frac{d\mathrm{Ca}}{dt} = \frac{-\mathrm{Ca} + \varphi_{\mathrm{Ca}}\Big[w_D\,\frac{\tilde{d}}{K_{\mathrm{CaD}} + \tilde{d}} + (1 - w_D)\,\frac{\tilde{g}}{K_{\mathrm{CaG}} + \tilde{g}}\Big]}{\tau_{\mathrm{Ca}}}$ | State Ca (equation E3, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |

## C · Purinergic signaling

| variable | kind | scale | equation | data source |
|---|---|---|---|---|
| Extracellular nucleotide pool $\mathrm{Nu}$ (`Nu`) | state | $\times$ Reference baseline | $\frac{d\mathrm{Nu}}{dt} = a_0 + a_N\,\bar{N} + \rho_A\,\mathrm{Ca} + a_S\,\hat{S} - k_T\,\mathrm{Nu} - J_{\mathrm{ect}},\qquad J_{\mathrm{ect}} = k_E\,(1 + \varepsilon_M\,\mathrm{Mp})\,\mathrm{Nu}$ | State Nu (equation E4, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Extracellular adenosine $\mathrm{Ad}$ (`Ad`) | state | $\times$ Reference baseline | $\frac{d\mathrm{Ad}}{dt} = a_{\mathrm{Ad0}} + \xi\,J_{\mathrm{ect}} - k_{\mathrm{Ad}}\,\mathrm{Ad},\qquad J_{\mathrm{ect}} = k_E\,(1 + \varepsilon_M\,\mathrm{Mp})\,\mathrm{Nu}$ | State Ad (equation E5, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| A1 receptor occupancy $a_1$ (`a1`) | algebraic | fraction ($0$–$1$) | $a_1 = \frac{\mathrm{Ad}}{K_{\mathrm{A1}} + \mathrm{Ad}}$ | Algebraic `a1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| P2Y12-type signaling $y_{12}$ (`y12`) | algebraic | fraction ($0$–$1$) | $y_{12} = \frac{\mathrm{Nu}}{K_{12} + \mathrm{Nu}}$ | Algebraic `y12` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| P2X7-type activation $x_7$ (`x7`) | algebraic | fraction ($0$–$1$) | $x_7 = \frac{\mathrm{Nu}^2}{K_7^2 + \mathrm{Nu}^2},\qquad K_7 = r_7\,K_{12}$ | Algebraic `x7` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |

## D · Microglial and inflammatory activity

| variable | kind | scale | equation | data source |
|---|---|---|---|---|
| Microglial reactivity $\mathrm{Mr}$ (`Mr`) | state | fraction ($0$–$1$) | $\frac{d\mathrm{Mr}}{dt} = (1 - \mathrm{Mr})\,\big(k_{\mathrm{X7}}\,x_7 + k_{\mathrm{Cy}}\,\hat{c} + k_{\mathrm{MS}}\,\hat{S}\big)\,\Gamma - k_{\mathrm{off}}\,\mathrm{Mr}$ | State Mr (equation E6, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Cytokine state $\mathrm{Cy}$ (`Cy`) | state | dimensionless index | $\frac{d\mathrm{Cy}}{dt} = q_M\,\mathrm{Mr} - k_C\,\mathrm{Cy}$ | State Cy (equation E7, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Microglial sensing engagement $\mathrm{Mp}$ (`Mp`) | algebraic | dimensionless index | $\mathrm{Mp} = s_M\,y_{12}\,(1 - \nu\,\mathrm{Mr})$ | Algebraic `Mp` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |
| Saturating cytokine signal $\hat{c}$ (`c_hat`) | algebraic | fraction ($0$–$1$) | $\hat{c} = \frac{\mathrm{Cy}}{K_c + \mathrm{Cy}}$ | Algebraic `c_hat` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |

## E · Stress and recovery

| variable | kind | scale | equation | data source |
|---|---|---|---|---|
| Accumulated stress $S$ (`S`) | state | dimensionless index | $\frac{dS}{dt} = \sigma_G\,[G - G_S]_+ + \sigma_N\,[\bar{N} - N_S]_+ + \sigma_C\,[\mathrm{Cy} - C_S]_+ - \kappa_0\,R\,S$ | State S (equation E11, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Repair reserve $R$ (`R`) | state | fraction ($0$–$1$) | $\frac{dR}{dt} = k_{\mathrm{Rg}}\,(1 - R) - k_{\mathrm{Ru}}\,\hat{S}\,R$ | State R (equation E12, `equations.py`), integrated by `simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`. |
| Saturating stress $\hat{S}$ (`S_hat`) | algebraic | fraction ($0$–$1$) | $\hat{S} = \frac{S}{K_S + S}$ | Algebraic `S_hat` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state $x(t)$ and input $\varepsilon(t)$. |


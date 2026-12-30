# Parameter translation audit

Independent check of the biology→parameter mapping against the actual equations in `src/neuroadapt_model/equations.py` and `algebra.py`. For each parameter: where it enters, what quantity it is, and whether the cited evidence could map.

## Equations as implemented (verified this stage)

- **E2 (G):** `dG/dt = s_G·r − V_G·U·G/(K_G+G) − k_G·G`
- **E3 (Ca):** relaxation `−Ca/tau_Ca` + `phi_Ca`-scaled dopamine/glutamate drive
- **E4 (Nu):** `a_0 + a_N·Nbar + rho_A·Ca + a_S·Ŝ − k_T·Nu − J_ect`, with `J_ect = k_E·(1+eps_M·Mp)·Nu`
- **E5 (Ad):** `a_Ad0 + xi·J_ect − k_Ad·Ad`
- **E6 (Mr):** `(1−Mr)·(k_X7·x7 + k_Cy·ĉ + k_MS·Ŝ)·Gamma − k_off·Mr`
- **E7 (Cy):** `q_M·Mr − k_C·Cy`
- **E9 (W1):** `eta1·g_C·(P1·(W_max−W1) − Q1·(W1−W_min)) − (W1−1)/tau_W1`
- **E10 (W2):** `eta2·g_C·(P2·(W_max−W2) − Q2·(W2−W_min)) − (W2−1)/tau_W2`
- **Auxiliaries (`algebra.py`):** `Mp = s_M·y12·(1−nu·Mr)`; `Gamma = 1 + gamma_A2A·(…)`; `P1 = kappa1·e1·s_DA`; `Q1 = lambda1·e1·(1−s_DA)`; `P2 = psi2·e2·(1−s_DA)`; `Q2 = lambda2·e2·s_DA`.

Confirmed switch/frozen defaults: `psi2=0`, `rho_A=0`, `gamma_A2A=0` (tier H). `q_M=1.0`, `k_C=0.5` exist but are **not** among the 17 profile-adjustable parameters, so they are frozen relative to the disorder profiles.

## Per-parameter mapping verdicts

| Parameter | Where it enters | Quantity type | Evidence offered | Maps? | Audit verdict |
|---|---|---|---|---|---|
| V_G | E2 uptake | max uptake **rate** (1/h) | expression mRNA (MDD), functional uptake null + mRNA + profile (SCZ) | process-adjacent (uptake) but not kinetics; needs Gref + time map | mapping description correct; C/D defensible |
| K_G | E2 | half-saturation (norm.) | transporter Km (wrong scale) | no | correct (E) |
| phi_Ca | E3 | calcium gain | none; Ca observational (rho_A=0 confirmed) | no | correct (E) |
| tau_Ca | E3 | time constant (h) | none; observational | no | correct (E) |
| a_N | E4 | release rate | none | no | correct (E) |
| k_E | E4/E5 | conversion rate | none; shares pool with frozen k_T | no | correct (E); see identifiability audit on k_E/k_T |
| k_Ad | E5 | clearance rate | none (SCZ neuronal mRNA null, not clearance) | no | correct (E) |
| r7 | via x7 (E6) | P2X7/P2Y12 threshold **ratio** | P2Y12 protein level (MDD) | no (level ≠ ratio) | correct (E) |
| s_M | `Mp = s_M·y12·(1−nu·Mr)` | **sensing-capacity gain** | TSPO-PET binding (MDD/SCZ), transcript (BD) | **no** (TSPO/transcript ≠ sensing capacity) | mapping correct; but then MDD s_M = C is inconsistent (should be D/E) — see classification audit |
| k_X7 | E6 drive | P2X7 drive **rate** | TSPO vs postmortem | no (neither is a drive rate) | D defensible as "contradictory context," though strictly neither maps |
| k_Cy | E6 drive (feedback gain on ĉ) | feedback **gain** (1/h) | cytokine **levels** | no (level ≠ gain) | correct (E for MDD; D for BD/SCZ via in-vivo conflict) |
| k_off | E6 | reactivity decay rate | none | no | correct (E) |
| eta1 | E9 | D1 plasticity **rate** | reward BOLD/RL | no | correct (E) |
| kappa1 | `P1 = kappa1·e1·s_DA` | D1 potentiation **gain** | reward BOLD/RL | **no** (BOLD/RL ≠ gain) | mapping correct; MDD kappa1 = C is inconsistent with eta1 = E (same evidence) — should be E |
| eta2 | E10 | D2 plasticity rate | none | no | correct (E) |
| lambda2 | `Q2 = lambda2·e2·s_DA` | D2 depression gain | none | no | correct (E) |
| M_bias (M) | abstract circuit-bias | abstract | SCZ presynaptic DA, ADHD DAT | no (dopamine coupling frozen) | correct (E) |

## Key observations

1. **The parameter-meaning descriptions in `parameter_translation_and_identifiability.md` are accurate** against the code. s_M is correctly a sensing capacity; kappa1 a D1 gain; k_Cy a feedback gain; eta2/lambda2 enter E10 only through P2/Q2 with psi2=0.
2. **The package correctly identifies, in prose, that the evidence does not map** for s_M (TSPO ≠ sensing capacity) and kappa1 (BOLD/RL ≠ gain). The defect is that it then still assigns **C** to those two MDD cells, contradicting its own mapping rule (which makes "does not map" an E, or D if contradictory). This is the central translation-vs-classification inconsistency.
3. Calcium being observational (rho_A=0), the frozen dopamine coupling, and the "level ≠ rate/gain" distinctions are all correctly applied everywhere except the two MDD cells above.
4. **No case** was found where a concentration/expression/binding measurement was (incorrectly) treated as a defensible *numeric* parameter value. No A/B was manufactured. The mapping discipline for magnitude is intact; the lapse is only in the C-label on two non-mapping cells.

## Verdict

Parameter→biology mappings are described correctly throughout. The only translation-level problem is that two MDD cells (s_M, kappa1) are labeled C despite the package's own correct finding that their evidence does not map to the parameter — a classification error driven by over-crediting related biological context. Recommended fixes are in `correction_recommendations.md`.

# Correction recommendations

Proposed corrections only. The original eleven deliverables were **not** modified. Each item gives the exact file, location, current content, proposed change, and reason. None changes the bottom line (no A/B; all four profiles stay identical to Reference); all are accuracy/consistency fixes. Apply only with explicit approval.

## C-1 — Reclassify MDD s_M from C to D (or E) [substantive]

- **Files:**
  - `disorder_parameter_calibration_matrix.csv`, row `MDD,s_M` (class field `C` → `D`; update `change_vs_prior_matrix` from `raised_E_to_C_flagged` to `raised_E_to_D` or, if E chosen, remove the raise).
  - `mdd_quantitative_evidence.md`, the s_M line in the per-mechanism and classification table, and the header sentence "Three cells are directional (C): V_G, s_M, kappa1."
  - `calibration_decision_report.md`, Q2 answer and the reconciliation bullet "MDD s_M, kappa1: E → C".
- **Current:** MDD s_M = C ("replicated TSPO elevation, directional"), while the reason concedes "TSPO ≠ sensing capacity; contradicted by postmortem."
- **Proposed:** MDD s_M = **D** (contradictory: in-vivo TSPO up vs postmortem homeostatic), matching SCZ s_M = D for the same evidence pattern. (E is also defensible on pure process-mismatch grounds.)
- **Reason:** The protocol's C requires directional evidence *for the parameter's quantity*. TSPO binding is not a sensing capacity (process mismatch) and is contradicted by postmortem data — which is the definition of D (or E), not C. Consistency with SCZ s_M (D) and BD s_M (E).

## C-2 — Reclassify MDD kappa1 from C to E [substantive]

- **Files:**
  - `disorder_parameter_calibration_matrix.csv`, row `MDD,kappa1` (class `C` → `E`; `change_vs_prior_matrix` `raised_E_to_C_flagged` → `unchanged`).
  - `mdd_quantitative_evidence.md`, kappa1 rows and the header sentence.
  - `calibration_decision_report.md`, Q2 answer and reconciliation bullet.
- **Current:** MDD kappa1 = C on Keren 2018 (reward BOLD) + Huys 2013 (behavioral RL reward sensitivity); reason concedes "process-mismatched (not a gain)."
- **Proposed:** MDD kappa1 = **E**, matching MDD eta1 = E, which is rated E on the **same two sources**.
- **Reason:** kappa1 (D1 potentiation gain) and eta1 (D1 plasticity rate) both sit in E9 and are driven by the identical evidence; reward BOLD/RL maps to neither. Rating eta1 = E but kappa1 = C from the same evidence is internally inconsistent. Reward sensitivity is biological context about a different construct, not directional evidence about a D1 gain.

## C-3 — Fix the change-log label for MDD k_X7 (E→D) [documentation]

- **Files:** `disorder_parameter_calibration_matrix.csv`, row `MDD,k_X7`, field `change_vs_prior_matrix`: `unchanged_source_requalified` → `raised_E_to_D` (or `upgraded_E_to_D`). `calibration_decision_report.md`, move MDD k_X7 out of the "class unchanged, source re-qualified" bullet into the list of class changes.
- **Current:** labeled "class unchanged" though the class changed from E (prior matrix) to D (new matrix).
- **Reason:** Accurate change tracking. (D is itself defensible on the contradictory PET-vs-postmortem evidence; only the *label* is wrong.)

## C-4 — Disclose the MDD k_off change (D→E) [documentation]

- **Files:** `disorder_parameter_calibration_matrix.csv`, row `MDD,k_off`, field `change_vs_prior_matrix`: `unchanged` → `downgraded_D_to_E`. `calibration_decision_report.md`, add a reconciliation bullet "MDD k_off: D → E (no reactivity-decay rate measured; confounded with k_Cy)".
- **Current:** labeled `unchanged` and omitted from the change log, though the class changed from D (prior) to E (new).
- **Reason:** Accurate change tracking. (E is defensible; only the label/omission is the defect.)

## C-5 — Soften the k_Cy/k_off identifiability wording [wording]

- **Files:** `parameter_translation_and_identifiability.md`, microglia section bullet "k_Cy and k_off are jointly confounded — only a combination is observable," and the summary-confounds table row "k_Cy–k_off joint / only a combination observable."
- **Proposed:** "k_Cy and k_off are **practically** confounded at steady state (they trade off for a given resting Mr), but they are **not an exact structural degeneracy** — they enter distinct terms in E6, so a transient could in principle distinguish them."
- **Reason:** As implemented, k_Cy multiplies the saturable drive `(1−Mr)·ĉ·Gamma` and k_off multiplies `−Mr`; these are different functional forms, unlike the exact eta2·lambda2 product. The current wording overstates the degeneracy. No classification depends on it.

## C-6 (optional) — Note M_bias vs M naming [cosmetic]

- **File:** `proposed_profile_parameter_values.csv` (and the translation doc) use `M_bias`; the engine identifier is `M`. Add a one-line note that `M_bias` denotes the engine's `M` (tier H) to avoid identifier confusion. No value change.

## Net effect on the distribution if C-1 and C-2 are applied

- With MDD s_M → D and MDD kappa1 → E: **A=0, B=0, C=1, D=6, E=61.**
- With MDD s_M → E instead: **A=0, B=0, C=1, D=5, E=62.**
- In every case: **no A/B cell, no numeric proposal, all four profiles remain identical to the Reference.** The scientific conclusion is unchanged; the corrections only make the classification internally consistent and the change log accurate.

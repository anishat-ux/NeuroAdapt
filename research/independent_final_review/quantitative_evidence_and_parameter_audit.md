# Quantitative evidence and parameter audit

Audit only. Checks that numbers in the prep documents are correctly sourced and correctly qualified, and that identifiability limits are stated correctly.

## Numeric anchors: verified against source CSVs

| Number (as used in prep docs) | Source row | Verified |
|---|---|---|
| Cloned EAAT Km 18-97 microM | `experimental_dataset_acquisition/...` GLU-ARRIZA94-EAAT2: "48-97 (cells) / 18-28 (oocytes)" | yes (the docs' "18-97" spans the oocyte low to cell high; acceptable shorthand, but see note) |
| Striatal uptake 7.4 microM/s, resting 1.5 microM, T80 3.2 s | GLU-THOMAS2009-STR | yes, verbatim |
| Dvorzhak TauD 3.4 ms (WT) / 11.3 ms (HD) | GLU-DVORZHAK2019-TAUD-WT/HD: 3.39 / 11.28 | yes |
| MDD IL-6 SMD 0.37, TNF 0.58, TSPO ACC 0.78 | cross-disorder inventory | yes, verbatim |
| Schizophrenia presynaptic dopamine d=0.79 | cross-disorder inventory | yes |
| 68 disorder-parameter cells; 0 A, 0 B, 6 C, 4 D, 58 E | `disorder_parameter_evidence_matrix.csv` (recount: 68 rows; Counter E=58, C=6, D=4) | yes, exact (for the matrix audited here) |

> Note (added after the later calibration stage): this row verifies the **earlier** `cross_disorder_parameter_evidence` matrix, whose recount was indeed 6 C / 4 D / 58 E. The later `disorder_specific_parameter_calibration` stage and its independent audit superseded that matrix; the corrected sub-counts are **0 A, 0 B, 1 C, 6 D, 61 E**. The headline conclusion (0 of 68 defensibly calibrated) is unchanged.

Minor note (optional): "cloned EAAT Km 18-97 microM" merges the oocyte range (18-28) and the mammalian-cell range (48-97). It is not wrong, but a judge who checks Arriza will see two ranges. Optional clarification (corrections item O2).

## Are measurements presented as direct parameter estimates? No.

Every quantitative anchor in `scientific_evidence_summary.md` is explicitly labeled as the wrong compartment/scale/timescale for direct calibration:
- Arriza Km -> "transporter affinity, not the model's normalized ambient half-saturation".
- Thomas -> "applied-bolus, seconds timescale".
- Dvorzhak TauD -> "synaptic cleft, milliseconds; ... not the ambient pool".
- Schlag -> "fold-only"; Petr -> "relative".
This is correct and matches the prior conversion-audit conclusions. No measurement is passed off as a parameter value.

## Cross-species / region / timescale mixing? Guarded.

The evidence summary keeps species and region attached to each number and states the compartment mismatch (synaptic cleft vs ambient pool) explicitly. The synaptic-vs-ambient distinction is preserved - it is in fact the central point of the glutamate section. Good.

## Identifiability and confounding: stated correctly.

Checked the prep docs against the model and the identifiability research:
- "resting glutamate cannot constrain V_G/K_G because s_G is recomputed" - correct (verified in prior stage; `baseline.py` recomputes s_G).
- "a single clearance curve fixes only a combination of V_G and K_G" - correct.
- "uptake depends on the product V_G*U, so V_G is confounded with U" - correct (E2 is `V_G*U*...`).
- "eta2 and lambda2 enter only as their product (psi2 off) - structurally inseparable" - correct (verified: product-equal settings give identical trajectory hash).
- "r7 and k_X7 near-degenerate near the Reference" - correct, and correctly localized to "near the Reference".
All identifiability statements are accurate and appropriately scoped.

## Is "no defensible values" framed as "no biological differences exist"? No.

The docs say the opposite where it matters: "Identical graphs here mean 'we haven't found defensible numbers yet', not 'these disorders are biologically the same'" (guide; Q&A). The absence of calibratable values is correctly framed as an evidence/identifiability gap, not as proof that disorders do not differ biologically. Good - this was a specific risk and it is handled.

## Verdict

All numbers trace to source and are correctly qualified; no measurement is presented as a parameter estimate; identifiability limits are stated correctly; and the negative result is not overread. Two optional clarifications (the Km range shorthand; nothing mandatory). No quantitative claim requires a mandatory correction.

# Scientific integrity confirmation

Confirms the polish stage preserved all scientific guarantees. The NAB-1 verifier was run before and after the changes.

## NAB-1 baseline
- `verify_baseline.sh` → **"BASELINE NAB-1 INTACT"** (run at stage start; re-run at stage end — see `final_test_report.md`).
- Manifest hashes match; all five profiles identical to Reference (0 changed settings); matrix 68 rows, **0 A/B**, distribution **C1/D6/E61**; proposed values all `not_calibrated`; `configs/reference.yaml` md5 `3bd485bd24de5430160ef8327dd36dbd`.

## Guarantees upheld

| Restriction | Status |
|---|---|
| `configs/reference.yaml` unchanged | ✅ md5 unchanged; not edited |
| No disorder-specific numerical values introduced | ✅ all four disorder profiles still 0 changed vs Reference |
| Calibration matrix unmodified | ✅ not edited; still in NAB-1 manifest with matching hash |
| Evidence classifications unchanged | ✅ A0/B0/C1/D6/E61 preserved; only *presentation* of the counts was reworded |
| Model equations unchanged | ✅ `src/neuroadapt_model/*` untouched; engine config_hash == FROZEN |
| Parameter bounds unchanged | ✅ registry not edited |
| No clinical-validation claim | ✅ Reference description says "not a clinically validated model of a healthy human brain"; `clinically_validated: False` |
| Disorder profiles not claimed to reproduce clinical disorders | ✅ notes state exploratory, not patient brains; diagnosis-word guard intact |
| Mathematical outputs not presented as biological findings | ✅ metric scales are abstract/relative; calcium marked observational; "model result, not a biological conclusion" notes retained |
| No new disorders / no scope expansion | ✅ five profiles only |

## The Reference-name change and clinical implication
The new name "Reference — Typical (Normal) Neural-System Baseline" uses "Typical (Normal)" as the user requested, but every adjacent surface keeps the caveat that it is a **mathematical baseline, not a clinically validated healthy human brain** (`description`, the locked-profile info line, and `clinically_validated: False`). The wording therefore does not imply clinical validation.

## Count-presentation integrity (G4)
All in-app references now state **0 of 68 cells qualify for A or B** with the corrected breakdown **A=0 | B=0 | C=1 | D=6 | E=61**. Superseded historical counts (6C/4D/58E; interim 3C/5D/60E) remain only in clearly dated historical records and were not reintroduced into user-facing text.

## Conclusion
The polish stage is scientifically neutral: it changed presentation and one test, not science. NAB-1 remains the authoritative, intact baseline.

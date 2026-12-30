# Known limitations

Honest statement of what NeuroAdapt is and is not, after the final polish stage. NeuroAdapt is a **working exploratory computational simulation and comparison framework**, not a biologically or clinically validated model.

## Scientific limitations
- **Not biologically or clinically validated.** The model is a transparent set of equations with exploratory parameter values; no output is a clinical prediction or diagnosis.
- **No defensible disorder-specific values.** Across 68 disorder–parameter cells, 0 qualify for A or B (A=0 | B=0 | C=1 | D=6 | E=61). All four disorder-inspired profiles are therefore identical to the Reference; identical trajectories are expected and do not demonstrate biological equivalence.
- **Reference is a mathematical baseline**, not a validated healthy human brain, despite the user-facing "Typical (Normal) Neural-System Baseline" label (the caveat is shown alongside).
- **Abstract/normalized quantities.** Variables are dimensionless (fractions, multiples of the Reference baseline, or abstract indices); time is model hours. Several quantities (calcium, cytokine, stress) have no physical unit and are not given one. Calcium is observational (rho_A = 0).
- **Identifiability limits.** Key parameters are confounded or degenerate (V_G·U product; V_G/K_G jointly; eta2·lambda2 exact; k_Cy/k_off practical; r7/k_X7 near-degenerate; k_E with frozen k_T), so even good disorder data could not currently set them without a physical glutamate scale (Gref) and a model-time-to-real-time mapping.
- **M_bias** is an abstract circuit-bias parameter, not a measured biological feature.

## Functional limitations / scope
- The production experiment store starts **empty**; experiments exist only once a user (or a demo) runs them. Records are git-ignored.
- Comparison requires compatible protocols; experiments run on different protocols are not overlaid (a warning is shown, table only).
- The five-condition comparison currently shows identical curves by design (not a bug).

## Implemented but not fully verified this stage
- A full in-browser Playwright click-through of the run→save→results→compare→restart path. The underlying engine/store/comparison logic is verified by the test suite and the demo-store runs, and the app boots headless (HTTP 200), but the button-level UI flow was not exercised by an automated browser test in this stage.

## Verified this stage
- Five independent runs, independent save, individual reopen, five-way and subset comparison, restart persistence (demo store), Reference locking, Custom-Brain overwrite protection, NAB-1 integrity. See `final_workflow_verification.md` and `final_test_report.md`.

## Future research requirements (to ever parameterize a disorder profile)
Per NAB-1 change-control: a process-matched, unit-compatible, independently identifiable measurement for a specific parameter, reaching class A or B, confirmed by an independent re-audit and explicit approval — without modifying the frozen Reference. The highest-value next dataset is a striatal, astrocyte-specific glutamate-uptake curve across ≥2 concentrations in absolute units, plus the resting ambient glutamate (Gref) and a model-time mapping.

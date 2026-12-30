# Remaining issues

## Implemented in this stage
- P2 comparison discoverability: done (clear tab label, auto-jump after Run-all, button, preserved individual view and same-protocol requirement, missing-experiment guidance intact).
- P3 graph interpretation: done (one shared note covering model time, normalization, baseline-not-clinically-normal, persistent-is-mathematical, identical-curves-not-equivalence).
- Identical-configuration communication: preserved and the run confirmation now survives the view jump.
- P4 slider interpretation hints: done (group-level notes for V_G/K_G coupling and boundary, V_G*U product, r7/k_X7 near-degeneracy, eta2/lambda2 degeneracy, observational calcium).

## Minor / optional (not done; from the audit's P3 list, lower value)
- A run-time "identical inputs give identical outputs" reminder at the moment Run-all is pressed. The information is already on the comparison view and in the confirmation; a pre-run line is optional polish.
- First-render latency of the 8-panel views (~8 s) is unchanged; acceptable for a demo. Could be reduced later by lazy-loading panels, but that is a performance change beyond this stage's scope.
- The slider group hints appear only in the profile slider panel (Saved Experiments page). The Explore page has its own per-parameter controls; adding the same group hints there would be a small, consistent follow-up but was out of the authorized file set for this stage's acceptance tests. No scientific risk either way.

## Could not be implemented safely (none)
- No requested improvement required changing the engine, Reference, profile values, slider ranges/defaults, the registry definitions, or the storage architecture. Nothing had to be deferred for that reason.

## Risks introduced (assessed low)
- The auto-jump changes the active view after Run-all. Mitigated: the run confirmation is now shown on whichever view is active, and the regression this caused was caught by the existing test and fixed before completion. Users can switch back to "Profiles & runs" or "Single experiment results" at any time.

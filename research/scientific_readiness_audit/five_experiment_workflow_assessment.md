# Five-experiment workflow assessment

Research/documentation only. No workflow code or data was changed. This re-confirms (by code inspection) the workflow verified end-to-end in the earlier parameterization-feasibility stage, and frames how it should communicate identical results.

## Does the workflow support the five experiments?

Yes. The five primary keys are `('reference', 'bd_inspired', 'mdd_inspired', 'scz_inspired', 'adhd_inspired')`. The store provides:
- **Run one:** `run_experiment(profile, protocol)` snapshots the profile and protocol, runs the frozen engine, and writes one experiment directory.
- **Run all five:** `run_all_primary()` runs the five saved profiles in sequence on the locked primary protocol under one batch id, after checking the Reference hash.
- **Independent, saved, retrievable, comparable:** each experiment is written once to its own directory and **never overwritten** (`_commit` refuses to replace an existing id; files are read-only; a rerun gets a new id). `load_experiment` checks the time-series SHA-256; `list_experiments` reports unreadable entries rather than hiding them; `comparison.build_set` / `latest_primary` assemble the five-way comparison.

Earlier end-to-end verification (temporary directories) confirmed: five independent runs saved; a fresh process retrieved and compared them; editing one profile changed only that profile's file and left the other four saved experiments byte-identical; the Reference is locked against saving.

## Independence guarantees (preserved by design)

- A saved experiment stores an immutable `profile_snapshot`, so editing a profile later does not alter an already-saved run.
- A run made with unsaved slider changes is placed in the **exploratory** comparison group and labelled, so it cannot masquerade as a saved primary profile.
- Results are never overwritten; reruns create new ids.

## Communicating identical results

Because all five configurations currently hold Reference values, the five experiments produce identical trajectories and identical trajectory hashes. The application already handles this honestly:
- the comparison page shows `NOT_PARAMETERIZED_NOTE`: "The four disorder-inspired profiles are not yet parameterized: every parameter value equals the Reference, so identical graphs and numbers are expected. Identical results do not demonstrate biological equivalence between psychiatric conditions. NeuroAdapt is an exploratory mathematical model; it does not reproduce the brains of real patients."
- each saved experiment records its parameterization status and whether any value differs from the Reference.

Recommended framing for a demo: run all five, show that the curves and hashes coincide, and read the note aloud - the identical result *is* the honest scientific finding (no defensible disorder change yet), not a bug or an omission. The workflow equally supports a **labelled exploratory** run (Custom Brain or an altered slider) to show how an outcome *would* change if a parameter were moved, clearly marked as exploration, not a disorder.

## Assessment

The workflow meets the requirement (independent, saved, retrievable, comparable) and already communicates the identical-result situation accurately. No change is needed for scientific honesty; an optional enhancement would be a one-line on-screen reminder, when a primary batch is run, that identical inputs give identical outputs by construction. Not implemented here.

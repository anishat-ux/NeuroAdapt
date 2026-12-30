# Experiment storage integrity

Testing only; temporary stores; no user data touched. Backend test script exercised `experiment_store` and `comparison` directly.

## Results (all verified)

| Check | Result |
|---|---|
| Saving creates an independent record | Yes - one directory per experiment (experiment.json + timeseries.csv), unique id |
| Later slider/profile changes alter saved experiments | No - saved files byte-identical after editing a profile; snapshot kept the run-time value |
| Rerunning overwrites an earlier result | No - new id each time; `_commit` refuses to replace an existing id (StoreError) |
| Names/labels remain correct | Yes - comparison labels match each profile |
| Timestamps and config snapshots preserved | Yes - id embeds UTC timestamp; profile_snapshot and protocol_snapshot stored immutably |
| Saved graphs reconstructed from correct data | Yes - comparison computes from the stored series (load_experiment), not live sliders |
| Comparison uses saved results, not current sliders | Yes - build_set(ids) reads from disk; confirmed in code and by signature |
| Experiments survive restart | Yes - fresh list_experiments found all records; comparison rebuilt (115 rows) |
| Duplicate names create ambiguity | Low risk - ids are unique (timestamp + profile key + random hex); display labels can repeat but records are keyed by id |
| Malformed/incomplete records handled safely | Yes - a bad experiment.json is reported as a problem and skipped; good records still list |
| Tamper detection | Yes - altering a saved timeseries.csv fails the SHA-256 check on load (StoreError) |

## Notes

- Files are made read-only after writing; a hidden temp directory is renamed into place atomically, so a crash mid-write cannot leave a half-record in the listing.
- A failed run is stored with `status: failed` and no series, so it is distinguishable from a completed run and cannot be mistaken for valid data.
- The store directory is overridable by `NEUROADAPT_RESULTS_DIR`, which is how this audit avoided the default location entirely.

## Verdict

No data-integrity or overwriting risk found (no P0/P1). Storage is append-only, immutable per record, hash-verified, and robust to malformed input and restart.

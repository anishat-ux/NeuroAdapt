# Performance and reliability

Measured on this machine against the live app (port 8731). Real numbers only.

## Timings

| Action | Measurement |
|---|---|
| HTTP first byte (root) | ~0.003 s |
| Home page interactive (Playwright, title visible) | 1.3 s |
| Navigation between pages | ~0.2 s |
| Single simulation (one experiment) | ~0.8 s |
| Run all five primary profiles | ~4 s total (~0.8 s each) |
| First render of an 8-panel view (individual or comparison) | ~8 s |

The ~8 s is Plotly + Streamlit rendering eight overlay charts, not simulation; subsequent interactions are faster. Acceptable for a live demo.

## Reliability tests

| Scenario | Behavior |
|---|---|
| Repeated simulation | each run creates a new id; no overwrite; stable |
| Simulation failure (invalid config) | rejected with a clear message; stored as `failed`, no series; other records intact |
| Missing/invalid inputs | engine validation returns errors; the run does not corrupt the store |
| No saved experiments | comparison reports 5 missing primaries, no crash |
| All five saved | comparison builds (same_protocol, 8 graphs, 115 table rows) |
| Many experiments | listing reads only experiment.json per record and sorts newest-first; a rerun during the audit left 6 records listed cleanly (not stress-tested to hundreds) |
| Malformed record | reported as a problem and skipped; good records still list |
| Tampered series | detected on load (SHA-256), raises StoreError |
| Browser console errors | none observed on any page |

## Limits of this testing

- Not load-tested to hundreds/thousands of experiments; listing is O(n) reads of small JSON files, so large stores would slow the list page, but no correctness risk was found.
- Single machine, single browser (Chrome via Playwright); timings will vary on other hardware.
- Rendering time measured by DOM readiness, not perceived interactivity.

## Verdict

Performant and reliable for the intended use: sub-second simulations, fast navigation, graceful handling of failures, empty stores, malformed records, and tampering. No crashes or console errors. No P0/P1 reliability issue.

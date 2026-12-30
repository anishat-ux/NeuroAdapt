# Five-experiment end-to-end test

Inspection/testing only; no fixes, no user data touched (temporary stores only). Methods: Playwright against the live app (port 8731) plus backend calls to the same functions the UI uses.

## Result: the full workflow completes

| Step | Verified how | Result |
|---|---|---|
| Launch app | streamlit headless + curl + Playwright | HTTP 200, health 200, home renders, no console errors |
| Select + run Reference | Run-all (and single-run backend) | saved, status completed |
| Run BD / MDD / SCZ / ADHD | Run-all through the UI | all five saved; five experiment.json on disk; ~4 s total |
| First experiment unchanged after later runs | byte-compare saved files before/after | identical (immutable snapshots) |
| Independent storage | unique ids; separate directories | 5 unique ids, no overwrite |
| Retrieve all five | list_experiments + comparison build | 5 retrieved, same_protocol True |
| Open graphs | individual view; comparison view | 8 Plotly graphs each |
| Compare outputs | Five-condition comparison view | 8 overlay graphs + metric table |
| Correct association | labels + snapshots | each experiment carries its own profile name and values |
| Identical != different biology | NOT_PARAMETERIZED note shown | "identical ... do not demonstrate biological equivalence" visible |

## Per-experiment notes

Because the four disorder profiles currently equal the Reference, all five experiments produce the **same** trajectory and the **same** trajectory hash. This is expected and is shown honestly on the comparison page. The workflow treats them as five independent records regardless (separate ids, directories, snapshots).

## The one friction point

The comparison graphs are behind the on-page "View" selector. A first-time user who runs all five then stays on the "Profiles & runs" view will see the runs listed but not the overlay graphs until they switch to "Five-condition comparison". Once switched, all 8 graphs and the table appear (verified). Classified P2 (discoverability), not a defect.

## Failure handling

- Invalid configuration (e.g. V_G = 25, no stable baseline): rejected with a clear message; stored as a `failed` record with no series; does not corrupt other experiments.
- Empty store: the comparison reports which primaries are missing and does not crash.

## Conclusion

A first-time user can complete the full five-experiment workflow through the actual interface. All five experiments are independently saved, retrievable, and comparable, and the identical-configuration situation is communicated honestly. The only improvement worth making before a public demo is to make the comparison view easier to find (P2).

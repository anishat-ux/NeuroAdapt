# User experience assessment

Testing only. Judged from a first-time science-fair-judge perspective, using the live app.

## Can a first-time user understand...?

| Question | Can they? | Basis |
|---|---|---|
| 1. What NeuroAdapt investigates | Yes | Home subheader + intro + Tutorial; About page states the question and limits |
| 2. What Reference means | Mostly | Home caption and About explain "baseline"; the word "Reference" is clear in context |
| 3. What the four disorder configurations mean | Yes, if they read the note | profile descriptions + the not-parameterized note; risk if skimmed (see below) |
| 4. How to run an experiment | Yes | explicit "Run this profile and save" and "Run all five primary profiles" buttons |
| 5. How to save | Yes | runs are saved on execution; naming/overwrite is explicit |
| 6. Where to find saved results | Partly | on the same page via the "View" selector; discoverability is the weak point (I01) |
| 7. How to compare | Partly | behind the "Five-condition comparison" view option |
| 8. What the graphs demonstrate | Mostly | panel titles/captions; normalization note could be clearer (I02) |
| 9. What the sliders control | Yes | per-parameter guide with plain names and limitations |
| 10. Scientific limitations | Yes | About page, status warning, comparison note |

## Where a user might misunderstand or mis-click

- **Finding the comparison (P2, I01):** after "Run all five", staying on the "Profiles & runs" view shows the runs but not the overlay graphs; the user must switch the "View" radio. A judge might conclude "there are no graphs" and move on.
- **Reading an axis as a concentration (P3, I02):** normalized variables look like physical quantities without a general on-plot note.
- **Reading "persistent" as disease (mitigated):** the caption addresses this, but a fast reader could still over-interpret.
- **Identical graphs looking like a bug (mitigated):** the not-parameterized note explains it; worth saying aloud in a demo.

## Strengths

- No console errors; fast navigation (~0.2 s) and quick simulations (~0.8 s).
- Honest, specific wording already shipped (not validated, no diagnosis, generic input, identical != equivalent).
- A clear task flow (select profile -> run -> save -> view/compare) with explicit buttons.

## Verdict

The application is understandable to a first-time judge, with one real usability gap (finding the comparison view) and two clarity nits (normalization, model time). The scientific documentation is strong; the main UX work is making the comparison obvious and restating normalization on the plots. No blocking UX defect.

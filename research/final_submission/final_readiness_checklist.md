# Final readiness checklist

Each item is classified: **[COMPLETE]** verified with evidence this stage; **[PREP]** requires presenter preparation/practice; **[OUTSTANDING]** an unresolved issue; **[N/A]** not applicable. Nothing is marked complete without evidence.

---

## Scientific accuracy

- [COMPLETE] Abstract, poster, handout, appendix make no claim that the model reproduces/predicts disorders — verified by the claim audit (`final_claim_and_citation_audit.md`).
- [COMPLETE] Mathematical findings (bistability, identifiability) are stated as model properties, not biology — qualifier present in all four documents.
- [COMPLETE] The four disorder profiles are accurately described as identical to the Reference — verified in source (`profiles.py`: 0 changed values, M_bias=0, not parameterized).
- [COMPLETE] Numeric anchors (Thomas, Dvorzhak, 68-cell counts) match the research CSVs — re-confirmed via the independent-review audit.
- [PREP] Presenter can state the Arriza Km split (18–28 / 48–97 µM) if a judge checks the rounded "tens of µM" wording.

## Presentation clarity

- [COMPLETE] Two timed scripts exist and fit (~3 min / ~7 min) — `research/presentation_rehearsal/timed_presentation_script.md`.
- [COMPLETE] Key terms (astrocyte, microglia, glutamate, normalized, persistent) are defined on first use in the scripts and poster.
- [PREP] Presenter should rehearse both script versions aloud to confirm timing in the room.

## Poster completeness

- [COMPLETE] All 13 required sections drafted in `final_poster_content.md` (title, abstract, question, background, objective, methods, architecture, experimental design, results, interpretation, limitations, future research, references).
- [COMPLETE] Results section uses only verified findings; no invented data/percentages/graph values.
- [PREP] Capture the two recommended screenshots from a live run (8-panel comparison; Explore V_G overlay) and lay out the schematics (synapse/glia cartoon, 12-variable wiring, methods flow, can/cannot box).
- [PREP] Final physical layout and figure captions per the display plan's caption rules.

## Citation accuracy

- [COMPLETE] Every major claim typed and traced to its source; no study cited for a claim it did not establish — `final_claim_and_citation_audit.md`.
- [COMPLETE] Citations support mechanism *forms* and the evidence review, never a calibrated parameter value — verified.
- [PREP] Have per-source verification status (verified DOI/abstract vs recalled) available if a judge asks about a specific reference.

## Application reliability

- [COMPLETE] App structure verified this stage: 9 pages; 8 comparison panels; "Run all five primary profiles (A-secondary)" button; "Compare all five experiments" action; Explore overlay; Custom Brain from Reference.
- [COMPLETE] Deterministic engine, write-once checksum-verified storage, graceful failure handling — confirmed by the prior functionality audit.
- [COMPLETE] 911 automated tests passed on the last full run; no executable file changed since, so the count stands (not re-run this stage by design).
- [PREP] Pre-warm the comparison (run five once) before judging so panels render fast.

## Demo preparation

- [COMPLETE] A single reliable demo sequence is documented and matches the actual app — `final_demo_protocol.md`.
- [PREP] Rehearse the sequence end to end on the judging laptop/browser; pre-select the known-stable Explore value (V_G one step down).

## Backup arrangements

- [COMPLETE] Fallbacks documented for slow rendering, load failure, failed experiment, empty results page, and out-of-scope judge questions — `final_demo_protocol.md`.
- [PREP] Prepare offline screenshots of the 8-panel comparison and the Explore overlay as the load-failure fallback.
- [COMPLETE] Rule established and documented: never substitute invented results if something fails.

## Ability to answer difficult judge questions

- [COMPLETE] 28-question advanced defense + escalating mock session prepared — `research/presentation_rehearsal/advanced_judge_defense.md`, `mock_judging_session.md`.
- [COMPLETE] Hardest questions flagged with honest fallbacks: biological validation/falsifiability ("not yet testable; here's the experiment"); originality (project-level only); glutamate scale mismatch.
- [PREP] Presenter should practice the two overclaim-trap answers (citations support forms; sensitivity ≠ biological importance).

## Outstanding issues

- [OUTSTANDING] None blocking submission. The only open items are presenter-preparation tasks (rehearsal, screenshots, physical poster layout) and one optional precision clarification (Km range). No scientific, citation, or application issue is unresolved.

---

## Summary

- **Verified complete:** scientific accuracy, citation accuracy, poster/demo/defense content, application reliability, backup rules.
- **Requires presenter preparation:** rehearsing scripts and demo; capturing screenshots; physical poster layout; holding the Km split and per-source verification status ready.
- **Outstanding issues:** none blocking.
- **Not applicable:** none.

The written package is submission-ready; what remains is presenter practice and physical assembly.

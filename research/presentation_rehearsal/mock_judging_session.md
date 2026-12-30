# Mock judging session

A realistic, skeptical-but-fair judge interaction, escalating in difficulty, with follow-ups that challenge vague answers. "J" = judge, "P" = presenter. The presenter answers are the defensible ones; weak answers are shown as what to avoid.

---

**J:** Give me your project in two sentences.
**P:** NeuroAdapt is an interactive mathematical model of a small reward circuit that includes neurons, astrocytes, and microglia, so I can study how their communication affects the circuit's response to repeated stimulation. Its main result is a rigorous, honest finding: current evidence doesn't justify disorder-specific parameter values, so I kept the disorder-inspired configurations identical to the baseline rather than invent differences.

**J:** You named four disorders. Which one does the model actually reproduce?
**P:** None. The four are the project's chosen scope, not models I've validated. Right now all four use the Reference's values, and I say so on screen.
**J (follow-up, pressing):** So why mention disorders at all if you don't model them?
**P:** To be transparent about the goal and the method. The disorder names mark where evidence would eventually go. The honest contribution is showing exactly what measurement each would need - not pretending I'm there.

**J:** Your curves are all identical. Isn't that just a null result dressed up?
**P:** It's a deliberate, documented null: I reviewed 68 disorder-parameter combinations and none justified a different number. The identical comparison also proves the workflow and gives the baseline any future change would depart from.
**J (follow-up):** "68 combinations" sounds like a big number. Did you actually do that, or is it a slogan?
**P:** It's real - four disorders times seventeen adjustable parameters, each classified A to E by evidence quality. Zero reached A or B. It's in the research record with the sources and the classification per cell.

**J:** Where did your parameter numbers come from?
**P:** They're exploratory placeholders chosen for a self-consistent resting state, not measurements. The registry labels every default exploratory.
**J (follow-up, challenging an overclaim risk):** But your documentation cites studies. Doesn't that mean the parameters are evidence-based?
**P:** No, and I'm careful not to imply that. Those citations started as recalled, unverified entries; I later verified DOIs and read abstracts, but a citation supports a mechanism's *form*, never a specific calibrated value. The numbers remain exploratory.

**J:** You show a tipping point where the circuit gets "stuck." How do I know that's not a bug in your solver?
**P:** I tested it: the stuck state is a genuine equilibrium of the no-input equations, residual about 3.6e-15, and the boundary barely moves across five solvers and tolerance settings. It's a property of the equations, not the numerics.
**J (follow-up):** Fine, it's real math. Is it real biology?
**P:** I can't claim that. It's mathematical bistability, not experimentally demonstrated biological bistability. Asserting the latter would need calibration and validation I haven't done.

**J:** How would you validate this against actual measurements?
**P:** Put the variables on real scales - starting with a striatal glutamate-uptake curve and the resting glutamate level - map model time to real time, then check the model's recovery dynamics against data it wasn't fitted to.
**J (follow-up):** And until then, what can you actually conclude?
**P:** Only model behavior: how this circuit responds under these equations, where its tipping points are, and which parameters are influential or confounded. No biological conclusion.

**J:** What's genuinely original here? This looks like a standard ODE model with a nice interface.
**P:** The equations and techniques are standard - I don't claim a new method. What's distinctive is integrating neuron, astrocyte, and microglia in one reward-circuit model and, more importantly, the disciplined evidence-and-identifiability review that concluded I can't yet justify disorder values and refused to fake them.
**J (follow-up, skeptical):** Plenty of neuron-glia models exist. Isn't that integration old news?
**P:** At the field level, probably - I haven't run a priority search, so I only claim project-level distinctiveness, not a first. The honesty method is the part I'd defend hardest.

**J:** What's the strongest criticism a computational neuroscientist would level at you?
**P:** That it's an uncalibrated toy model - severe lumping, arbitrary parameters, unmapped timescale, so no biology follows. I agree, and that's exactly my stated position; the contribution is the transparent framework and the identifiability analysis, not biological results.

**J:** Suppose a parameter strongly changes a graph. Doesn't that prove it's biologically important?
**P:** No - that's a trap I explicitly avoid. Strong effect in the model is sensitivity, not biological importance or calibration. Some of the most sensitive parameters, like glutamate uptake, are precisely the ones with no defensible value.

**J:** What would make this project a failure in your own eyes?
**P:** Overclaiming - assigning disorder numbers I can't justify, calling the baseline a healthy brain, or reading the persistent state as a symptom. The documentation and on-screen notes exist to prevent that.

**J (closing):** With more time, what would you improve first?
**P:** One experiment: measuring how astrocytes clear glutamate across several concentrations in the right region, plus the resting level. That single dataset, with a time mapping, would let me put the key parameters on a real scale and start testing disorder directions quantitatively. Everything else - more mechanisms, noise, other circuits - comes after that.

---

## Coaching notes
- The two moments most likely to expose an overclaim: "doesn't citing studies make it evidence-based?" and "strong graph effect = biologically important?" Both answers must stay firm: citations support *forms*, sensitivity is not evidence.
- If cornered on validation, do not improvise a biological claim. Say "not yet testable, here's the experiment."
- Keep returning to the honest frame: model behavior + documented unknowns. That frame answers almost every hard question.

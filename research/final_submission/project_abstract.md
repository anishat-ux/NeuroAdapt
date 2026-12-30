# Project abstract

All versions below avoid claiming that NeuroAdapt reproduces or predicts psychiatric disorders, and describe mathematical findings as model properties, not biological discoveries. Word counts are for the abstract body only (excluding headings).

---

## One-sentence project description

NeuroAdapt is an interactive 12-variable mathematical model of a small reward circuit of neurons, astrocytes, and microglia, built to explore how neuron–glia communication shapes recovery from repeated stimulation and to test honestly whether current evidence can justify disorder-specific parameter values.

---

## 150-word abstract

*(150 words)*

Most computational models of reward circuits track only neurons, yet neurons depend on glial partners: astrocytes clear the main excitatory signal, glutamate, and microglia modulate the immune environment. NeuroAdapt is an interactive mathematical model of a small reward circuit that includes neurons, astrocytes, and microglia as twelve coupled differential equations, built to study whether altered neuron–glia communication changes how the circuit recovers from repeated stimulation. The model is deterministic, its variables are normalized to resting levels, and time is simulation hours. Its verified findings are mathematical, not biological: the equations have two stable no-input states (bistability), and several parameters are confounded or only jointly identifiable, so key values cannot be separated from current data. Across 68 disorder-parameter combinations, none had evidence strong enough to justify a disorder-specific value, so the four disorder-inspired profiles stay identical to the baseline. The contribution is a transparent, reproducible tool and a disciplined evidence-and-identifiability review.

---

## 250-word abstract

*(250 words)*

Most computational models of brain reward circuits represent only neurons, but neurons do not act alone. Astrocytes clear the main excitatory neurotransmitter, glutamate, preventing its buildup, and microglia sense their environment and can shift into a reactive, inflammatory state. Because many brain conditions are thought to involve this neuron–glia teamwork rather than neurons alone, a model that includes all three cell types can ask questions a neuron-only model cannot.

NeuroAdapt is an interactive mathematical model of a small reward-related circuit built from twelve coupled differential equations representing dopamine input, two neuron populations, astrocytic glutamate and calcium, microglial signaling, synaptic strength, accumulated stress, and a repair reserve. Its research question is whether altered neuron–glia communication changes how well the circuit recovers from repeated stimulation. The model is deterministic; variables are normalized to resting levels and time is simulation hours, because the physical scales are not fixed by measurement.

The findings are mathematical, not biological. The equations have two stable no-input states, so a trajectory can either recover or settle into a persistent high-stress state; this bistability was verified as a property of the equations. Several parameters are confounded or only jointly identifiable, so they cannot be pinned down from available data. Reviewing 68 disorder-parameter combinations, none had evidence strong enough to justify a disorder-specific value, so the four disorder-inspired profiles remain identical to the reference baseline rather than being assigned invented differences. The contribution is a transparent, reproducible exploration tool and a rigorous evidence-and-identifiability review that includes an honest negative result.

---

## Short nontechnical explanation for visitors

Your brain's neurons are helped by other cells. Astrocytes act like cleaners, mopping up a chemical signal called glutamate so it doesn't pile up, and microglia act like the brain's immune guards. Most computer models of the brain leave these helper cells out. NeuroAdapt is a computer model that includes all three and lets you watch what happens to a small "reward" circuit when it's stimulated over and over.

I used it to ask a careful question: can today's scientific evidence tell us how to set the model's numbers differently for conditions like depression or ADHD? When I checked the evidence piece by piece, the honest answer was no — there isn't enough solid data yet. So instead of making up differences to get dramatic graphs, I kept the conditions identical and showed exactly why, and exactly which experiment would be needed to change that. The project's real result is doing the science honestly: a transparent, reproducible tool that clearly states what it can and cannot show.

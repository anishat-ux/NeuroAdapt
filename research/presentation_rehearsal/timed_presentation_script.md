# Timed presentation script

Two spoken versions. Natural language, terms defined on first use, transitions marked, and demo cues in **[DEMO: ...]**. No invented results; the model does not reproduce psychiatric disorders.

Key honesty rules kept throughout: the Reference is a mathematical baseline (not a normal brain); the disorder-inspired profiles are hypothetical and currently identical to the Reference; "persistent" is a mathematical state, not a symptom; variables are normalized (baseline = 1), not concentrations; time is simulation hours, not real time; bistability is a model property, not an experimentally shown biological fact; our tests validate the software, not the biology.

---

## Version A - 3 minutes

**[0:00-0:25] Opening**
"Most computer models of the brain track only neurons. But neurons are supported by other cells - astrocytes, which clean up chemical signals, and microglia, the brain's immune cells. My project, NeuroAdapt, is an interactive mathematical model of a small reward-related brain circuit that includes all three, so I can explore how that teamwork affects the circuit when it's stimulated repeatedly."

**[0:25-0:50] Question and approach**
"My research question: does altered communication between neurons and these support cells change how well the circuit recovers from repeated stimulation? I built it as twelve linked equations and then - this is the important part - I tested honestly what the science can and cannot tell me about the numbers in those equations."

**[0:50-1:40] Demonstration** **[DEMO: Saved Experiments page]**
"Here's the model. There's a Reference - a mathematical baseline, not a claim about a healthy human brain - and four configurations inspired by bipolar disorder, depression, schizophrenia, and ADHD. I run all five." **[DEMO: click Run all five; it jumps to the comparison]** "It compares them on eight panels. Notice the curves lie exactly on top of each other. That's on purpose: I reviewed the evidence for every parameter and every disorder, and none was strong enough to justify a different number - so I kept them identical rather than invent differences."

**[1:40-2:20] The finding and the honesty**
"So my main finding isn't a dramatic difference - it's that the honest answer right now is 'we can't justify disorder-specific numbers yet,' and I can show exactly why. The model is still useful: I can change one mechanism and watch what happens." **[DEMO: Explore page, lower glutamate clearance one step, Run]** "Here I slow down how fast astrocytes clear glutamate; glutamate rises and the circuit can tip from recovering to staying stuck. That's a model behavior I'm exploring, clearly labeled - not a disorder."

**[2:20-3:00] Contribution and close**
"What's distinctive is the method: a transparent model plus a documented, reproducible evidence review that says what it knows and what it doesn't. If I could run one real experiment next, it would be measuring how fast astrocytes actually clear glutamate across concentrations - that single measurement would let me start putting real numbers in. NeuroAdapt shows that scientific restraint can be a result in itself."

---

## Version B - 7 minutes

**[0:00-0:40] Opening**
"When we picture the brain, we picture neurons firing. But neurons don't work alone. Astrocytes - star-shaped support cells - clear away the main excitatory signal, glutamate, so it doesn't build up. Microglia are the brain's immune cells; they sense trouble and can switch into a reactive, inflammatory state. My project, NeuroAdapt, is an interactive mathematical model of a small reward-related circuit - the kind involved in motivation - that includes neurons, astrocytes, and microglia together, so I can study how their communication shapes the circuit's response to repeated stimulation."

**[0:40-1:20] Problem and question**
"Here's the motivation. Many brain conditions involve not just neurons but this neuron-glia teamwork, and it's hard to study how small changes in that teamwork add up over time. A model lets you turn one knob at a time. My research question is: does altered neuron-glia communication change how vulnerable this circuit is to repeated reward-related input - does it recover, or get stuck? Transition: to answer that, I first had to build the circuit."

**[1:20-2:20] Architecture and biology** **[DEMO: Model Modules / Architecture]**
"The model has twelve quantities that change over time: dopamine input, two neuron populations called D1 and D2, the astrocyte signals - glutamate and calcium, the immune signals - nucleotides, adenosine, microglial reactivity, and cytokines, plus synaptic strength, accumulated stress, and a repair reserve. They're wired the way biology suggests: astrocytes clear glutamate with a standard saturating uptake rule, microglia ramp up and resolve, and dopamine gates how synapses strengthen or weaken. Every connection is tied to a line of equations and to the literature."

**[2:20-3:00] Mathematical approach**
"Mathematically it's a system of differential equations solved over time. One important design choice: all the variables are normalized, meaning the resting level of each is defined as 1, and time is in 'model hours.' I do that because the real physical scales aren't pinned down by measurement, so I describe relative changes honestly instead of pretending to know exact concentrations or real durations."

**[3:00-4:20] Profiles and workflow** **[DEMO: Saved Experiments page]**
"There are five configurations: a Reference baseline and four inspired by bipolar disorder, depression, schizophrenia, and ADHD. These four were the scope I chose at the start, not a ranking of which disorders matter most. I run each as an independent, saved experiment. Let me run all five at once." **[DEMO: Run all five -> comparison]** "It saves five separate records and shows a side-by-side comparison on eight panels plus a numbers table. And you can see every curve is identical."

**[4:20-5:20] The central finding**
"Why identical? Because I did the hard part honestly. I checked the experimental evidence for every parameter against every disorder - 68 combinations - and asked whether any justified a specific number. The answer was none: a few suggested a direction, several contradicted each other, and most had no usable data. The one functional measurement in schizophrenia even showed no change. So rather than invent multipliers to make the graphs look different, I kept them equal to the Reference and documented exactly why. Identical graphs mean 'no defensible numbers yet' - not 'these disorders are biologically the same.'"

**[5:20-6:10] Exploration and model behavior** **[DEMO: Explore page]**
"The model is still a useful exploration tool. On this page I can change one mechanism and compare it to the Reference. Watch - I slow astrocyte glutamate clearance by one step and run." **[DEMO: altered overlays grey-dashed Reference]** "Glutamate rises, and near a sharp tipping point the circuit flips from recovering to staying in a high-stress state. I verified this tipping point is a real property of the equations - two genuine stable states - not a numerical glitch. But it's a mathematical behavior I'm exploring, clearly labeled, not a simulation of a disorder. I can also build my own 'Custom Brain' configuration from the Reference."

**[6:10-7:00] Contributions, limitations, future, close**
"So what did I actually contribute? A transparent, reproducible neuron-glia model with 911 automated tests, and a documented evidence-and-identifiability review that establishes what can and can't be claimed. Its limits are real: it's not validated, the numbers are exploratory, and it makes no diagnosis or prediction. To improve it, the single highest-value next step is measuring how astrocytes clear glutamate across several concentrations in the right brain region - that would let me put real numbers on the key parameters. NeuroAdapt's main lesson is that doing the science honestly, including knowing when to say 'not yet,' is itself a result."

---

## Timing notes
- Version A: 11 sections, ~3:00. If short on time, the openers and the "identical on purpose" demo are the must-keep beats.
- Version B: ~7:00 with two short demo pauses; let the 8 panels render (~8 s) during the "why identical" explanation so there is no dead air.
- Both: define astrocyte, microglia, glutamate, normalized, and "persistent" on first use (done above).

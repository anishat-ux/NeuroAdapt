# Graph accuracy and interpretation

Testing only; no graph code changed.

## What is plotted and whether it is correct

Eight panels, each drawn from the saved time series (verified: the comparison module computes "everything from STORED data" via `load_experiment`, not from live slider state):

| Panel | Variables | Compartment/label accuracy |
|---|---|---|
| Dopamine response | D | effective dopamine elevation (input filter); labeled as a response, not a concentration |
| D1-type activity | N1 | firing fraction |
| D2-type activity | N2 | firing fraction |
| Synaptic strengths | W1, W2 | normalized synaptic strengths |
| Astrocytic Ca and glutamate | Ca, G | normalized; G is the ambient pool |
| Microglia and cytokines | Mr, Cy | abstract reactivity index and lumped cytokine |
| Stress and reserve | S, R | latent indices |
| Recovery trajectories | recovery vars | per-variable deviation |

- **Legends identify the correct experiment** (labels match each saved experiment; verified).
- **Data correspond to the saved experiment** (stored series, hash-verified on load).
- **Overlay scaling:** multiple experiments share one time axis and one set of stimulation markers only when `same_protocol` is true; otherwise the comparison shows the table and an explicit error, which prevents misleading overlays.

## Interpretation safeguards present

- Normalized variables: the per-parameter guide states normalization (e.g. K_G "normalized to baseline glutamate, not a concentration"); the series column unit is documented.
- Model time: the series time column is "model time (h)".
- Persistent state: the results view caption says a persistent end state is "a mathematical property of the equations, not evidence of an equivalent biological state".

## Interpretation risks (P3)

- **Normalized vs physical concentration (I02):** plot axes show normalized values; there is no single general note on the plots stating "baseline = 1, not a concentration". A judge could misread an axis. The information exists in tooltips/About but not beside every chart.
- **Model time vs real time (I03):** labeled "model time (h)" but not restated as "not calibrated to real biological time" next to the plots.

## Variable distinctions

The interface does distinguish the eight mechanism groups (separate panels with titles and captions), so neural activity, plasticity, glutamate, calcium, nucleotide/adenosine, microglial reactivity, cytokines, and stress/recovery are each separately plotted and labeled.

## Verdict

Graphs are mathematically and scientifically accurate and traceable to the correct saved data; overlays avoid misleading scaling by construction. The only issues are presentation clarity about normalization and model time (P3), not correctness.

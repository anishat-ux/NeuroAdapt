# Circuit animation: visual property -> engine variable

Generated from `app/core/circuit.py` by `app/tools/make_viz_docs.py`. The animation draws engine trajectories only; it contains no model equations and does not interpolate between samples. Each property's display level is `clip((x - lo) / (hi - lo), 0, 1)` with the range below. Levels are display scales, not concentrations or physical units. The schematic shows conceptual model populations, not anatomy.

Time: the playback cursor indexes the same time grid as the Plotly figures. Pulse highlighting uses the engine's input indicator eps(t); pulse numbers come from the protocol.

| element | visual property | engine variable | data source | display range |
|---|---|---|---|---|
| Dopamine input pathway (to D1 and D2) | line width and brightness | Dopamine D (`D`) | state: State D (equation E1, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | lo = 1 (rest), hi = 1 + A (the model's ceiling during a pulse) |
| Cortical synapse onto D1 population | line thickness | D1-type synaptic strength W1 (`W1`) | state: State W1 (equation E9, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | [W_min, W_max] |
| Cortical synapse onto D2 population | line thickness | D2-type synaptic strength W2 (`W2`) | state: State W2 (equation E10, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | [W_min, W_max] |
| D1-type population | fill intensity | D1-type activity N1 (`N1`) | algebraic: Algebraic `N1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). | [0, 1] (model fraction); normalized firing rate |
| D2-type population | fill intensity | D2-type activity N2 (`N2`) | algebraic: Algebraic `N2` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). | [0, 1] (model fraction); normalized firing rate |
| Glutamate cloud around the synapses | opacity | Extracellular glutamate G (`G`) | state: State G (equation E2, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | min-max over both conditions and their baselines (shared scale) |
| Astrocyte uptake rim | rim thickness | Glutamate-uptake capacity U (`U`) | state: State U (equation E8, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | [0, U_max] |
| Astrocytic calcium glow (observational, no outgoing link) | glow intensity | Astrocytic calcium Ca (observational) (`Ca`) | state: State Ca (equation E3, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | [0, phi_Ca] |
| Nucleotide pool halo | opacity | Extracellular nucleotide pool Nu (`Nu`) | state: State Nu (equation E4, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | min-max over both conditions and their baselines (shared scale) |
| Adenosine halo | opacity | Extracellular adenosine Ad (`Ad`) | state: State Ad (equation E5, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | min-max over both conditions and their baselines (shared scale) |
| Adenosine -> neurons (A1) links | line width | A1 receptor occupancy a1 (`a1`) | algebraic: Algebraic `a1` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). | [0, 1] (model fraction); A1 occupancy |
| Nucleotide -> microglia (P2Y12-type) link | line width | P2Y12-type signaling y12 (`y12`) | algebraic: Algebraic `y12` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). | [0, 1] (model fraction) |
| Nucleotide -> microglia (P2X7-type) link | line width | P2X7-type activation x7 (`x7`) | algebraic: Algebraic `x7` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). | [0, 1] (model fraction); near 0 at rest (steep threshold, r7 not calibrated) |
| Microglial surveillance processes | process length | Microglial sensing engagement Mp (`Mp`) | algebraic: Algebraic `Mp` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge on each sampled state x(t) and input eps(t). | min-max over both conditions and their baselines (shared scale) |
| Microglial body | fill intensity | Microglial reactivity Mr (`Mr`) | state: State Mr (equation E6, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | [0, 1] (model fraction); reactive fraction |
| Cytokine ring around microglia | opacity | Cytokine state Cy (`Cy`) | state: State Cy (equation E7, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | min-max over both conditions and their baselines (shared scale) |
| Stress gauge | bar length | Accumulated stress S (`S`) | state: State S (equation E11, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | min-max over both conditions and their baselines (shared scale) |
| Repair-reserve gauge | bar length | Repair reserve R (`R`) | state: State R (equation E12, `equations.py`), integrated by `simulate.simulate` (Radau, rtol 1e-8) | [0, 1] (model fraction) |

Static elements (no variable): cortical input node, cell outlines, labels. The calcium glow has no outgoing link because Ca has no downstream effect at rho_A = 0. The dopamine pathway has no visual link to stress.

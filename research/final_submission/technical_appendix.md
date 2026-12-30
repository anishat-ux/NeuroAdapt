# Technical appendix

A judge-accessible technical reference. It uses the actual state-variable and parameter names from the engine and introduces **no new equations or parameter values**. Every statement is drawn from the verified model source and the finalized research record.

---

## 1. Main state variables (twelve)

Names as they appear in the engine (`neuroadapt_model.state.STATE_NAMES`): `D, G, Ca, Nu, Ad, Mr, Cy, U, W1, W2, S, R`.

| Variable | Meaning |
|---|---|
| **D** | dopamine input/level |
| **W1**, **W2** | synaptic strength of the D1 and D2 pathways |
| **G** | ambient (extracellular) glutamate — one lumped pool |
| **Ca** | astrocytic calcium (observational — see §6) |
| **Nu** | nucleotide pool (ATP-like) |
| **Ad** | adenosine |
| **Mr** | microglial reactivity — a single scalar index in 0–1 |
| **Cy** | lumped pro-inflammatory cytokine index |
| **U** | astrocytic glutamate-clearing capacity |
| **S** | accumulated stress |
| **R** | repair reserve |

All variables are **normalized** (each resting level defined as 1), not physical concentrations.

## 2. Roles of the three cell types

- **Neurons** — represented by the dopamine input and two population pathways (D1/D2), whose synaptic strengths (W1, W2) change under dopamine-gated plasticity.
- **Astrocytes** — clear ambient glutamate (via V_G, K_G) and carry a calcium signal (Ca) driven by dopamine/glutamate. Astrocytes are the circuit's glutamate housekeepers in the model.
- **Microglia** — the immune component: they sense purinergic/cytokine signals and their reactivity index (Mr) rises and resolves, producing a lumped cytokine signal (Cy).

## 3. Main mathematical mechanisms

- **Saturating glutamate uptake** — astrocytic clearance uses a Michaelis–Menten form: uptake = V_G × U × G / (K_G + G). V_G is the maximal clearance rate; K_G is the glutamate level at half-maximal clearance; U is the clearing capacity.
- **Microglial reactivity dynamics** — Mr is driven up by purinergic (P2X7-type, k_X7) and cytokine (k_Cy) signals and decays back toward rest (k_off); it produces the cytokine index Cy.
- **Dopamine-gated plasticity** — a three-factor rule gates how the D1 and D2 synaptic strengths (W1, W2) change; parameters eta1/kappa1 (D1 rate/gain) and eta2/lambda2 (D2 rate/gain).
- **Stress and recovery** — stress (S) accumulates when glutamate, activity, or cytokines run high; a reserve (R) repairs it. The interplay produces either recovery or a persistent high-stress state.

## 4. Glutamate uptake and its calibration limitations

The uptake form is standard and literature-supported, but the model's G is a **normalized ambient pool on a model timescale**, which is a different quantity from what the available measurements describe:
- Cloned transporter kinetics (EAAT Km, roughly tens of micromolar; Arriza 1994) describe transporter affinity, not the ambient half-saturation.
- Striatal clearance measurements (resting ~1.5 µM, uptake ~7.4 µM/s, T80 ~3.2 s; Thomas 2009) are applied-bolus, seconds-timescale.
- Perisynaptic decay (TauD ~3.4 ms WT vs ~11.3 ms Huntington; Dvorzhak 2019) is synaptic-cleft, milliseconds — the closest regional match but still not the ambient pool.

Because the model recomputes a release term so resting glutamate stays at 1 for any V_G/K_G, **a resting level cannot constrain V_G or K_G**, and a single clearance curve constrains only a combination of them. Calibrating them needs a concentration–response curve spanning the saturation knee plus a physical scale. None of this is done, so V_G and K_G remain exploratory.

## 5. Parameter identifiability and confounding

Verified structural results about the model (not about biology):
- **V_G and K_G are only jointly identifiable**: a single relaxation/clearance curve fixes the combination V_G·K_G/(K_G+1)² + k_G, not each separately.
- **V_G is confounded with capacity**: uptake enters as the product V_G × U, so V_G cannot be separated from the capacity state U.
- **eta2 and lambda2 are structurally inseparable**: with the psi2 pathway off, they enter only as their product (settings with an equal product give an identical trajectory hash).
- **r7 and k_X7 are locally near-degenerate** and nearly silent near the Reference.
- V_G and K_G sit **near an abrupt recovery/persistent boundary**, so small changes there can flip the outcome.

These are why disorder-specific values cannot simply be read off from data even where a measurement exists.

## 6. Bistability and the no-input equilibria

The equations have **two stable no-input equilibria**. After a stimulation, the trajectory settles onto one: the low-stress "recovered" state or the high-stress "persistent" state. This was verified as a genuine mathematical property — the persistent end-state solves the no-input steady-state equations as a true root (residual on the order of 1e-15), and the recovery/persistent boundary moves by less than about one part in a million across multiple solvers and tolerance settings. This is **mathematical bistability**, demonstrated for the model's equations; it is **not** experimentally demonstrated biological bistability, and "persistent" is not a symptom.

## 7. The five-profile experimental workflow

- Five profiles: `reference, bd_inspired, mdd_inspired, scz_inspired, adhd_inspired`. The four disorder-inspired profiles currently carry **no changed values** relative to the Reference (zero overrides; M_bias = 0; not parameterized).
- Running "all five" (protocol A-secondary) executes each as an **independent, timestamped experiment** and saves it, then presents a side-by-side comparison on **eight panels** (dopamine; D1; D2; synaptic; astrocyte; microglia; stress; recovery) plus a numeric table.
- Because inputs are identical, outputs are identical. This is the honest baseline: any future evidence-based change would appear as a departure from it.

## 8. Experiment storage and reproducibility

- The engine is **deterministic**; each run produces a fixed trajectory hash, so identical inputs yield identical, verifiable outputs.
- Saved experiments are **written once (immutable) and verified by checksum on load**, so a stored result cannot silently change.
- Failed configurations are rejected with a clear message and stored as "failed" without affecting other records.
- **911 automated tests** check the engine's mathematical invariants.

## 9. Software validation vs biological validation

- **Software validation (done):** the 911 tests and fixed hashes confirm the code computes what the equations specify, reproducibly. This establishes correctness of the implementation.
- **Biological validation (not done):** confirming the equations describe real biology would require placing variables on physical scales, mapping model time to real time, and comparing predictions to independent measured data the model was not fitted to.
- The project claims only the first. Every reported behavior — bistability, the V_G/K_G boundary, the identifiability results — is a **model property**, not a biological finding.

# Published computational model comparison

Research only. Question: does any published computational model supply a disorder-specific parameter value that can legitimately inform a NeuroAdapt parameter? **Answer: no.** A published model's chosen value is not an experimentally established biological value, and in every case the model structure, variables, or units differ enough to block direct transfer.

## Models reviewed

DOIs confirmed to resolve to the cited paper via Crossref this stage are marked `verified_metadata`; the parameter content is carried from the prior-stage inventory (`cross_disorder_parameter_evidence/computational_model_parameter_inventory.csv`) and the compatibility audit.

| Model | DOI | Verification | System / compartment | How values were obtained | Comparable structure to NeuroAdapt? | Transferable value? |
|---|---|---|---|---|---|---|
| Flanagan et al. 2018, PLoS Comput Biol | 10.1371/journal.pcbi.1006040 | verified_metadata (title: "A computational study of astrocytic glutamate influence on post-synaptic neuronal excitability") | Astrocytic EAAT2 transporter *cycle* (explicit transporter states) | Mechanistic transporter-state model | No — explicit transporter cycle vs NeuroAdapt's single lumped Michaelis–Menten uptake (E2) | No — incompatible structure; no single V_G/K_G to lift |
| Vaughan et al. 2018, J Neuroinflammation | 10.1186/s12974-018-1384-1 | verified_metadata (title: "A mathematical model of neuroinflammation in severe clinical traumatic brain injury") | Neuroinflammation with M1/M2 states and 4 named cytokines | Parameter table (TBI-calibrated) | No — M1/M2 + named cytokines vs NeuroAdapt's single scalar Mr and single lumped Cy | No — different state partition and a different disease (TBI, not BD/MDD/SCZ/ADHD) |
| Gurney et al. 2015, PLoS Biol | 10.1371/journal.pbio.1002034 | prior inventory (not re-fetched this stage) | Cortico-striatal three-factor plasticity | Framework / learning rule | Partial — supports the *form* of the dopamine-gated D1/D2 rule (eta/kappa) | No — supplies the rule form, not a rate or gain value |
| Antal et al. 2026 | 10.1007/s11064-026-04885-6 | prior inventory | Human cortical neurotransmitter cycling (metabolism) | Km/Vmax in mM, per-minute | No — metabolic model, different variables/units (mM/min) | No — units and variables incompatible with NeuroAdapt's normalized, per-model-hour scheme |
| Dvorzhak et al. 2019 (data-model) | 10.1523/jneurosci.2865-18.2019 | prior inventory | Striatal perisynaptic clearance | Fitted TauD (3.39 ms WT / 11.28 ms HD) | Partial — clearance, but wrong compartment (cleft, ms) | No — relative-change anchor only; Huntington, not the four disorders; wrong timescale |

## Why none transfers

1. **Structure mismatch.** NeuroAdapt's glutamate uptake is one lumped saturating term (E2: `V_G*U*G/(K_G+G)`). Flanagan's transporter-cycle model and Antal's metabolic model have no single quantity equal to V_G or K_G; Vaughan's M1/M2 cytokine states have no single quantity equal to the scalar Mr or lumped Cy.
2. **Units/timescale mismatch.** NeuroAdapt is normalized (G0≡1) and runs in model-hours; the published values are in mM, µM, ms, or per-minute. Without the unknown physical reference concentration Gref and a model-time mapping, no published rate lands on NeuroAdapt's axes.
3. **Not disorder-specific / wrong disorder.** Vaughan is TBI; Dvorzhak is Huntington. None provides a BD/MDD/SCZ/ADHD-specific parameter set.
4. **Chosen ≠ measured.** Where a published model lists a value, it is typically a fit or an illustrative choice, not an independently measured biological constant — so even a structurally compatible value would not be evidence for a biological parameter.

## Bottom line

No published computational model supplies a value that can be transferred into a NeuroAdapt disorder parameter. Gurney supports the *form* of the plasticity rule (already reflected in the model's structure, not a disorder value); every other model differs in structure, units, timescale, or disease. This reinforces the per-disorder conclusion: no A/B cell, no defensible number.

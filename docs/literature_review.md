# NeuroAdapt literature integration and critical evidence review (Stage 4, Task 5)

**Purpose.** Treat each NeuroAdapt model relationship as a *hypothesis to be challenged*, not a conclusion to support. For every claim this review separates (a) evidence that a biological *mechanism exists* from (b) evidence for the specific *equation, parameter value, or predicted system-level behavior*. A paper showing a receptor or pathway exists does **not** validate an equation, a parameter, or a predicted outcome.

**Model status.** NeuroAdapt is an exploratory, uncalibrated ODE model. All parameter magnitudes are exploratory placeholders. Nothing here recalibrates the model or changes any equation, default, experiment record, or transcriptomic output.

**Evidence-status rule.** This review may *lower* confidence. It never raises any of the 27 evidence-registry entries to `supported`, `verified`, or `empirically_calibrated`. Four literature-assessment levels are used (added as new columns in `evidence/registry.csv`, originals preserved):
- `challenged` — evidence directly contradicts or substantially undermines the claim.
- `contested` — credible research supports competing interpretations or produces inconsistent findings.
- `insufficient_evidence` — available research does not adequately establish the claim (lack of support, not contradiction).
- `weakly_supported` — some evidence exists, but important limitations prevent a strong conclusion.
Any upgrade toward "supported" requires separate user review; the per-entry upgrade-candidate list (Section 4) is currently empty on purpose.

**Source verification.** Every identifier (PMID/PMCID/DOI) in this review and in `docs/literature_sources.md` appeared verbatim in a fetched Europe PMC record. Where only the bibliographic record (not the abstract/full text) was read, the source is flagged. Identifiers that could not be verified were omitted. See `docs/literature_sources.md` for the full list with verification levels and the search-method limitations.

**Search limitations.** Searches used Europe PMC. Most papers were read at abstract level; a few at full text; some verified as bibliographic records only. Zero-hit title-restricted queries indicate absence *in that index and query form*, not absence in the literature. Claims for which adequate literature could not be located are flagged as `insufficient_evidence` and listed in Section 5.

---

## 1. The persistent-state finding: deepest review

### 1.1 The computational result (preserved, accurate)

The frozen Reference model has **two stable equilibria separated by a saddle** (bistability). The repeated-input protocol can move the model from the low-stress basin into the **second stable high-stress state**, which **remains stable after the input ends**. These are genuine properties of the implemented equations, verified numerically across solvers and tolerances. This review does not dispute them.

**The firewall (used throughout):** *The model exhibits a protocol-driven transition to a second stable high-stress attractor; whether a real neuron–glia system has an equivalent attractor under these conditions is an open empirical question the model does not resolve.*

- **Mathematical persistence** = the ODE settles on a second stable fixed point and does not return to baseline within the horizon. Established.
- **Biological persistence** = a real neuron–glia system undergoes an equivalent lasting shift under a comparable trigger, timescale, and recovery profile. A separate claim, assessed below.

`S` ("accumulated stress") is a **dimensionless mathematical index with no established biomarker or direct measurement counterpart**. A high stable `S` is not a measured quantity staying high.

### 1.2 Which terms create the second equilibrium vs which let a protocol reach it

Preserved exactly from the ablation findings:

| Manipulation | Second stable equilibrium | Tested protocol reaches it |
|---|---|---|
| Remove `k_MS` (stress → reactivity drive) | **Removed** | n/a |
| Remove `k_UC` (cytokine → uptake suppression) | Retained | **No** |
| Remove `sigma_G` (glutamate → stress) | Retained | **No** |
| Turn off cytokine feedback `k_Cy` | **Not removed by itself** | — |

So **existence** of the second attractor requires `k_MS`; the cytokine→reactivity loop and stress dynamics contribute, but turning off `k_Cy` alone does not remove bistability. `k_UC` and `sigma_G` are **protocol-reachability** terms, not existence terms. **Every one of these magnitudes is exploratory and uncalibrated.** A state that *exists* but is hard to *reach* is a different and weaker claim than one that is easily triggered.

### 1.3 Does a defensible biological analogue exist?

**Lasting biological state changes after a transient trigger do exist**, but none of the retrieved evidence demonstrates a self-sustaining bistable neuron–glia state produced by a few dopamine pulses over days:

- **Innate immune memory in microglia** (Wendeln et al., *Nature* 2018; PMID 29643512): a brief peripheral inflammatory stimulus leaves a durable (≥6 months) epigenetic glial imprint. *Mismatch:* the trigger is peripheral inflammation, not dopamine, and the persistent state is altered *responsiveness to later challenges* (priming/tolerance), not a self-sustaining high-activity attractor. The same mechanism can push the state in either direction (training vs tolerance).
- **Persistent behavioral/dopaminergic sensitization** after amphetamine (Robinson et al., *Brain Res* 1988; PMID 2847849): lasting latent hypersensitivity after weeks of escalating dosing, with *baseline behavior roughly normal*. *Mismatch:* latent sensitization to a later challenge is the opposite of a persistently elevated baseline, and the trigger is weeks of escalating doses.
- **Incubation of craving** (Pickens et al., *Trends Neurosci* 2011; PMID 21764143): a time-dependent *increase* over weeks of withdrawal after long-access self-administration. *Mismatch:* not a state that appears during input and then self-maintains; mechanisms are synaptic/circuit, not a cytokine–glia feedback lock.
- **Allostasis in addiction** (Koob & Le Moal 2001 PMID 11120394; Koob 2008 PMID 18614026) — a conceptual set-point-drift framework, triggered by chronic escalating use, not a demonstrated mathematical bistability.
- **Behavioral tipping points in mood** (van de Leemput et al., *PNAS* 2014; PMID 24324144) support "alternative stable states" only as a *hypothesis at the behavioral level*, with **no neuron–glia or dopamine component**, and the approach itself is contested (Bos & De Jonge, *PNAS* 2014; PMID 24550518, "a great idea that still needs empirical proof").

A **direct-demonstration check** (title queries combining "bistab*"/"multistab*"/"hysteresis" with microglia/astrocyte/inflammation/mood) returned only conference abstracts and no primary demonstration. This absence is informative within the index/query form used.

### 1.4 Alternative explanations and omitted processes (the strongest objections)

1. **Generic positive-feedback bistability.** Any ODE with saturating positive feedback and linear decay can produce a saddle-node pair under suitable parameters. A second attractor therefore shows the *equations permit* a locked state, not that any tissue has one. Attractor framings in computational psychiatry are explicitly theoretical (Gauld & Depannemaecker, *Front Psychol* 2023, PMID 36844296; Rolls, *Transl Psychiatry* 2021, PMID 33846293), and the field is cautioned that such models "need time and context" (Hitchcock, Fried & Frank, *Annu Rev Psychol* 2022, PMID 34579545).
2. **Omitted homeostatic/opposing feedback.** The model's cytokine arm only amplifies reactivity, but astrocyte-derived TNF can act as a *stabilizing, activity-dependent negative feedback* in homeostatic synaptic plasticity (Heir et al., *J Neurosci* 2024, PMID 38395613; and Turrigiano & Nelson, *Nat Rev Neurosci* 2004, PMID 14735113). A homeostatic arm could prevent a locked state.
3. **Omitted resolution/recovery.** Inflammation resolution and microglial return to surveillance are not represented beyond passive decay; no verified source was retrieved either way, so this is flagged rather than asserted.
4. **Dopamine's glial actions may be protective, not pro-inflammatory** (Nishikawa et al., *Neurochem Int* 2023, PMID 36608872; title/abstract-level, flagged to check): if so, the direction that drives the model toward the high state is itself contestable.
5. **Reactive glial states are not a single binary axis** (Escartin et al., *Nat Neurosci* 2021, PMID 33589835): mapping a scalar `S` with two attractors onto "reactive vs not" contradicts the multidimensional view of glial states.

### 1.5 Verdict on biological persistence: **UNSUPPORTED (with the mathematical result intact)**

The biological-persistence reading is **not supported** by the retrieved literature. Lasting glial/dopaminergic changes after transient triggers exist, but in every retrieved case the **trigger, timescale, or form of persistence differs** from "a few dopamine pulses over days producing a self-sustaining high-stress attractor," and no direct demonstration of neuron–glia bistability was found. Counter-evidence points to homeostatic opposition and possibly protective dopamine actions.

**The computational finding stands on its own as a mathematical property of these ODEs. The biological claim does not follow from it.** Future-model directions: add explicit homeostatic/resolution terms and test whether the second equilibrium survives; report what fraction of parameter space is bistable (to separate a generic cusp from a fine-tuned one); predict testable signatures (hysteresis, critical slowing down, dependence on pulse number/spacing); and define `S`/`R` operationally against measurable composites before any biological claim.

---

## 2. Claim-by-claim review (E01–E27)

Each entry: falsifiable claim → mechanism-existence → challenge (contradiction / null / competing / context) → what the model lumps or fixes → verdict / assessment. Full citations in `docs/literature_sources.md`.

### Glutamate and astrocytic uptake (E01–E04, E25)

- **E01 — astrocytic GLT-1/EAAT2 clears most glutamate; saturable (E2; V_G, K_G, U_max).** Mechanism strongly supported (Rothstein 1996 PMID 8785064; Tanaka 1997 PMID 9180080). *Challenge:* neuronal transporters contribute and uptake depends on transporter surface diffusion/positioning (Murphy-Royal 2015 PMID 25581361); Km is not fixed across conditions (Schlag 1998 PMID 9495799); no source validates the Michaelis–Menten form or the single-pool `U`. **weakly_supported.**
- **E02 — reduced NAc uptake/GLT-1 after stimulant withdrawal (E8; k_UD, K_UD).** Supported for *cocaine, rat NAc, long-access + prolonged withdrawal* (Knackstedt 2010 PMID 19717140; Kim 2018 PMID 28919080). *Challenge:* methamphetamine shows **no change** (Siemsen 2019 PMID 30926546) or the opposite (Nishino 1996 PMID 8959043, title only); oxycodone does not reduce GLT-1 (Hart 2025 PMID 40635497); GLT-1 overexpression did not block reinstatement (Logan 2018 PMID 29567092). Pooling all "stimulants" into one signed `k_UD` is not supported. **contested.**
- **E03 — cytokines (TNF, IL-1β) reduce astrocytic transporters (E8; k_UC).** Down-regulation documented (Korn 2005 PMID 16123171; Carmen 2009 PMID 19368827). *Challenge:* TNF *increases* GLT-1 in other preparations (Dumont 2014 PMID 24836816; Focant 2011 PMID 21371514) and IL-1β can *raise* uptake (Zumkehr 2018 PMID 29710703; Namekata 2008 PMID 18332114). Sign depends on transporter subtype/dose/duration; a fixed negative `k_UC` is not justified. **contested.**
- **E04 — adaptive uptake upregulation by elevated glutamate (E8; k_UG, G_a, U_max).** Exists in murine culture as a fast (~2×) surface-trafficking effect (Duan 1999 PMID 10575016). *Challenge:* no in-vivo evidence; chronic-stress literature shows *reduced* GLT-1. **weakly_supported.**
- **E25 — ambient glutamate, minutes-scale kinetics + diffusional loss (E2; k_G, ζ).** *Challenge:* the ambient level is disputed ~100-fold (nM via NMDAR sensors, Herman & Jahr 2007 PMID 17804634, vs µM via microdialysis, Sun 2014 PMID 24768447); no source establishes minutes-scale relaxation or the diffusional-loss magnitude; system x_c⁻ (omitted) dominates nonsynaptic glutamate in NAc. **insufficient_evidence.** Do not map normalized glutamate onto µM values.

### Astrocytic calcium and purinergic signaling (E05–E15)

- **E05 — dopamine → astrocyte Ca²⁺ → ATP/adenosine → A1 depression in NAc (E3–E5; w_D, phi_Ca, K_CaD, rho_A).** Rests on a single lab's mouse work (Corkrum 2020 PMID 31954621), no independent replication retrieved; the Ca²⁺→release step is itself contested (E07). **weakly_supported.**
- **E06 — glutamate → astrocyte Ca²⁺ (mGluR), declining with age (E3; w_D, K_CaG).** mGluR5 dependence supported in *juvenile* mouse olfactory bulb (Mohammadpour 2026 PMID 42660969). *Challenge:* the age-decline is **developmental (P7–P26), not adult ageing**, and mGluR5 re-emerges in adult pathology (Cheli 2026 PMID 43033470). **weakly_supported** (mGluR); age-decline sub-claim `insufficient_evidence` for adult ageing.
- **E07 — astrocyte Ca²⁺ → ATP/gliotransmitter release is contested; rho_A = 0 default (E4; rho_A).** The model already encodes the dispute as an off switch, which the literature supports: NAc positive (Corkrum 2020) vs hippocampal nulls (Agulhon 2010 PMID 20203048; Fiacco 2007 PMID 17521573), with the IP3R2-KO nulls re-interpreted (Srinivasan 2015 PMID 25894291). **contested** (design is appropriate; keep rho_A a scenario switch).
- **E08 — neuronal activity releases ATP (E4; a_N).** Only a summary-level statement retrieved (Badimon 2020 PMID 32999463 attributes ATP to "neurons and astrocytes"); no quantitative striatal measurement. **weakly_supported.**
- **E09 — microglial P2Y12 sensing/chemotaxis, ADP-preferring (E4, algebra; K_12, s_M, eps_M).** Supported qualitatively (Haynes 2006 PMID 17115040). *Challenge:* baseline motility is **P2Y12-independent**, and P2Y12 falls on activation; no verified ATP/ADP potency ratio to set the constants. **weakly_supported.**
- **E10 — P2X7 low-affinity ATP receptor; inflammasome/IL-1β (E6, algebra; r7, K_12, k_X7).** *Direction only* (P2X7 higher threshold than P2Y12) weakly supported (Cui 2026 PMID 43054083; Cheli 2026 PMID 43033470; Bhattacharya 2016 PMID 27219534). **The normalized ratio r7 has no verified EC50/threshold value and is NOT an experimentally established affinity** (`insufficient_evidence` for the value). **weakly_supported** (direction).
- **E11 — microglia ATP → adenosine (CD39/CD73) → A1 negative feedback (E4, E5).** Demonstrated but concentrated in one paper (Badimon 2020 PMID 32999463), region-specific, no verified replication; competing adenosine sources exist. **weakly_supported.**
- **E12 — A1 inhibits glutamate release/excitability; tonically active (E2, algebra; eps_pre, eps_A1, K_A1).** A1 presynaptic inhibition supported (Corkrum 2020; Badimon 2020); "tonically active" only indirectly supported (Yahiro 2025 PMID 41224661). **weakly_supported.**
- **E13 — A2A on D2-type MSNs antagonises D2 (algebra; omega, eps_A2A, K_A2A).** A2A–D2 antagonism in striatopallidal MSNs well established in reviews (Prasad 2021 PMID 33572077). *Challenge:* A2A also acts in striatal astrocytes; exact cell-type distribution not verified from primary data. **weakly_supported.**
- **E14 — microglial A2A: process retraction, pro/anti-inflammatory (E6; gamma_A2A, K_A2A_m).** Retraction supported in inflammation-activated states (Orr 2009 PMID 19525944); inflammatory sign explicitly context-dependent (Cui 2026). Model default gamma_A2A = 0 matches the unresolved sign. **contested.**
- **E15 — adenosine cleared by transporters + adenosine kinase; linear (E5; k_Ad).** Clearance exists (Yahiro 2025 PMID 41224661). *Challenge:* ENT1 is **bidirectional** (release as well as uptake), so a one-way linear `k_Ad` is a simplification; no Michaelis–Menten data verified. **weakly_supported** (mechanism); linearity flagged.

### Dopamine, plasticity, cytokine–plasticity (E16–E19)

- **E16 — dopamine facilitates D1, suppresses D2 (algebra I1,I2; beta1, beta2).** Qualitative direction is textbook (Gerfen & Surmeier 2011 PMID 21469956). *Challenge:* membrane-state-dependent and bidirectional (Shen 2008 PMID 18687967); single static linear gains are a strong simplification. **weakly_supported.**
- **E17 — three-factor D1 plasticity rule (E9, algebra; kappa1, lambda1, K_P, eta1).** Mechanism family exists (Shen 2008; eligibility traces Brzosko 2015 PMID 26516682). *Challenge:* real rules are "inexplicably complex" and spike-timing dependent (Gurney 2015 PMID 25562526); a rate-based surrogate discards timing/calcium. **weakly_supported.**
- **E18 — D2 depression with dopamine; psi2 (potentiation without dopamine) contested (E10; lambda2, psi2).** The contested framing is honest; default psi2 = 0 is conservative; Shen 2008 shows per-cell-type unidirectional plasticity "is not the case." **contested.**
- **E19 — cytokines modulate plasticity, dose-dependent, sign-variable (E9, E10; iota_C).** Biphasic dose-dependence supported at review level (Rizzo 2018 PMID 29861718), justifying a signed `iota_C` (default 0). *Challenge:* a single scalar collapses cytokine identity/type/dose; evidence largely MS/EAE, not striatum. **weakly_supported** (sign variability); no striatal magnitude.

### Stress/recovery indices and framing (E20–E24, E26–E27)

- **E20 — latent "stress" S and "repair reserve" R (E11, E12).** Only a *conceptual* precedent exists (cellular stress response Kültz 2005 PMID 15709958; allostatic load McEwen 2006 PMID 17290796), which is organism-level, not a cellular scalar; latent indices with no measurable counterpart are structurally unidentifiable (Gutenkunst 2007 PMID 17922568). **insufficient_evidence** as a quantitative construct; acceptable only as an explicitly labeled abstraction. **S is not a biomarker.**
- **E21 — dopamine input as a filtered pulse train, generic (E1).** Declared modelling abstraction; no literature tests it; real dopamine is heterogeneous with ramps/reuptake kinetics. **insufficient_evidence** (inadequate literature retrieved).
- **E22 — "M_bias", one scalar for bipolar-disorder circuit bias (algebra u(t); M, mu_g, mu_c, c_cue).** The **`challenged` assessment applies specifically to the interpretation of `M_bias` as a single, static scalar representation of bipolar-disorder-related neural differences**, not to the existence of a tunable bias input as such. A meta-analysis found **no overall emotional-reactivity difference** in BD vs controls (Kovacs 2025 PMID 41428511), and supportive work stresses heterogeneity/symptom-dimension specificity (Nusslock 2025 PMID 40067956). That meta-analysis concerns **emotional reactivity, a behavioral/affective construct, not the specific ventral-striatal reward-cue gain mechanism that `M_bias` represents**; it does **not falsify all bipolar-related reward-circuit parameterizations** and does **not establish that the modeled mechanism is absent**. What it undercuts is the single-scalar, time-invariant, disease-labeled reading: one static number cannot encode mood-state dependence, heterogeneity, medication, or anticipation-vs-outcome reward phases. **`M_bias = 0` remains the mathematical reference setting**, and `M_bias` stays a hypothetical, exploratory input, not a universal or measured bipolar feature. **challenged** (single-static-scalar bipolar-disorder interpretation only).
- **E23 — OFC → ventral striatum; exogenous cortical input (algebra u(t); c_cue, mu_g).** Standard background, but no primary tracing source verified here; open-loop assumption should be stated. **insufficient_evidence** (inadequate literature retrieved).
- **E24 — sensing (P2Y12) vs reactive microglia as one antagonistic axis (algebra Mp; nu).** *Challenge:* polarization terms argued unsupported (Ransohoff 2016 PMID 27459405); many context/region/age states (Hammond 2019 PMID 30471926; Grabert 2016 PMID 26780511). A single bipolar axis is a strong reduction. **contested.**
### Coverage gap: cytokine production/clearance (equation E7)

**Equation E7** (`dCy/dt = q_M·Mr − k_C·Cy`; parameters `q_M`, `k_C`, `K_c`) has **no dedicated evidence-registry entry**; the registry's E07 row concerns nucleotide release (equation E4), not cytokine kinetics. This is a gap in the original registry, flagged here rather than papered over. Mechanistically, reactive microglia producing cytokines (a source term `q_M·Mr`) and first-order cytokine clearance (`k_C`) are standard qualitative assumptions, but no source in this search validates the linear production/clearance form or any value of `q_M`, `k_C`, or the saturation constant `K_c`; the cytokine's downstream roles are assessed under E03 (cytokine→uptake, **contested**) and E19 (cytokine→plasticity, **weakly_supported**). **Assessment: insufficient_evidence** for the E7 kinetic form and parameters; a dedicated registry entry should be added in a future revision. This matters for the persistent state, because the cytokine→reactivity loop contributes to the second attractor (Section 1.2).

- **E26 — transcriptomic datasets don't establish causation/temporal exposure.** A methodological limitation statement; general knowledge supports it; no dedicated methods review verified here. **no_change** (keep as a scope limitation, not an evidence-backed result).
- **E27 — complement-dependent microglial synapse elimination: developmental; adult striatal relevance a hypothesis; excluded from v1.** Established in development (Schafer 2012 PMID 22632727) and disease (Hong 2016 PMID 27033548; Sekar 2016 PMID 26814963); adult striatal relevance not established, and in NAc microglia instead *promote* developmental synapse formation (Gongwer 2026 PMID 42934239). Exclusion from v1 defensible as scope. **insufficient_evidence** (adult striatal relevance).

---

## 3. Cross-cutting challenges to the model

1. **Lumping hides heterogeneity.** Single scalars collapse transporter subtypes (E01, E03), drug classes (E02), cytokine identities/types (E19), microglial states (E24), and A2A cell types (E13). Several "contested" verdicts arise because the collapsed sign is not stable across the collapsed cases.
2. **Mechanism-existence ≠ equation validity.** No retrieved source validates any equation form, parameter value, or predicted system-level behavior. Every `parameter_value_status` remains `exploratory`.
3. **Region/species/preparation gaps.** Most evidence is rodent, in-vitro or slice, and frequently hippocampal rather than striatal/NAc; human in-situ data are largely absent.
4. **Direction/sign is often unsettled** precisely where the model fixes it (E03 cytokine→uptake, E14 microglial A2A, E19 cytokine→plasticity). The contested switches already in the model (`rho_A`, `psi2`, default-0 `gamma_A2A`, `iota_C`) are the right template; this review identifies more terms that deserve the same treatment.
5. **The disease framing (E22) is the weakest external claim** and is the one directly challenged by retrieved evidence.

---

## 4. Evidence-status changes and the (empty) upgrade-candidate list

**Downward/limiting changes applied** (new `literature_assessment` column; no original cell altered; all 27 remain `recalled_unverified` / `exploratory`):

| Assessment | Entries |
|---|---|
| `challenged` | E22 |
| `contested` | E02, E03, E07, E14, E18, E24 |
| `insufficient_evidence` | E20, E21, E23, E25, E27 (plus sub-claims: E06 age-decline, E10 r7 value, E12 tonic-A1, E19 striatal magnitude) |
| `weakly_supported` | E01, E04, E05, E06, E08, E09, E10, E11, E12, E13, E15, E16, E17, E19 |
| `no_change` | E26 |

**Upgrade candidates (toward "supported"): none.** No entry is recommended for upgrade. Mechanism-existence evidence is strongest for E01, E09, E13, and E17, but in each case the equation form and parameter values remain unvalidated, so none qualifies. Any future upgrade requires separate user review and must cite evidence for the specific mathematical representation, not just the mechanism.

---

## 5. Claims with inadequate literature located

Flagged so they are not over-claimed; treat as `insufficient_evidence` until a primary source is verified:
- **E10 `r7`** — no verified P2X7/P2Y12 EC50 or threshold-ratio value.
- **E21** — dopamine-input abstraction; no test located.
- **E23** — OFC→ventral-striatum anatomy; no primary tracing source verified.
- **E26** — postmortem-transcriptomics limitation; no dedicated methods review verified.
- **Sub-claims:** E12 "tonically active" A1 (indirect only); E15 linearity and astrocytic-ADK attribution (not verified); E08 neuronal ATP co-release in striatum (summary-level only).
- **Single-source dependence:** E05 (Corkrum 2020) and E11 (Badimon 2020) each rest largely on one primary paper in the verified set.

---

## 6. Future-model recommendations (not implemented)

- Allow signed/biphasic terms where the literature shows sign instability (`k_UC` E03; `iota_C` already signed E19).
- Restrict E02 to cocaine/NAc/long-access with access and withdrawal time as conditions; do not label it a generic "stimulant" effect.
- Add a homeostatic/resolution arm and re-test the persistent state (Section 1.4).
- Split `M_bias` into independent drive and cue-gain parameters and drop the disease label; present it as a generic bias knob (E22).
- Treat `rho_A` strictly as a scenario switch; report rho_A = 0 and rho_A > 0 side by side (E07).
- Keep `S`/`R` explicitly labeled as abstract indices; if developed, define them operationally against measurable composites and test structural identifiability (E20).
- Report the bistable fraction of parameter space and predicted hysteresis/critical-slowing signatures (Section 1.4).

---

*This review changes no equation, default, parameter value, experiment record, or transcriptomic output. It adds documentation and lowers (never raises) evidence confidence. See `docs/literature_sources.md` for verified citations and `evidence/registry.csv` for the per-entry assessment fields.*

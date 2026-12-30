# ADHD: quantitative evidence and parameter mapping

Research only. Sources verified this stage (see `source_verification_log.md`). **No ADHD parameter reaches class A, B, C, or D — all 17 are E.** A genuine targeted search confirms the prior all-E result.

## Verified sources

| Source | DOI | Verification | Key content |
|---|---|---|---|
| Fusar-Poli 2012, Am J Psychiatry | 10.1176/appi.ajp.2011.11060940 | verified_abstract (PMID 22294258) | Striatal DAT meta-analysis (ADHD 169 vs 173): DAT density ~14% higher in ADHD; large significant heterogeneity; medication-naive lower, previously-medicated higher |
| Volkow 2009, JAMA | 10.1001/jama.2009.1308 | verified_abstract (PMID 19738093) | PET, 53 non-medicated adults vs 44 controls: DAT and D2/D3 binding lower in ADHD; abstract truncated before effect sizes |
| Itagaki 2024, PCN Reports | 10.1002/pcn5.177 | verified_abstract (PMID 38868484) | I-123 β-CIT SPECT, 20 drug-naive adults vs 20 controls: DAT availability lower in bilateral nucleus accumbens; no numeric effect size in abstract |
| MacDonald 2024, Front Psychiatry (review) | 10.3389/fpsyt.2024.1492126 | verified_abstract (PMID 39619336) | "Evidence for the involvement of dopamine but limited evidence for a hypo-dopaminergic state per se" |
| Bouyssi-Kobar 2026, Transl Psychiatry | 10.1038/s41398-026-03898-7 | verified_fulltext_partial | Medial-prefrontal glutamate MRS (161 participants): glutamate rose with age in persistent ADHD, fell in others; stimulants withheld 24h; baseline stimulant use 64%/30% |
| Chen 2026, Eur Child Adolesc Psychiatry | 10.1007/s00787-026-03068-6 | verified_abstract | Cytokine network meta-analysis (ADHD 990 vs 5037): TNF-α, IL-2, MCP-1 **lower** in ADHD; no difference for IL-4/IL-7/IL-12/IL-1α/MIP-1β/eotaxin/GM-CSF |
| Cleary 2026, Dev Neurosci (POND) | 10.1159/dne/aclag006 | verified_abstract | Plasma fractalkine/IL-6/TNF-α lower in ADHD than typically developing |
| Altunkılıç 2026, Eur J Pediatr | 10.1007/s00431-026-07627-6 | verified_abstract | 42 medication-naive children, uncontrolled: serum IL-6 and S100B fell on methylphenidate |
| Jia 2025, Purinergic Signalling (review) | 10.1007/s11302-024-10059-2 | verified_abstract | Narrative review of adenosine-receptor function and dopamine interaction; no quantitative rate |

## Per-mechanism findings

- **Glutamate (V_G, K_G):** no transporter/uptake/clearance measurement. Only MRS concentration (Bouyssi-Kobar) — not a rate, stimulant-confounded, pool-ambiguous; G0≡1 makes resting level uninformative. **E.**
- **Astrocyte/calcium:** no quantitative ADHD calcium kinetics; S100B is a peripheral level; observational anyway. **E.**
- **Adenosine/purinergic:** only a narrative review (Jia); receptor/gene associations are not production/clearance rates. **E.**
- **Microglia/cytokines (s_M, k_X7, k_Cy, k_off):** no TSPO/microglia PET study found. Peripheral cytokines are *lower* in ADHD (Chen, Cleary) and medication-confounded (Altunkılıç) — a blood level, not a brain rate or gain; q_M/k_C frozen; k_Cy/k_off confounded. **E.**
- **Dopamine/reward:** the best-established ADHD biology (striatal/accumbens DAT; Fusar-Poli, Volkow, Itagaki) — but direction is stimulant-exposure dependent and DAT density is a transporter count, not a signaling gain. Crucially, **it maps to no adjustable NeuroAdapt parameter** (dopamine coupling frozen). **E (M_bias).**
- **Plasticity (eta1, kappa1, eta2, lambda2):** no plasticity-rate measurement; eta2/lambda2 degenerate. **E.**

## ADHD classification (all 17 parameters)

Every parameter is **E**. Three structural reasons recur:
1. the best ADHD quantity (DAT) maps to no adjustable parameter and its direction flips with stimulant history;
2. the glutamate and cytokine data are concentrations (MRS/blood), not rates/gains, and are stimulant-confounded;
3. for astrocyte, calcium, adenosine, microglia, and plasticity, no quantitative ADHD primary study was found.

## Bottom line

No defensible numerical change for ADHD on any parameter — the prior all-E result stands after a real search. **Keep ADHD identical to the Reference on all 17 parameters.**

Limits: Fusar-Poli and Chen are paywalled (abstracts only); Volkow's abstract was truncated; animal-model ADHD studies (e.g. SHR rats) were not searched because animal values would not convert to human parameters.

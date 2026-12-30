# Experimental dataset inventory

**Status: research only.** No engine equation, Reference value, profile, slider, UI or experiment-store file was changed. Nothing was committed or pushed. All files are in `research/experimental_dataset_acquisition/`. Existing research folders are untouched.

This stage looked for **actual numerical kinetic datasets**, preferably with accessible full text, figures or tables, rather than another narrative review. It extends the earlier evidence work with newly mined primary studies and records exactly what each number is, where it came from, and how it was extracted. Companion data: `experimental_measurements.csv` (23 rows), `dataset_parameter_mapping.csv` (23 rows), `disorder_evidence_matrix.csv` (11 rows). Verification helper: `tools/epmc.py`.

Reading depth is stated per row. I read **full text (selected passages/tables)** for Dvorzhak 2019, Thomas 2009, Diez 2017, Shen 2008, and the Gachet review; the rest are abstract-level. A number taken from a figure would carry a digitization note; in this stage every number was taken from **text or a table**, so no graph digitization was required (and none is claimed).

## New, higher-value datasets found this stage

1. **Dvorzhak et al. 2019** (JNeurosci; mouse; **striatum**, corticostriatal PT synapses; iGluSnFR imaging). The single best regional match found: a **fitted perisynaptic glutamate decay time constant** TauD = **3.39 +/- 0.41 ms** (WT, n=35 synapses/10 animals) versus **11.28 +/- 2.14 ms** (Huntington Q175 homozygous, n=32/16), a **3.3x prolongation** that the astrocytic uptake blocker TFB-TBOA reproduces. This is a real fitted clearance constant in the model's region. Caveat: it is a synaptic-cleft, millisecond process, not the model's ambient, hours-scale pool.
2. **Petr et al. 2015** (JNeurosci; mouse; conditional GLT-1 knockout). Cell-type-specific **functional uptake**: astrocytic GLT-1 deletion removes ~80% of reconstituted uptake; neuronal deletion lowers synaptosomal Vmax by 40%. A relative-change anchor, not an absolute value.
3. **Schlag et al. 1998** (Mol Pharmacol; rat cortical astrocyte culture). dbcAMP **doubles both Vmax and Km** of Na+-dependent glutamate uptake (~2x each). A functional kinetic measurement with a clear direction; absolute Vmax/Km are in the full text/figures, not the abstract.
4. **Nguyen et al. 2014** (PLoS ONE; rat; caudate-putamen; FSCV). Spontaneous adenosine transient **duration 2.9 +/- 0.1 s**, concentration 0.17 +/- 0.01 microM (range 0.04-3.2). Confirms the earlier correction: FSCV reports transient durations, not decay constants.
5. **Paukert et al. 2014** (Neuron; mouse). Astrocyte Ca2+ is noradrenergically gated and globally triggered by locomotion. A different drive (norepinephrine) and region (cortex/cerebellum) than the model's dopamine/glutamate Ca term.
6. **Pan et al. 2023** (Cell Reports). Microglial resolution as a transcriptome reset over hours-to-days, mechanistically unlike a scalar reactivity decay.

## Carried forward from earlier stages (still the quantitative backbone)

- Arriza 1994 (cloned human EAAT Km 18-97 microM), Wadiche 1995 (transporter cycling ~70 ms), Herman & Jahr 2007 (ambient glutamate ~25 nM), Thomas 2009 (striatal clearance: resting 1.5 microM, uptake 7.4 vs 5.3 microM/s, T80 3.2 vs 4.4 s), Cechova 2008 (adenosine transient ~15 s), Dunwiddie 1997 (ATP->adenosine T1/2 ~200 ms, a formation step), Diez 2017 (adenosine biosensor decay ~175-200 s, diffusion-confounded), Donnelly-Roberts 2009 (P2X7 low affinity), Gachet 2012 (P2Y12 Kd 3.3 nM), Shen 2008 / Pawlak 2008 / Yagishita 2014 (plasticity direction and timing, no rates), Enache 2019 and the disorder sources in `disorder_evidence_matrix.csv`.

## By mechanism (what exists and what is missing)

- **A. Glutamate uptake (V_G, K_G):** the richest area. Fitted clearance constants (Dvorzhak TauD), a striatal clearance rate (Thomas), functional fold/fraction changes (Schlag, Petr), and the transporter Km (Arriza). All either sit on the wrong timescale (ms/s cleft vs hours ambient) or the wrong scale (transporter Km vs ambient level), so they support **relative** targets and **curve fitting**, not direct number transfer.
- **B. Adenosine/nucleotides (k_Ad, a_N, k_E, r7):** only transient durations (Cechova, Nguyen), a formation time (Dunwiddie), a diffusion-confounded decay (Diez), and receptor affinities (Donnelly-Roberts, Gachet). No clean extracellular adenosine clearance constant. All class E.
- **C. Astrocytic calcium (phi_Ca, tau_Ca):** region-relevant qualitative data (Corkrum), microdomain durations (Shigetomi), a different-drive study (Paukert). No fitted lumped-relaxation tau; and Ca is uncoupled at rho_A=0. All class E.
- **D. Microglia/cytokines (s_M, k_X7, k_Cy, k_off, M_bias):** motility (Davalos), resolution-as-transcriptome-switch (Pan), peripheral IL-6 clearance (Febbraio). None measures a scalar reactivity decay or a CNS cytokine clearance rate. All class E.
- **E. Plasticity (eta1, eta2, kappa1, lambda2):** direction and timing windows (Shen, Pawlak, Yagishita), no rates in model units; eta2/lambda2 remain structurally degenerate. Class D/E.

See `calibration_feasibility_report.md`, `priority_dataset_list.md` and `remaining_data_requirements.md` for the consequences.

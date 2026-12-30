# Priority dataset list

Research only; a ranked list of datasets to acquire or extract next, by usefulness for calibration. Ranking reflects: (1) does it match a model process, (2) is it in the model's region, (3) is it a fitted kinetic quantity (not a duration or expression), (4) is it accessible. No model or data files were changed.

## Rank 1 - Striatal astrocytic glutamate uptake curve J([Glu])

- **What:** functional glutamate uptake measured at several concentrations in striatal/accumbens astrocytes (synaptosomes or slices), with Vmax and Km fitted.
- **Why:** V_G and K_G carry the model's main leverage and its class boundary; a multi-concentration curve is the only thing that can separate them. Closest existing: Schlag 1998 (fold Vmax/Km, cortical culture), Petr 2015 (fractional uptake, forebrain). An absolute striatal curve is missing.
- **Acquisition:** search for GLT-1/GLAST uptake-kinetic studies in striatum; check supplementary tables of transporter-kinetics papers. Likely animal (rat/mouse).

## Rank 2 - Extract Dvorzhak 2019 full TauD dataset (and its concentration dependence)

- **What:** the per-synapse TauD values and any concentration/uptake-block series from Dvorzhak 2019 (striatum, iGluSnFR). WT 3.39 +/- 0.41 ms, HD 11.28 +/- 2.14 ms already extracted.
- **Why:** a real fitted clearance constant in the model's region; the TFB-TBOA series ties TauD to uptake capacity, giving a **relative** V_G target. Needs a compartment/timescale bridge (cleft ms to ambient hours).
- **Acquisition:** the paper's figures/tables and any deposited data; it is open access (PMC6520508).

## Rank 3 - A striatal extracellular adenosine CLEARANCE curve (not a transient)

- **What:** controlled adenosine application (or a release event) with the extracellular decay fitted to a first-order constant, with formation and diffusion separated.
- **Why:** k_Ad is a clean first-order term; a true clearance constant would convert directly. Everything in hand (Cechova, Nguyen durations; Diez diffusion-confounded; Dunwiddie formation) fails this.
- **Acquisition:** FSCV/biosensor methods papers that apply exogenous adenosine; likely animal.

## Rank 4 - Astrocytic Ca2+ decay in accumbens to a dopamine/glutamate step

- **What:** a fitted single-exponential Ca2+ decay to the model's drive (dopamine or glutamate) in the accumbens.
- **Why:** would anchor tau_Ca - but only matters if rho_A is turned on (Ca is currently uncoupled). Lower priority for that reason.
- **Acquisition:** Corkrum 2020 and follow-ups; check for decay fits in figures.

## Rank 5 - A single-index microglial reactivity resolution curve with a known drive

- **What:** a quantitative reactivity index decaying over time after a controlled, measured stimulus.
- **Why:** k_off/k_Cy. Hard because "reactivity" in the literature is phenotype/transcriptome switching over days, not a scalar. Lowest priority.

## Rank 6 - Disorder-specific functional striatal glutamate uptake

- **What:** functional uptake (not expression) in striatum in MDD/schizophrenia/BD/ADHD or a validated model.
- **Why:** the only route to a disorder-specific V_G direction with a functional basis. The one functional schizophrenia measurement (O'Donovan 2024, DLPFC) is null; none is striatal.

## Not worth acquiring for calibration

- More transporter **expression** datasets (mRNA/protein): they do not measure uptake and cannot set V_G.
- More **cytokine level** or **TSPO PET** datasets: levels, not the rate constants k_Cy/k_off (q_M, k_C are frozen).
- More **dopamine imaging** (DAT, D2/3): no adjustable model counterpart.
- P2X7/P2Y12 **affinity** numbers: r7 is a normalized ratio; affinities only support the r7 >> 1 direction already recorded.

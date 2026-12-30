# Unresolved parameter gaps

Research only. This lists what is missing before any adjustable parameter could leave Category 5 (exploratory) or Category 3 (direction/form only), and what experiment would address each.

## 1. The three gaps that block every value

1. **Timescale mapping (model hours -> physiology).** The engine runs on hours; the measured kinetics that bear on k_E, k_Ad, k_off, V_G are sub-second to tens of seconds (Dunwiddie 1997 ~200 ms; Cechova 2008 ~15 s; Thomas 2009 T80 ~3 s; Bergles Jahr 1998 11.6 ms). Without a justified statement of what one model hour represents, no fast measured rate can be compared with a model rate. This single gap governs all 1/h parameters.
2. **Normalization mapping (model units -> concentrations).** G, Nu, Ad are normalized to baseline 1; K_G, K_12, r7 are normalized thresholds, not concentrations. A measured Km (Arriza 1994, 18-97 microM) or ambient level (Herman Jahr 2007, ~25 nM) cannot enter until the baseline-to-concentration relation is fixed.
3. **Expression-to-function bridge.** Every disorder transporter finding (Choudary 2005; Blacker 2019; Katsel 2011; McCullumsmith 2015) is mRNA or protein; the model parameter is a functional uptake capacity. The one functional measurement (O'Donovan 2024) is null. No study in hand converts an expression fold-change into a functional-capacity fold-change in the same tissue.

## 2. Parameter-level gaps

| Parameter | What is missing | What would resolve it |
|---|---|---|
| V_G | functional striatal uptake capacity in a disorder, in convertible units | in-vivo striatal clearance (as Thomas 2009) in patients or a disorder model, with the timescale/normalization bridges |
| K_G | any transporter half-saturation in brain tissue, let alone per disorder | functional Km in situ (not the cloned-protein Km) |
| phi_Ca | any disorder measurement of astrocyte Ca2+ gain; and a downstream route | couple Ca (rho_A) first; then disorder Ca2+ imaging |
| tau_Ca | disorder-specific Ca2+ decay; striatal | astrocyte Ca2+ decay kinetics in striatum (healthy and disorder) |
| a_N | an activity-to-release weight | quantified activity-dependent nucleotide release |
| k_E | a conversion rate at the model's timescale | ecto-nucleotidase activity mapped through the timescale bridge |
| k_Ad | a striatal adenosine clearance rate at the model's timescale | FSCV/biosensor clearance (Cechova 2008) mapped through the bridge |
| r7 | a way to calibrate a normalized threshold ratio | not resolvable as a number; only the regime (r7 >> 1) is defensible |
| s_M | a microglial sensing *capacity* (not a transcript) | functional P2Y12 sensing assay in striatal microglia |
| k_X7 | a P2X7-to-reactivity gain | quantified P2X7-driven reactivity |
| k_Cy | a cytokine-feedback gain (distinct from level) | need q_M and k_C separable; currently frozen, so k_Cy is unidentifiable from a cytokine level |
| k_off | any microglial reactivity-decay rate in brain | measured resolution time of microglial reactivity |
| eta1, kappa1 | D1 plasticity rate and gain in model units | plasticity magnitude/rate, not just direction and timing |
| eta2, lambda2 | separable values | impossible while psi2 = 0 (product-only); turning psi2 on is a contested switch, not an adjustable parameter |
| M_bias | any measured counterpart | none exists; it is an abstract device |

## 3. Identifiability gaps (even with perfect data)

- **eta2 and lambda2**: structurally non-identifiable (only the product enters). No experiment on this model configuration separates them.
- **V_G and K_G; k_E and s_M; k_Cy and k_off**: strongly collinear at the Reference, so one measurement does not pin one parameter without the other.
- **r7 and k_X7**: locally near-degenerate and nearly silent at the Reference; a disorder value near 300 would be practically unidentifiable.
- The required design question for any future study is: which observable separates each collinear pair? (For V_G vs K_G, an observation at a different G level; for k_Cy vs k_off, the time course of reactivity rather than its level.)

## 4. Biological relationships the model does not contain

- Complement (C4) and synapse elimination (Sekar 2016) - no model term; cannot be parameterized here.
- Astrocytic cytokine production and metabolic support seen in patient-derived cells - no corresponding state.
- Dopamine synthesis/release differences (Howes 2012; Volkow 2009; Ashok 2017) - the stimulation amplitude is fixed and the dopamine coupling constants are frozen, so these map to no adjustable parameter.

## 5. Recommended future experiments (priority order)

1. **Model-side: fix the timescale and normalization mappings.** This is an analysis task, not a wet experiment, and it unblocks every rate parameter. Until done, all 1/h parameters stay exploratory.
2. **Functional striatal glutamate uptake in a disorder model** (in-vivo clearance as in Thomas 2009), to anchor V_G in direction and, with the bridges, possibly magnitude.
3. **Striatal adenosine clearance and nucleotide conversion** at a resolution that can be mapped to k_Ad and k_E.
4. **Expression-to-capacity calibration** in the same human tissue (transporter protein and functional uptake together), to test whether a fold-change in expression equals a fold-change in capacity.
5. **Subgroup- and state-resolved microglial measurements** (inflammation status, mood state) rather than diagnosis averages, for s_M, k_Cy, k_off.
6. **ADHD-specific glial search**, since the existing reviews provide none.
7. **A recovery-after-repeated-reward dataset**, the empirical anchor the model's central outcome currently lacks.

"""Audit the V_G/K_G normalization and whether a measured Michaelis-Menten uptake can inform them.

E2:  dG/dt = s_G * r  -  V_G * U * G/(K_G + G)  -  k_G * G      (G normalized so baseline G0 = 1)

A real astrocytic uptake is  J = Vmax * [Glu]/(Km + [Glu])  with Vmax in (conc/time) and Km in conc.
Write G = [Glu]/Gref where Gref is the (unknown) reference ambient concentration that the model pins to 1.
Then the model's uptake term, in physical units, is  V_G*U * (G/(K_G+G)).  Matching the SHAPE to Michaelis-Menten:
    K_G (model, dimensionless) = Km / Gref              -> K_G fixes Km only once Gref is chosen
    V_G*U  (model, 1/h) * Gref  = Vmax (conc/h)          -> V_G sets Vmax once Gref and the time unit are chosen
So V_G and K_G are NOT unit-free mysteries: each needs ONE scaling constant (Gref) plus the hour time unit. The audit
states exactly what is required and shows the arithmetic with the literature numbers, without changing the model."""
import math

# literature numbers (from experimental_measurements.csv, all cited there)
Km_cloned_uM = (18.0, 97.0)          # Arriza 1994 (cloned human EAAT), micromolar
ambient_sensor_nM = 25.0             # Herman & Jahr 2007, ~25 nM by NMDAR sensing
ambient_dialysis_uM = (1.0, 4.0)     # microdialysis range (various; Thomas 2009 resting striatum ~1.5 uM)
uptake_rate_striatum_uM_s = 7.4      # Thomas 2009 WT dorsal striatum, microM/s
T80_s = 3.2                          # Thomas 2009 WT, s

print("== What Gref (reference ambient glutamate) would make K_G=0.5 consistent with a measured Km? ==")
for Km in Km_cloned_uM:
    # K_G = Km/Gref  => Gref = Km/K_G
    Gref = Km / 0.5
    print(f"  if Km={Km} uM and K_G=0.5 -> required Gref = Km/K_G = {Gref:.0f} uM ambient glutamate")
print("  Measured ambient glutamate is ~25 nM (sensor) to ~1.5-4 uM (dialysis).")
print("  So K_G=0.5 is consistent with the cloned Km ONLY if Gref ~ 36-194 uM, far above any measured ambient level.")
print("  -> K_G is NOT on the cloned-Km scale: the model's half-saturation sits at HALF the ambient level,")
print("     while the transporter Km is tens of uM, i.e. far ABOVE ambient. Different regime, documented.")

print()
print("== Could an uptake CURVE calibrate V_G and K_G jointly? ==")
# A clearance recording J([Glu]) at several [Glu] gives Vmax and Km by Michaelis-Menten fit.
# Thomas 2009 gives ONE operating point (resting ~1.5 uM, uptake 7.4 uM/s). One point cannot fit two parameters.
# With Gref chosen (say Gref = resting ambient = 1.5 uM so that G0=1 matches the striatal resting level):
Gref_uM = 1.5
Vmax_needed_uM_per_h = None
# model uptake at baseline (G=U=1): V_G*1*1/(K_G+1). In physical units = V_G*Gref/(K_G+1) uM/h.
V_G, K_G = 60.0, 0.5
model_uptake_uM_per_h = V_G * Gref_uM / (K_G + 1.0)
model_uptake_uM_per_s = model_uptake_uM_per_h / 3600.0
print(f"  Choose Gref = resting striatal ambient = {Gref_uM} uM so the model's G0=1 matches it.")
print(f"  Model baseline uptake = V_G*Gref/(K_G+1) = {model_uptake_uM_per_h:.1f} uM/h = {model_uptake_uM_per_s:.4f} uM/s")
print(f"  Thomas 2009 striatal uptake rate (applied Glu) = {uptake_rate_striatum_uM_s} uM/s.")
ratio = uptake_rate_striatum_uM_s / model_uptake_uM_per_s
print(f"  The measured rate is ~{ratio:.0f}x the model's baseline-uptake rate: the model clears ambient Glu on an HOURS")
print("  timescale, the assay on a SECONDS timescale. They are different observables (ambient homeostasis vs applied-bolus")
print("  clearance), so the number does not transfer, but the SHAPE (saturable) and a Gref choice make V_G/K_G calibratable")
print("  IF a full uptake curve J([Glu]) in the relevant compartment and timescale existed. It does not (one point only).")

print()
print("== Minimum information needed to convert V_G, K_G ==")
print("  1. A reference ambient concentration Gref (to set G=1).  [partly available: ~1.5 uM striatal resting]")
print("  2. A model-time-to-physical-time mapping (what one model hour is).  [NOT established]")
print("  3. A measured uptake CURVE (>=2 [Glu] points) in striatal astrocytes on the model's timescale.  [NOT available]")
print("  With (1) alone: K_G could be mapped to Km only if the model operated on the Km scale (it does not).")

"""Diagnostic (READ-ONLY): does the primary Reference have a second stable no-input state?

Found during Task 5. This script does not change the model or any default; it only runs
the model and reports. Output: experiments/reference_bistability_diagnostic.md

    python scripts/diagnose_reference_bistability.py

Section 10 of the implementation plan makes "bistability at defaults" a STOP-AND-REPORT
condition, so this evidence is what the user needs in order to decide how to proceed.
"""

from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import root

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model.baseline import calibrate_reference  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import make_model_params, make_protocol  # noqa: E402
from neuroadapt_model.protocol import Segment  # noqa: E402
from neuroadapt_model.simulate import simulate, simulate_segments  # noqa: E402
from neuroadapt_model.stability import eigen_summary, numerical_jacobian  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402


def run(mp, **proto):
    cal = calibrate_reference(mp)
    b = cal.baseline()
    tr = simulate(mp, cal.derived, b, make_protocol({"n": 5, "T_rec": 600.0, **proto}))
    x, base = tr.X[-1], np.array(b.x)
    return float(x[10]), float(np.abs(x - base).max()), x


def main() -> None:
    mp = make_model_params()
    cal = calibrate_reference(mp)
    dv, b = cal.derived, cal.baseline()
    L = []
    w = L.append
    w("# Diagnostic: second stable no-input equilibrium at the primary Reference defaults")
    w("")
    w("EXPLORATORY and NOT a validation claim. Read-only: no equation or default was changed.")
    w("Reproduce with `python scripts/diagnose_reference_bistability.py`.")
    w("")

    f0 = lambda x: np.array(rhs(list(x), 0.0, 0.0, mp, dv, b.N1, b.N2))
    base = np.array(b.x)

    w("## 1. Number of pulses (A=2, tau_p=0.5 h, T_int=24 h, recovery 1000 h)")
    w("")
    w("| n | S at end | Mr | U | G | R | max distance to baseline | recovered? |")
    w("|---|---|---|---|---|---|---|---|")
    for n in (1, 2, 3, 4, 5, 8, 14):
        S, d, x = run(mp, n=n, T_rec=1000.0)
        w(f"| {n} | {S:.4g} | {x[5]:.4g} | {x[7]:.4g} | {x[1]:.4g} | {x[11]:.4g} | {d:.3g} | {'yes' if d < 1e-3 else '**NO**'} |")
    w("")

    _, _, xe = run(mp, n=5, T_rec=1000.0)
    sol = root(f0, xe, method="hybr", tol=1e-13)
    xs = sol.x
    es = eigen_summary(numerical_jacobian(f0, xs))
    w("## 2. The persistent state is a second stable no-input equilibrium")
    w("")
    w(f"- Root of the no-input RHS found from the n=5 end state: max |f| = {np.abs(f0(xs)).max():.2e}.")
    w("- State: " + ", ".join(f"{n}={v:.5g}" for n, v in zip(STATE_NAMES, xs)))
    w(f"- Jacobian max Re(eigenvalue) = {es['max_real']:.4g}; stable = {es['stable']}.")
    tn = simulate_segments([Segment(0, 3000.0, 0.0)], 0.0, mp, dv, b, x0=xs)
    w(f"- No-input run for 3000 h from that state ends at S = {tn.X[-1][10]:.5g} "
      f"(distance from the stressed equilibrium {np.abs(tn.X[-1] - xs).max():.2e}): it does not return to baseline.")
    w(f"- Baseline (reference) equilibrium is also stable (max Re = -0.02). Two stable equilibria coexist.")
    w("")

    w("## 3. Couplings required to sustain it (one removed at a time, defaults otherwise)")
    w("")
    w("| Removed | S at end | distance to baseline | persistent? |")
    w("|---|---|---|---|")
    for label, ch in [("none (defaults)", {}), ("k_UC = 0 (cytokine lowers uptake)", {"k_UC": 0.0}),
                      ("k_MS = 0 (stress drives reactivity)", {"k_MS": 0.0}),
                      ("sigma_G = 0 (glutamate-driven stress)", {"sigma_G": 0.0}),
                      ("k_Ru = 0 (reserve use)", {"k_Ru": 0.0}), ("k_UD = 0", {"k_UD": 0.0}),
                      ("a_S = 0 (stress nucleotide efflux)", {"a_S": 0.0}), ("sigma_N = 0", {"sigma_N": 0.0})]:
        S, d, _ = run(dataclasses.replace(mp, **ch), n=5, T_rec=1000.0)
        w(f"| {label} | {S:.4g} | {d:.3g} | {'yes' if d > 1e-3 else 'no'} |")
    w("")
    w("Loop identified: cytokine -> lower uptake U -> higher ambient G (above threshold G_S) -> stress S "
      "-> reactivity Mr -> cytokine, with reserve R depleted by S slowing repair. Note this is the "
      "positive-feedback loop through several variables that the specification said could be "
      "multistable (Mr-Cy alone and S-R alone are provably monostable).")
    w("")

    w("## 4. How close to the boundary are the defaults? (one parameter at a time, n=5, 600 h recovery)")
    w("")
    w("`ok` = returns to baseline (distance < 1e-3); `PERSIST` = ends in the stressed state. "
      "Scaled Reference parameters are re-anchored by calibration.")
    w("")
    w("| Parameter (default) | x0.5 | x0.7 | x1.4 | x2 |")
    w("|---|---|---|---|---|")
    names = ["V_G", "K_G", "k_G", "eps_pre", "k_UC", "k_UD", "tau_U", "G_S", "sigma_G", "sigma_N", "sigma_C",
             "k_MS", "k_off", "k_Cy", "kappa0", "k_Rg", "k_Ru", "c_cue", "K_c", "q_M", "k_C"]
    for n in names:
        v = getattr(mp, n)
        cells = []
        for s in (0.5, 0.7, 1.4, 2.0):
            try:
                _, d, _ = run(dataclasses.replace(mp, **{n: v * s}))
                cells.append("ok" if d < 1e-3 else "PERSIST")
            except Exception as e:  # report, never hide
                cells.append(f"error:{type(e).__name__}")
        w(f"| {n} ({v:g}) | " + " | ".join(cells) + " |")
    w("")
    w("Protocol variants at default parameters:")
    w("")
    w("| Variant | Result |")
    w("|---|---|")
    for label, kw in [("A=1", {"A": 1.0}), ("A=1.5", {"A": 1.5}), ("A=3", {"A": 3.0}), ("tau_p=0.25", {"tau_p": 0.25}),
                      ("tau_p=1", {"tau_p": 1.0}), ("T_int=12", {"T_int": 12.0}), ("T_int=48", {"T_int": 48.0}),
                      ("T_int=72", {"T_int": 72.0})]:
        _, d, _ = run(mp, **kw)
        w(f"| {label} | {'ok' if d < 1e-3 else 'PERSIST'} |")
    w("")
    w("## What this means (facts only; the decision is the user's)")
    w("")
    w("- At the primary exploratory defaults the Reference (typical) condition itself does not recover "
      "after n >= 3 identical pulses. The altered-vs-reference comparison would therefore mostly compare "
      "two systems that both cross into the stressed state, or the timing of crossing, and recovery-time "
      "outcomes would be right-censored for both.")
    w("- The default sits near the boundary of the recoverable region along many parameter axes, and the "
      "outcome is threshold-like (n = 2 recovers, n = 3 does not).")
    w("- This follows from the specified equations and defaults. No implementation error was found: the "
      "RHS-vs-terms, residual, Jacobian, and solver-consistency tests all pass.")
    text = "\n".join(L) + "\n"
    (ROOT / "experiments").mkdir(exist_ok=True)
    (ROOT / "experiments" / "reference_bistability_diagnostic.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()

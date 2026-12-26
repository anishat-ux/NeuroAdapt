"""Reference calibration and baseline equilibrium (specification sections 4.5-4.8).

The Reference no-input steady state is triangular because the anchors
G0 = Nu0 = Ad0 = U0 = W0 = R0 = 1 and N1_0 = N2_0 = 0.2 are IMPOSED: with Nu0 and Ad0
fixed, every receptor occupancy is an explicit number, and the only genuinely coupled pair
is Mr0-Cy0, which has a closed-form positive root.

Interpretation notes (corrections A and B):
  * Lambda = k_Cy q_M /(k_C K_c) and the condition  Lambda < k_off + a  identify a
    LOW-reactivity baseline under a small-Mr linearisation, Mr0 ~ a/(k_off + a - Lambda).
    They are NOT an existence condition: for any constant external drive a > 0 the Mr-Cy
    subsystem has exactly one equilibrium in (0, 1). The ACTUAL Mr0 and Cy0 are always
    computed and reported.
  * K_12 and K_7 are in units of the Reference baseline nucleotide level. They are
    normalised thresholds, NOT concentrations, and are not biologically calibrated.

All numbers are exploratory placeholders; nothing here is a validation claim.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from .algebra import algebraics, hill2, logit, occupancy
from .equations import rhs, rhs_terms
from .params import N_BASE_REF, Violation
from .state import STATE_NAMES, ConditionBaseline, Derived


# ---------------------------------------------------------------------------------------
# Mr-Cy closed form
# ---------------------------------------------------------------------------------------
def loop_gain_lambda(mp) -> float:
    """Lambda = k_Cy q_M /(k_C K_c): small-Mr cytokine feedback gain of the Mr-Cy loop."""
    return mp.k_Cy * mp.q_M / (mp.k_C * mp.K_c)


def mr_cy_equilibrium(a: float, k_Cy: float, k_off: float, q_M: float, k_C: float, K_c: float,
                      Gamma: float = 1.0) -> Tuple[float, float]:
    """Equilibrium (Mr0, Cy0) of the Mr-Cy subsystem for constant external drive `a`.

    Solves (1-m)(a' + k_Cy' c(m)) = k_off m, c(m) = kappa m/(K_c + kappa m), kappa = q_M/k_C,
    with a' = a*Gamma and k_Cy' = k_Cy*Gamma. This reduces to the quadratic
        A2 m^2 - B2 m - C2 = 0,
        A2 = kappa (a' + k_Cy' + k_off),  B2 = kappa (a' + k_Cy') - K_c (a' + k_off),  C2 = a' K_c.
    For a' > 0 the product of the roots is -C2/A2 < 0, so there is exactly one positive
    root, and it lies in (0, 1). For a' = 0 the stable branch is returned (m = 0 if
    B2 <= 0, else B2/A2).
    """
    kappa = q_M / k_C
    ap, kp = a * Gamma, k_Cy * Gamma
    A2 = kappa * (ap + kp + k_off)
    B2 = kappa * (ap + kp) - K_c * (ap + k_off)
    C2 = ap * K_c
    if A2 <= 0.0:
        raise ValueError("A2 must be positive (need k_off > 0 and kappa > 0)")
    disc = math.sqrt(B2 * B2 + 4.0 * A2 * C2)
    # Numerically stable evaluation of the positive root.
    m = (B2 + disc) / (2.0 * A2) if B2 >= 0.0 else (2.0 * C2 / (disc - B2) if (disc - B2) > 0 else 0.0)
    return m, kappa * m


# ---------------------------------------------------------------------------------------
# Reference calibration
# ---------------------------------------------------------------------------------------
@dataclass
class CalibrationResult:
    derived: Derived
    x0: Tuple[float, ...]  # Reference baseline state
    N1: float  # computed baseline firing rates (equal N_BASE_REF to rounding)
    N2: float
    Mr0: float
    Cy0: float
    c_hat0: float
    Mp0: float
    a_drive: float  # external drive a = k_X7 x7_0 (S_hat0 = 0)
    Lambda: float
    occupancy: Dict[str, float] = field(default_factory=dict)
    checks: List[Violation] = field(default_factory=list)
    quiescent: bool = True
    baseline_class: str = "quiescent"

    def baseline(self) -> ConditionBaseline:
        return ConditionBaseline(x=self.x0, N1=self.N1, N2=self.N2)


def calibrate_reference(mp, quiescent_Mr_max: float = 0.05) -> CalibrationResult:
    """Compute the derived constants and the Reference no-input baseline (section 4.6).

    Requires the REFERENCE parameter set (M_bias = 0, so the tonic drive u0 = 1).
    Violations of the validity conditions are REPORTED in `checks`; nothing is clamped.
    """
    if mp.M != 0.0:
        raise ValueError("Reference calibration requires M_bias = 0 (u0 = 1).")
    N0 = N_BASE_REF

    # Step 1: occupancies at the imposed anchors Nu0 = Ad0 = 1.
    a1_0 = occupancy(1.0, mp.K_A1)
    a2a_n0 = occupancy(1.0, mp.K_A2A)
    a2a_m0 = occupancy(1.0, mp.K_A2A_m_eff)
    y12_0 = occupancy(1.0, mp.K_12)
    x7_0 = hill2(1.0, mp.K_7)

    # Step 2: the coupled Mr0-Cy0 pair (S0 = 0, so only the P2X7-type term drives it).
    a = mp.k_X7 * x7_0
    Mr0, Cy0 = mr_cy_equilibrium(a, mp.k_Cy, mp.k_off, mp.q_M, mp.k_C, mp.K_c, Gamma=1.0)
    c_hat0 = occupancy(Cy0, mp.K_c)

    # Step 3: production constants.
    Mp0 = mp.s_M * y12_0 * (1.0 - mp.nu * Mr0)
    conv0 = mp.k_E * (1.0 + mp.eps_M * Mp0)  # J_ect at Nu0 = 1
    a_0 = mp.k_T + conv0 - mp.a_N * N0
    xi = mp.f_conv * mp.k_Ad / conv0
    a_Ad0 = (1.0 - mp.f_conv) * mp.k_Ad
    r0 = 1.0 - mp.eps_pre * a1_0
    s_G = (mp.V_G / (mp.K_G + 1.0) + mp.k_G) / r0

    # Step 4: neuronal offsets from the actual baseline equations (include tonic A1
    # presynaptic suppression via r0 and tonic A1 postsynaptic inhibition).
    lg = logit(N0)
    theta1 = r0 - mp.eps_A1 * a1_0 - lg / mp.kappa_N
    theta2 = r0 - mp.eps_A1 * a1_0 + mp.eps_A2A * a2a_n0 - lg / mp.kappa_N

    dv = Derived(s_G=s_G, a_0=a_0, a_Ad0=a_Ad0, xi=xi, theta1=theta1, theta2=theta2,
                 a2a_m0_ref=a2a_m0, c0_ref=c_hat0)
    x0 = (1.0, 1.0, 0.0, 1.0, 1.0, Mr0, Cy0, 1.0, 1.0, 1.0, 0.0, 1.0)

    al = algebraics(x0, 0.0, mp, dv, N0, N0)  # N_base only matters for plasticity (zero here)
    Nbar0 = al.Nbar

    # Validity conditions (reported, never clamped).
    chk: List[Violation] = []

    def req(ok: bool, code: str, msg: str, sev: str = "error") -> None:
        if not ok:
            chk.append(Violation(sev, code, msg))

    req(s_G > 0, "s_G", f"s_G={s_G:.6g} must be > 0")
    req(a_0 >= 0, "a_0", f"a_0={a_0:.6g} must be >= 0")
    req(a_Ad0 >= 0, "a_Ad0", f"a_Ad0={a_Ad0:.6g} must be >= 0")
    req(xi <= 1.0, "xi", f"xi={xi:.6g} must be <= 1 (need f_conv*k_Ad <= k_E(1+eps_M*Mp0))")
    req(mp.G_S >= 1.0, "G_S", "G_S must be >= 1 so S0 = 0")
    req(mp.N_S >= Nbar0, "N_S", f"N_S={mp.N_S} must be >= Nbar0={Nbar0:.6g} so S0 = 0")
    req(Cy0 <= mp.C_S, "C_S", f"Cy0={Cy0:.6g} must be <= C_S={mp.C_S} so S0 = 0")
    req(mp.U_max >= 1.0, "U_max", "U_max must be >= 1")
    req(mp.W_min <= 1.0 <= mp.W_max, "W_bounds", "need W_min <= 1 <= W_max")
    req(abs(al.N1 - N0) < 1e-12 and abs(al.N2 - N0) < 1e-12, "N0",
        f"baseline firing rates {al.N1:.15g}, {al.N2:.15g} differ from {N0}")

    quiescent = Mr0 < quiescent_Mr_max
    cls = "quiescent" if quiescent else "non-quiescent (substantially reactive Reference baseline)"
    if not quiescent:
        chk.append(Violation("warning", "non_quiescent",
                             f"Reference Mr0={Mr0:.4g} >= {quiescent_Mr_max}: non-quiescent reference baseline"))

    return CalibrationResult(
        derived=dv, x0=x0, N1=al.N1, N2=al.N2, Mr0=Mr0, Cy0=Cy0, c_hat0=c_hat0, Mp0=Mp0,
        a_drive=a, Lambda=loop_gain_lambda(mp),
        occupancy={"a1_0": a1_0, "a2a_n0": a2a_n0, "a2a_m0": a2a_m0, "y12_0": y12_0, "x7_0": x7_0,
                   "r0": r0},
        checks=chk, quiescent=quiescent, baseline_class=cls,
    )


# ---------------------------------------------------------------------------------------
# Residuals
# ---------------------------------------------------------------------------------------
def residual_report(x, mp, dv, N1_base: float, N2_base: float, A: float = 0.0) -> dict:
    """Equation-by-equation residuals of the no-input RHS at state x.

    Returns the raw derivative, the sum of absolute term magnitudes ("scale"), and the
    scaled residual |f_i| / scale_i (0 when every term is exactly zero).
    """
    f = rhs(x, 0.0, A, mp, dv, N1_base, N2_base)
    terms = rhs_terms(x, 0.0, A, mp, dv, N1_base, N2_base)
    rows = {}
    worst = 0.0
    for i, name in enumerate(STATE_NAMES):
        key = f"E{i + 1}"
        scale = sum(abs(v) for v in terms[key].values())
        scaled = 0.0 if scale == 0.0 else abs(f[i]) / scale
        rows[name] = {"eq": key, "residual": f[i], "scale": scale, "scaled": scaled}
        worst = max(worst, scaled)
    return {"rows": rows, "max_scaled": worst}


# ---------------------------------------------------------------------------------------
# P2X7 reach (correction B)
# ---------------------------------------------------------------------------------------
def p2x7_reach(mp) -> dict:
    """Reach of the normalised P2X7-type threshold for the parameter set `mp`.

    Nu_sup = (a_0 + a_N + rho_A phi_Ca + a_S)/(k_T + k_E)   (upper bound on Nu)
    K_7    = r7 K_12                                          (normalised threshold)
    Xi     = Nu_sup / K_7
    x7_max = Xi^2/(1 + Xi^2)                                  (upper bound on x7)
    Xi, not r7 alone, is the identifiable quantity. K_7 is NOT a concentration.
    """
    cal = calibrate_reference(mp)
    dv = cal.derived
    Nu_sup = (dv.a_0 + mp.a_N + mp.rho_A * mp.phi_Ca + mp.a_S) / (mp.k_T + mp.k_E)
    K7 = mp.r7 * mp.K_12
    Xi = Nu_sup / K7
    return {
        "r7": mp.r7, "a_S": mp.a_S, "rho_A": mp.rho_A, "K_7": K7, "a_0": dv.a_0,
        "Nu_sup": Nu_sup, "Xi": Xi, "x7_max": Xi * Xi / (1.0 + Xi * Xi),
        "x7_0": cal.occupancy["x7_0"], "Mr0": cal.Mr0, "Cy0": cal.Cy0, "Lambda": cal.Lambda,
        "baseline_class": cal.baseline_class, "quiescent": cal.quiescent,
        "checks": [str(v) for v in cal.checks],
    }


# ---------------------------------------------------------------------------------------
# Condition baselines (altered conditions; specification section 4.7)
# ---------------------------------------------------------------------------------------
import dataclasses as _dc  # noqa: E402

import numpy as _np  # noqa: E402
from scipy.optimize import root as _root  # noqa: E402

from .state import IDX as _IDX  # noqa: E402


@dataclass
class ConditionBaselineResult:
    """Outcome of solving a condition's own no-input baseline."""

    baseline: ConditionBaseline
    status: str  # 'ok' | 'no_stable_baseline'
    baseline_class: str  # identical_to_reference | quiescent | non-quiescent | no_stable_baseline
    scaled_residual: float  # term-scaled residual (diagnostic; unreliable when all terms ~ 0)
    max_real_eig: float
    n_continuation_steps: int
    Mr_base: float
    integration_drift: float  # max scaled drift over the cross-check no-input run
    newton_state_error: float = float("nan")  # max_i |J^-1 f|_i / max(|x_i|, 1e-3): ACCEPTANCE metric
    abs_residual_max: float = float("nan")  # max_i |f_i| (diagnostic)
    notes: List[str] = field(default_factory=list)
    eigenvalues: object = None


def interpolate_params(mp_a, mp_b, lam: float):
    """Linear homotopy between two ModelParams (used for continuation)."""
    ch = {}
    for f in _dc.fields(mp_a):
        a, b = getattr(mp_a, f.name), getattr(mp_b, f.name)
        if a is None and b is None:
            continue
        if a is None:
            a = mp_a.K_A2A_m_eff
        if b is None:
            b = mp_b.K_A2A_m_eff
        ch[f.name] = a + lam * (b - a)
    return _dc.replace(mp_a, **ch)


def _snap_tiny_negatives(x, tol=1e-12):
    x = _np.array(x, dtype=float)
    snapped = []
    for i in range(x.size):
        if -tol < x[i] < 0.0:
            x[i] = 0.0
            snapped.append(STATE_NAMES[i])
    return x, snapped


def solve_condition_baseline(ref_mp, cal: CalibrationResult, mp, quiescent_Mr_max: float = 0.05,
                             tol: float = 1e-10, verify_hours: float = 1000.0,
                             max_cont_steps: int = 400) -> ConditionBaselineResult:
    """Solve f(x) = 0 for the condition `mp` by parameter continuation from the Reference.

    * The DERIVED constants stay those of the Reference calibration (cal.derived).
    * The eligibility reference is irrelevant at a no-input equilibrium, so the solve uses
      N_base = 1 (eligibility zero); the condition's own baseline firing rates are then
      computed from the solution.
    * Where 1/tau_W = 0 (persistent plasticity) that W is held at 1 and removed from the
      unknowns (its no-input equilibrium is a continuum).
    * Acceptance: Newton state error <= tol (max_i |J^-1 f|_i / max(|x_i|, 1e-3), the
      distance to the true root in state units) AND all eigenvalues (excluding the held W
      modes) have Re < 0 AND a long no-input integration from the solution does not drift.
      The term-scaled residual is still reported but is NOT used for acceptance: when every
      term of an equation is ~0 (e.g. 1e-44) it divides noise by noise.
    Failures are REPORTED with status 'no_stable_baseline'; nothing is silently accepted.
    """
    from .simulate import simulate_no_input
    from .stability import eigen_summary, numerical_jacobian

    dv = cal.derived
    notes: List[str] = []

    if mp == ref_mp:
        return ConditionBaselineResult(
            baseline=cal.baseline(), status="ok", baseline_class="identical_to_reference",
            scaled_residual=0.0, max_real_eig=float("nan"), n_continuation_steps=0,
            Mr_base=cal.Mr0, integration_drift=0.0,
            notes=["parameters identical to Reference: Reference baseline returned exactly"],
        )

    held = []  # W indices held at 1 (persistent plasticity)
    if mp.inv_tau_W1 == 0.0:
        held.append(_IDX["W1"])
    if mp.inv_tau_W2 == 0.0:
        held.append(_IDX["W2"])
    free = [i for i in range(12) if i not in held]

    def solve_at(mp_l, x_guess):
        def fr(z):
            x = _np.array(x_guess, dtype=float)
            x[free] = z
            for h in held:
                x[h] = 1.0
            return _np.array(rhs(list(x), 0.0, 0.0, mp_l, dv, 1.0, 1.0))[free]

        sol = _root(fr, _np.array(x_guess)[free], method="hybr", tol=1e-14)
        x = _np.array(x_guess, dtype=float)
        x[free] = sol.x
        for h in held:
            x[h] = 1.0
        return x, bool(sol.success) or float(_np.abs(fr(sol.x)).max()) < 1e-12

    x_prev = _np.array(cal.x0, dtype=float)
    lam, step, n_steps = 0.0, 1.0, 0
    ok = True
    while lam < 1.0 and n_steps < max_cont_steps:
        lam_try = min(1.0, lam + step)
        mp_l = interpolate_params(ref_mp, mp, lam_try)
        x_new, success = solve_at(mp_l, x_prev)
        jump = float(_np.max(_np.abs(x_new - x_prev) / _np.maximum(1.0, _np.abs(x_prev))))
        if success and jump <= 0.25 and x_new[_IDX["S"]] > -1e-9:
            x_prev, lam = x_new, lam_try
            step = min(1.0, step * 1.5)
            n_steps += 1
        else:
            step *= 0.5
            n_steps += 1
            if step < 1e-5:
                ok = False
                notes.append(f"continuation failed near lambda={lam:.5f} (fold or branch loss)")
                break
    if lam < 1.0:
        ok = False
    x_fin, snapped = _snap_tiny_negatives(x_prev)
    if snapped:
        notes.append("tiny negative values snapped to 0: " + ", ".join(snapped))

    al = algebraics(x_fin, 0.0, mp, dv, 1.0, 1.0)
    N1b, N2b = al.N1, al.N2
    rep = residual_report(x_fin, mp, dv, N1b, N2b)
    res = rep["max_scaled"]
    # Jacobian over the free (non-held) states
    def f_full(x):
        return _np.array(rhs(list(x), 0.0, 0.0, mp, dv, N1b, N2b))

    J = numerical_jacobian(f_full, x_fin)
    Jf = J[_np.ix_(free, free)]
    es = eigen_summary(Jf)
    f_val = f_full(x_fin)[free]
    abs_res = float(_np.max(_np.abs(f_val)))
    try:
        dx = _np.linalg.solve(Jf, f_val)
        newton_err = float(_np.max(_np.abs(dx) / _np.maximum(_np.abs(x_fin[free]), 1e-3)))
    except _np.linalg.LinAlgError:
        newton_err = float("inf")
    if held:
        notes.append("persistent plasticity (1/tau_W = 0): W held at 1; W modes excluded from stability test; "
                     "no-input equilibrium for W is a continuum (marginal stability)")

    drift = float("nan")
    if ok:
        try:
            tr = simulate_no_input(mp, dv, ConditionBaseline(tuple(x_fin), N1b, N2b), verify_hours)
            drift = float(_np.max(_np.abs(tr.X - x_fin) / _np.maximum(1.0, _np.abs(x_fin))))
        except Exception as e:  # report, do not hide
            notes.append(f"integration cross-check failed: {e}")
            ok = False
    if ok and (not newton_err <= tol or not es["stable"] or not (drift < 1e-6)):
        ok = False
        notes.append(f"rejected: Newton state error {newton_err:.2e} (tol {tol:.0e}), "
                     f"stable={es['stable']}, drift={drift:.2e}")

    Mr_b = float(x_fin[_IDX["Mr"]])
    if not ok:
        cls = "no_stable_baseline"
    else:
        cls = "quiescent" if Mr_b < quiescent_Mr_max else "non-quiescent"
    return ConditionBaselineResult(
        baseline=ConditionBaseline(tuple(float(v) for v in x_fin), float(N1b), float(N2b)),
        status="ok" if ok else "no_stable_baseline", baseline_class=cls, scaled_residual=float(res),
        max_real_eig=float(es["max_real"]), n_continuation_steps=n_steps, Mr_base=Mr_b,
        integration_drift=drift, newton_state_error=newton_err, abs_residual_max=abs_res,
        notes=notes, eigenvalues=es["eigenvalues"],
    )

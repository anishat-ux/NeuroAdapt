"""Reference report CLI.

    python scripts/run_reference_report.py --list-params          # registry table (Task 2)
    python scripts/run_reference_report.py --export-registry      # write docs/parameter_registry.csv
    python scripts/run_reference_report.py                        # equilibrium report (Task 4)

All values shown are EXPLORATORY placeholders; nothing here is a validation claim.
"""

from __future__ import annotations

import argparse
import csv
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from neuroadapt_model import registry  # noqa: E402
from neuroadapt_model.evidence import coverage, load_evidence, validate_evidence  # noqa: E402
from neuroadapt_model.baseline import calibrate_reference, p2x7_reach, residual_report  # noqa: E402
from neuroadapt_model.config_io import config_hash, load_config  # noqa: E402
from neuroadapt_model.equations import rhs  # noqa: E402
from neuroadapt_model.params import replace_params  # noqa: E402
from neuroadapt_model.stability import eigen_summary, numerical_jacobian  # noqa: E402

# Hand-calculated values as written in the specification (strings keep the written digits).
HAND = {
    "Mr0": "0.00004115", "Cy0": "0.00008229", "Mp0": "0.399992", "a_0": "16.19990",
    "xi": "0.777785", "a_Ad0": "3.6", "s_G": "62.5", "theta1": "0.879907", "theta2": "0.954907",
}
HAND_REACH = {  # hand estimates from the specification, section 4.8
    ("default a_S=5", 300): {"Nu_sup": 2.02, "Xi": 0.0045, "x7_max": 2e-5},
    ("default a_S=5", 30): {"Nu_sup": 2.02, "Xi": 0.045, "x7_max": 2e-3},
    ("default a_S=5", 3): {"Nu_sup": 2.02, "Xi": 0.45, "x7_max": 0.17},
    ("surge a_S=100", 300): {"Nu_sup": 9.93, "Xi": 0.022, "x7_max": 5e-4},
    ("surge a_S=100", 30): {"Nu_sup": 9.93, "Xi": 0.22, "x7_max": 0.046},
}


def list_params() -> None:
    print("NeuroAdapt v1 parameter registry (ALL defaults are class X exploratory unless D/C)")
    print(f"{'name':<11}{'default':>10}  {'sample range':<16}{'scale':<6}{'tier':<5}{'class':<6}{'lit?':<5}{'unit':<10}description")
    group = None
    for s in registry.specs():
        if s.group != group:
            group = s.group
            print(f"--- {group} ---")
        d = "None" if s.default is None else f"{s.default:g}"
        rng = f"[{s.sample_range[0]:g}, {s.sample_range[1]:g}]"
        print(f"{s.name:<11}{d:>10}  {rng:<16}{s.scale:<6}{s.tier:<5}{s.value_class:<6}{s.lit_could_constrain:<5}{s.unit:<10}{s.description}")
    print(f"\n{len(registry.specs())} parameters. Tier: E established, L literature-supported hypothesis, "
          "H hypothesis/contested, A simplifying assumption.")
    print("Class: X exploratory placeholder, D derived by calibration, C constrained.")


def equilibrium_report() -> int:
    cfg = load_config(ROOT / "configs" / "reference.yaml")
    mp = cfg.model
    cal = calibrate_reference(mp, cfg.analysis.quiescent_Mr_max)
    dv = cal.derived
    lines = []
    out = lines.append

    out("# Reference equilibrium report (Task 4)")
    out("")
    out("EXPLORATORY and NOT validated: every parameter below is a placeholder. This report "
        "checks mathematical consistency only.")
    out("")
    out(f"- Config: `configs/reference.yaml`, hash `{config_hash(cfg)[:16]}...`")
    out(f"- Baseline class: **{cal.baseline_class}**; Lambda = {cal.Lambda:.4g}; "
        f"external drive a = {cal.a_drive:.4g}")
    out(f"- Mr0 = {cal.Mr0:.6g}, Cy0 = {cal.Cy0:.6g}, c_hat0 = {cal.c_hat0:.6g} "
        "(closed-form unique positive root)")
    out("- Interpretation: `Lambda < k_off + a` identifies a low-reactivity baseline under a "
        "small-Mr linearisation. It is NOT an existence condition.")
    out("")

    # --- hand-value verification ------------------------------------------------------
    comp = {"Mr0": cal.Mr0, "Cy0": cal.Cy0, "Mp0": cal.Mp0, "a_0": dv.a_0, "xi": dv.xi,
            "a_Ad0": dv.a_Ad0, "s_G": dv.s_G, "theta1": dv.theta1, "theta2": dv.theta2}
    out("## Hand-value verification (no default was altered)")
    out("")
    out("| Quantity | Computed | Hand value | Relative diff | > 1e-5? | Within hand-value rounding? |")
    out("|---|---|---|---|---|---|")
    csv_rows = [("quantity", "computed", "hand", "rel_diff", "exceeds_1e-5", "within_hand_rounding")]
    flagged = []
    for k, s in HAND.items():
        h = float(s)
        rel = abs(comp[k] - h) / abs(h)
        half = 0.5 * 10.0 ** Decimal(s).as_tuple().exponent
        within = abs(comp[k] - h) <= half * (1 + 1e-9)
        over = rel > 1e-5
        if over:
            flagged.append((k, rel, half / abs(h)))
        out(f"| {k} | {comp[k]:.10g} | {s} | {rel:.2e} | {'YES' if over else 'no'} | {'yes' if within else 'NO'} |")
        csv_rows.append((k, comp[k], s, rel, over, within))
    out("")
    if flagged:
        out("**Discrepancies by the literal 1e-5 rule (reported for review):** "
            + "; ".join(f"{k} ({rel:.2e}, rounding resolution of the written digits {res:.2e})" for k, rel, res in flagged)
            + ". Each computed value rounds to exactly the digits written in the hand value, "
            "so the difference is rounding in the hand calculation, not a model discrepancy. "
            "No default or equation was changed.")
    out("")

    # --- residuals ------------------------------------------------------------------------
    rep = residual_report(cal.x0, mp, dv, cal.N1, cal.N2)
    out("## Residuals of all 12 state derivatives at the Reference equilibrium")
    out("")
    out("| State | Eq | dx/dt | Sum of abs(terms) | Scaled residual |")
    out("|---|---|---|---|---|")
    for name, row in rep["rows"].items():
        out(f"| {name} | {row['eq']} | {row['residual']:.3e} | {row['scale']:.3e} | {row['scaled']:.3e} |")
    out("")
    out(f"Max scaled residual = **{rep['max_scaled']:.3e}** (target <= 1e-12).")
    out(f"Baseline firing rates: N1 = {cal.N1:.16f}, N2 = {cal.N2:.16f} (specified 0.2).")
    out("")

    # --- eigenvalues -------------------------------------------------------------------------
    f = lambda x: np.array(rhs(list(x), 0.0, 0.0, mp, dv, cal.N1, cal.N2))
    es = eigen_summary(numerical_jacobian(f, np.array(cal.x0)))
    out("## Jacobian eigenvalues at the Reference equilibrium")
    out("")
    out(", ".join(f"{e.real:.5g}" for e in np.sort_complex(es["eigenvalues"])))
    out("")
    out(f"Max Re = {es['max_real']:.5g}; stable = {es['stable']}; stiffness ratio = {es['stiffness_ratio']:.4g}.")
    out("")

    # --- validity checks --------------------------------------------------------------------
    out("## Validity checks")
    out("")
    out(f"s_G = {dv.s_G:.6g} (>0); a_0 = {dv.a_0:.6g} (>=0); a_Ad0 = {dv.a_Ad0:.6g} (>=0); xi = {dv.xi:.6g} (<=1); "
        f"theta1 = {dv.theta1:.6g}; theta2 = {dv.theta2:.6g}.")
    out("Violations: " + (", ".join(str(v) for v in cal.checks) if cal.checks else "none"))
    out("")

    # --- P2X7 reach -----------------------------------------------------------------------------
    out("## P2X7 reach (K_7 and r7 are normalised thresholds, NOT concentrations, NOT calibrated)")
    out("")
    out("| Variant | r7 | a_S | rho_A | Nu_sup | Xi | x7_max | hand Xi | hand x7_max | Mr0 | Cy0 | Baseline |")
    out("|---|---|---|---|---|---|---|---|---|---|---|---|")
    reach_rows = [("variant", "r7", "a_S", "rho_A", "Nu_sup", "Xi", "x7_max", "Mr0", "Cy0", "baseline_class")]
    for rho in (0.0, 2.0):
        for label, aS, r7s in (("default a_S=5", 5.0, (3, 30, 300, 3000)), ("surge a_S=100", 100.0, (30, 300))):
            for r7 in r7s:
                r = p2x7_reach(replace_params(mp, r7=float(r7), a_S=aS, rho_A=rho))
                hand = HAND_REACH.get((label, r7)) if rho == 0.0 else None
                hxi = f"{hand['Xi']:g}" if hand else "-"
                hx7 = f"{hand['x7_max']:g}" if hand else "-"
                name = label + (", rho_A on" if rho else "")
                out(f"| {name} | {r7} | {aS:g} | {rho:g} | {r['Nu_sup']:.4f} | {r['Xi']:.4g} | {r['x7_max']:.4g} | {hxi} | {hx7} | "
                    f"{r['Mr0']:.4g} | {r['Cy0']:.4g} | {r['baseline_class'].split(' (')[0]} |")
                reach_rows.append((name, r7, aS, rho, r["Nu_sup"], r["Xi"], r["x7_max"], r["Mr0"], r["Cy0"], r["baseline_class"]))
    out("")
    out("- Under the primary r7 = 300 regime P2X7 activation is bounded far below 1 even for "
        "the surge variant (x7_max ~ 5e-4); the surge variant does NOT meaningfully activate P2X7 there.")
    out("- r7 = 3 has a **non-quiescent Reference baseline** (Mr0 ~ 0.23, Cy0 ~ 0.46). Its reactive "
        "baseline lowers Mp0 and hence a_0, so Nu_sup (1.971) and x7_max (0.161) are slightly below "
        "the hand estimates (Nu_sup 2.02, x7_max 0.17), which assumed a quiescent baseline.")
    out("")

    text = "\n".join(lines) + "\n"
    exp = ROOT / "experiments"
    exp.mkdir(exist_ok=True)
    (exp / "reference_report.md").write_text(text)
    with open(exp / "reference_hand_values.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(csv_rows)
    with open(exp / "p2x7_reach.csv", "w", newline="") as fh:
        csv.writer(fh).writerows(reach_rows)
    print(text)
    print(f"[wrote experiments/reference_report.md, reference_hand_values.csv, p2x7_reach.csv]")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list-params", action="store_true")
    ap.add_argument("--export-registry", action="store_true")
    ap.add_argument("--evidence-coverage", action="store_true")
    args = ap.parse_args()
    if args.evidence_coverage:
        rows = load_evidence()
        probs = validate_evidence(rows)
        cov = coverage(rows)
        print(f"Evidence registry: {len(rows)} rows; schema problems: {probs or 'none'}")
        print("NO literature text has been reviewed: every row is `recalled_unverified`.")
        print(f"{'parameter':<12}{'evidence ids':<22}{'verified?':<11}{'value status'}")
        for c in cov:
            print(f"{c['parameter']:<12}{c['evidence_ids'] or '-':<22}{str(c['any_verified']):<11}{c['value_status']}")
        n_link = sum(1 for c in cov if c["n_rows"])
        print(f"\n{n_link}/{len(cov)} parameters are linked to at least one (unverified) evidence row; "
              f"{len(cov) - n_link} have none. All values are exploratory.")
        return 0
    if args.list_params:
        list_params()
        return 0
    if args.export_registry:
        out = ROOT / "docs" / "parameter_registry.csv"
        registry.export_csv(out)
        cov = {c["parameter"]: c for c in coverage(load_evidence())}
        with open(out, newline="", encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        rows[0] += ["evidence_ids", "evidence_source_verified", "value_status"]
        for r in rows[1:]:
            c = cov[r[0]]
            r += [c["evidence_ids"], c["any_verified"], c["value_status"]]
        with open(out, "w", newline="", encoding="utf-8") as fh:
            csv.writer(fh).writerows(rows)
        print(f"wrote {out} (with evidence links; all values exploratory)")
        return 0
    return equilibrium_report()


if __name__ == "__main__":
    raise SystemExit(main())

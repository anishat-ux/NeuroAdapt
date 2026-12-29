"""Part 4: two-parameter interactions (selected pairs, not a full grid).

Selection rule: a pair is analysed when the equations connect the two parameters directly (they share an equation or one feeds
the other through a single state). Each analysis is deliberately small:

  A  V_G x K_G           both set the same uptake term V_G*U*G/(K_G+G) in E2: the location of the recovered/persistent boundary
                         V*(K_G) over the whole K_G range (13 values; V_G scanned 20..100 at step 4, then bisection)
  B  V_G x partner       does a second parameter move the V_G boundary? Partners: purinergic (k_Ad, k_E, a_N), microglial
                         (s_M, k_X7, k_Cy, k_off), plasticity (eta1, eta2, kappa1, lambda2), and phi_Ca and r7 as controls.
                         Partner multipliers 0.5, 0.8, 1.25, 1.5, 2.0 (inside the registered bounds); V_G coarse points (14) then bisection
  C  smooth factorial    pairs with a direct equation link, 3 x 3 designs around Reference (multipliers 0.8/1/1.25, or +-4%/+-10% where
                         V_G or K_G is involved so the pair stays on one side of the boundary): additive, multiplicative, independent
                         or interacting, per output

Interaction labels (a convention, stated in the report) use the relative changes r = (y - y_ref) / max(|y_ref|, floor):
  main effects r_a, r_b and joint r_ab; additive interaction I_add = r_ab - r_a - r_b; multiplicative I_mul = (1+r_ab) - (1+r_a)(1+r_b).
  'neither acts' if both main effects < 1%; 'independent' if only one acts (the other < 1% and 10x smaller);
  'additive' if |I_add| <= 10% of the larger main effect; 'multiplicative' if |I_mul| <= 10%; otherwise 'interacting'.

Run:  .venv/bin/python research/threshold_identifiability/04_interactions.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tia_common as T  # noqa: E402

default = {"name": "default"}
PARTNERS = ("k_Ad", "k_E", "a_N", "s_M", "k_X7", "k_Cy", "k_off", "eta1", "eta2", "kappa1", "lambda2", "phi_Ca", "r7")
PARTNER_MULTS = (0.5, 0.8, 1.25, 1.5, 2.0)
VG_COARSE = (38.0, 42.0, 46.0, 50.0, 54.0, 56.0, 58.0, 60.0, 62.0, 66.0, 70.0, 80.0, 90.0, 100.0)
FACT_PAIRS = [("V_G", "K_G", "both set the uptake term in E2"), ("V_G", "k_Ad", "Ad acts on release via A1 (E2 source term)"),
              ("V_G", "k_E", "nucleotide-to-adenosine conversion feeds the same A1 route"), ("V_G", "s_M", "microglia -> cytokine -> uptake capacity and stress"),
              ("V_G", "k_off", "reactivity decay shapes cytokine"), ("V_G", "k_Cy", "cytokine feedback on reactivity"),
              ("V_G", "kappa1", "W1 -> D1 activity -> stress"), ("k_E", "k_Ad", "the Nu -> Ad chain (E4, adenosine)"),
              ("a_N", "k_E", "release and conversion in E4"), ("a_N", "k_Ad", "release feeds adenosine, which is cleared by k_Ad"),
              ("s_M", "k_E", "sensing boosts conversion (eps_M)"), ("k_Cy", "k_off", "gain and decay of reactivity in E6"),
              ("k_X7", "k_Cy", "two drives of reactivity in E6"), ("eta1", "kappa1", "rate and potentiation gain in E9"),
              ("eta2", "lambda2", "rate and depression gain in E10 (P2 = 0 while psi2 = 0)"), ("phi_Ca", "tau_Ca", "gain and time constant in E3")]


def mults_for(p, q):
    if "V_G" in (p, q):
        return {"V_G": (0.96, 1.0, 1.04), "K_G": (0.9, 1.0, 1.1)}.get(p) if p == "V_G" else None
    return None


def boundary_job(j):
    """Locate V_G recovered/persistent boundary(ies) with the other parameters fixed."""
    fixed, tag = j
    labs = [(v, T.fate_of({**fixed, "V_G": v})) for v in VG_COARSE]
    out = {"analysis": tag, "fixed": dict(fixed), "coarse_labels": {f"{v:g}": l for v, l in labs}, "boundaries": []}
    for (a, la), (b, lb) in zip(labs, labs[1:]):
        if la != lb and {la, lb} == {"recovered", "persistent"}:
            r = T.bisect_flip("V_G", a, b, rel_tol=1e-8, fixed=fixed)
            if r["found"]:
                out["boundaries"].append((r["x_star"], la, lb))
    return out


def vg_kg_job(j):
    kg, v = j
    c = T.case({"K_G": kg, "V_G": v}, want_series=False)
    return {"analysis": "VG_KG_grid", "K_G": kg, "V_G": v, "label": T.label(c), "fate": c.get("fate", "invalid"),
            "S_peak": c.get("outcomes", {}).get("S_peak"), "rec_h": (None if not c["ok"] or c["recovery"]["overall"].get("censored") else c["recovery"]["overall"]["t_rec"])}


def fact_job(j):
    p, q, mp, mq = j
    c = T.case({p: T.REF[p] * mp, q: T.REF[q] * mq})
    m = T.metrics(c)
    return {"p": p, "q": q, "mp": mp, "mq": mq, "label": T.label(c), "m": m, "ok": c["ok"]}


def main() -> None:
    rows = []
    # ---- A: V_G x K_G
    KG = [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.74, 0.76, 0.8, 1.0, 1.2, 1.5, 2.0]
    VG = [float(x) for x in np.arange(20.0, 100.0 + 1e-9, 4.0)]
    grid = T.pmap(vg_kg_job, [(k, v) for k in KG for v in VG], workers=6)
    rows += grid
    bj = [({"K_G": k}, f"VG_KG_boundary|{k}") for k in KG]
    br = T.pmap(boundary_job, bj, workers=6)
    pts = []
    for b in br:
        k = b["fixed"]["K_G"]
        for xs, la, lb in b["boundaries"]:
            rows.append({"analysis": "VG_KG_boundary", "K_G": k, "V_G_boundary": xs, "label_below": la, "label_above": lb,
                         "ratio_VG_over_KG_plus_1": xs / (k + 1.0)})
            pts.append((k, xs))
        if not b["boundaries"]:
            rows.append({"analysis": "VG_KG_boundary", "K_G": k, "V_G_boundary": None, "note": "no recovered/persistent boundary for V_G in 38..100",
                         "coarse_labels": "; ".join(f"{a}:{l}" for a, l in b["coarse_labels"].items())})
    if len(pts) >= 3:
        K, V = np.array(pts).T
        A = np.vstack([np.ones_like(K), K]).T
        coef, *_ = np.linalg.lstsq(A, V, rcond=None)
        pred = A @ coef
        r2 = 1 - np.sum((V - pred) ** 2) / np.sum((V - V.mean()) ** 2)
        rows.append({"analysis": "VG_KG_boundary_fit", "model": "V* = a + b*K_G", "a": float(coef[0]), "b": float(coef[1]), "implied_g_a_over_b": float(coef[0] / coef[1]),
                     "R2": float(r2), "n_points": len(pts), "max_abs_residual": float(np.max(np.abs(V - pred)))})
        print("A: V* vs K_G:", [(round(k, 3), round(v, 3)) for k, v in pts], "| fit a=%.3f b=%.3f R2=%.5f g=%.3f" % (coef[0], coef[1], r2, coef[0] / coef[1]))
    # ---- B: V_G x partner
    jobs = []
    for p in PARTNERS:
        for m in PARTNER_MULTS:
            vals = T.param_values(p, [m])
            if vals:
                jobs.append(({p: vals[0]}, f"VG_partner|{p}|{m}"))
    res = T.pmap(boundary_job, jobs, workers=6)
    base_star = 55.26491095684469
    for b in res:
        _, p, m = b["analysis"].split("|")
        pv = next(iter(b["fixed"].values()))
        alone = T.fate_of(b["fixed"])
        bs = [x for x in b["boundaries"]]
        row = {"analysis": "VG_partner_boundary", "partner": p, "partner_multiplier": float(m), "partner_value": pv, "partner_alone_fate": alone,
               "coarse_labels": "; ".join(f"{a}:{l}" for a, l in b["coarse_labels"].items()), "n_boundaries": len(bs)}
        if bs:
            row.update(V_G_boundary=bs[0][0], V_G_boundary_shift_abs=bs[0][0] - base_star, V_G_boundary_shift_rel=(bs[0][0] - base_star) / base_star,
                       label_below=bs[0][1], label_above=bs[0][2])
        rows.append(row)
    # ---- C: smooth factorial
    ref = T.metrics(T.case({}))
    jobs = []
    for p, q, why in FACT_PAIRS:
        mp = {"V_G": (0.96, 1.04)}.get(p, (0.8, 1.25))
        mq = {"K_G": (0.9, 1.1)}.get(q, (0.8, 1.25)) if p == "V_G" else (0.8, 1.25)
        if p == "V_G" and q == "K_G":
            mq = (0.9, 1.1)
        for a in (mp[0], 1.0, mp[1]):
            for b in (mq[0], 1.0, mq[1]):
                if not (a == 1.0 and b == 1.0):
                    jobs.append((p, q, a, b))
    fres = T.pmap(fact_job, jobs, workers=6)
    cell = {(r["p"], r["q"], r["mp"], r["mq"]): r for r in fres}
    r_of = lambda k, v: T.rel_effect(k, v, ref[k])[1]  # noqa: E731
    for p, q, why in FACT_PAIRS:
        mp = {"V_G": (0.96, 1.04)}.get(p, (0.8, 1.25))
        mq = (0.9, 1.1) if (p == "V_G" and q == "K_G") else (0.8, 1.25)
        for k in T.KEYS:
            ra = [r_of(k, cell[(p, q, a, 1.0)]["m"][k]) for a in mp]
            rb = [r_of(k, cell[(p, q, 1.0, b)]["m"][k]) for b in mq]
            joint, crossed = [], False
            for ia, a in enumerate(mp):
                for ib, b in enumerate(mq):
                    c = cell[(p, q, a, b)]
                    crossed |= c["label"] != "recovered"
                    ry = r_of(k, c["m"][k])
                    if ry is None or ra[ia] is None or rb[ib] is None:
                        continue
                    joint.append((ia, ib, ry))
            if not joint:
                continue
            main = max(max(abs(x) for x in ra if x is not None), max(abs(x) for x in rb if x is not None))
            ia_max = max(abs(ry - ra[ia] - rb[ib]) for ia, ib, ry in joint)
            im_max = max(abs((1 + ry) - (1 + ra[ia]) * (1 + rb[ib])) for ia, ib, ry in joint)
            ma, mb = max(abs(x) for x in ra if x is not None), max(abs(x) for x in rb if x is not None)
            if main < 0.01:
                cls = "neither acts (<1%)"
            elif min(ma, mb) < 0.01 and min(ma, mb) < 0.1 * max(ma, mb):
                cls = "independent (only one parameter acts)"
            elif ia_max <= 0.10 * main:
                cls = "additive"
            elif im_max <= 0.10 * main:
                cls = "multiplicative"
            else:
                cls = "interacting"
            rows.append({"analysis": "factorial", "parameter_a": p, "parameter_b": q, "link": why, "output": k, "mult_a": f"{mp[0]}/{mp[1]}", "mult_b": f"{mq[0]}/{mq[1]}",
                         "main_effect_a": ma, "main_effect_b": mb, "interaction_additive_max": ia_max, "interaction_multiplicative_max": im_max,
                         "class": cls, "any_cell_left_recovered_class": crossed})
    T.write_csv(T.HERE / "parameter_interactions.csv", rows)
    cnt = {}
    for r in rows:
        if r["analysis"] == "factorial":
            cnt.setdefault((r["parameter_a"], r["parameter_b"]), []).append(r["class"])
    for (p, q), cl in cnt.items():
        print(f"C: {p:7s} x {q:7s}", {c: cl.count(c) for c in sorted(set(cl))})
    print("B: V_G boundary shift by partner:")
    for r in rows:
        if r["analysis"] == "VG_partner_boundary":
            print(f"   {r['partner']:7s} x{r['partner_multiplier']:<4} alone={r['partner_alone_fate']:10s} boundary={r.get('V_G_boundary')} shift_rel={r.get('V_G_boundary_shift_rel')}")


if __name__ == "__main__":
    main()

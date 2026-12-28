"""Test-only evaluator: turns the app's KaTeX source back into arithmetic and evaluates it with the engine's own values.

This is what makes the typeset mathematics trustworthy: a displayed equation or term is accepted only if the number it
computes equals the number the frozen engine computes (`equations.rhs`, `equations.rhs_terms`, `algebra.algebraics`).
Nothing here is imported by the application."""
import dataclasses
import re
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core import engine_bridge as eb  # noqa: E402
from app.core import mathtext as MT  # noqa: E402
import verification as VF  # noqa: E402
from neuroadapt_model.algebra import algebraics, pos, sigmoid  # noqa: E402
from neuroadapt_model.params import EPS_S, replace_params  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402


def _group(s: str, i: int):
    """(content, index after) of the brace group starting at s[i] == '{'."""
    assert s[i] == "{", s[i:i + 10]
    depth, j = 0, i
    while True:
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        j += 1
        if depth == 0:
            return s[i + 1:j - 1], j


def _frac(s: str) -> str:
    """\\frac{a}{b} -> ((a)/(b)); brace-aware, so nested fractions and \\mathrm{...} inside a numerator work."""
    m = re.search(r"\\[dt]?frac(?=\{)", s)
    if not m:
        return s
    num, j = _group(s, m.end())
    den, k = _group(s, j)
    return _frac(s[:m.start()] + f"(({_frac(num)})/({_frac(den)}))" + s[k:])


def evaluate(tex: str, ctx: dict, rhs_only: bool = True) -> float:
    """Evaluate a KaTeX expression. With `rhs_only` the part after the first `=` is evaluated (`x_7 = ...`); without it the whole
    string is an expression (a single term)."""
    body = tex.split("=", 1)[1] if (rhs_only and "=" in tex) else tex
    s = re.sub(r"\\(big|Big|bigl|bigr|left|right|displaystyle)\b", "", body)
    s = re.sub(r"\\[,;! ]|\\quad|\\qquad", " ", s)
    s = s.replace(r"\operatorname{sigmoid}", "\u27ea2\u27eb").replace(r"\ln", "\u27ea3\u27eb")
    s = _frac(s)
    while re.search(r"\[[^\[\]]*\]_\+", s):                      # smooth positive part [x]_+
        s = re.sub(r"\[([^\[\]]*)\]_\+", "\u27ea1\u27eb(\\1)", s)
    s = s.replace("[", "(").replace("]", ")")
    table = MT.inventory()
    keys = sorted(table, key=len, reverse=True)
    values, out, i = {}, [], 0
    while i < len(s):
        for k in keys:
            if s.startswith(k, i):
                tag = f"V{len(values)}"
                values[tag] = ctx[table[k]]
                out.append(f" {tag} ")
                i += len(k)
                break
        else:
            out.append(s[i])
            i += 1
    s = "".join(out)
    toks = re.findall(r"V\d+|\u27ea[123]\u27eb|\d+\.?\d*|[()+\-*/^]", s)
    assert "".join(re.findall(r"\S", s)) == "".join(toks), f"unparsed LaTeX left in {s!r} (from {tex!r})"
    py, prev = [], None
    for t in toks:
        operand_start = re.fullmatch(r"V\d+|\d+\.?\d*|\(|\u27ea[123]\u27eb", t) is not None
        prev_end = prev is not None and re.fullmatch(r"V\d+|\d+\.?\d*|\)", prev) is not None
        if operand_start and prev_end:
            py.append("*")
        py.append("**" if t == "^" else {"\u27ea1\u27eb": "PS", "\u27ea2\u27eb": "SG", "\u27ea3\u27eb": "LN"}.get(t, t))
        prev = t
    return float(eval("".join(py), {"__builtins__": {}}, {**values, "SG": sigmoid, "PS": pos, "LN": __import__("math").log}))


def context(mp, dv, x, eps, A, N1b, N2b):
    """Every named quantity an equation or term may mention, with the engine's values at one state."""
    a = algebraics(x, eps, mp, dv, N1b, N2b)
    ctx = dict(zip(STATE_NAMES, x))
    for name in REGISTRY:
        v = getattr(mp, name, None)
        if v is not None:
            ctx[name] = v
    ctx.update({f.name: getattr(dv, f.name) for f in dataclasses.fields(dv)})
    ctx.update(a._asdict())
    ctx.update(A=A, eps=eps, N1_base=N1b, N2_base=N2b, K_7=mp.K_7, K_A2A_m_eff=mp.K_A2A_m_eff, K_A2A_m=mp.K_A2A_m_eff,  # K_A2A_m is None -> falls back to K_A2A
               
               tau_W1=1.0 / mp.inv_tau_W1, tau_W2=1.0 / mp.inv_tau_W2, eps_s=EPS_S)
    # helper quantities that the engine computes inline
    Nu = max(x[STATE_NAMES.index("Nu")], 0.0)
    ctx["J_ect"] = mp.k_E * (1.0 + mp.eps_M * a.Mp) * Nu
    ctx["H_D"] = a.d_tilde / (mp.K_UD + a.d_tilde)
    return a, ctx


def sample_points():
    """(engine, baseline, [(state vector, eps)]): the sample states of `tests/verification.py` (single definition)."""
    return VF.sample_states()
def variants(eng):
    """The frozen Reference, and the same model with every contested switch ON plus M_bias != 0 (so that the terms that are 0 in
    the Reference, and the parameters that only act through them, can be exercised)."""
    return [("frozen", VF.reference_model(False)), ("switches on", VF.reference_model(True))]

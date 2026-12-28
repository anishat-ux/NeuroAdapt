"""Single source of mathematical notation for the whole application.

Every symbol, equation and unit that reaches a user is typeset here, once:
  * Streamlit markdown, captions, widget labels, tooltips and tables render KaTeX (`$...$`, `$$...$$`).
  * Plotly (figure titles, axes, legends) cannot run KaTeX, so the same symbols are converted to its rich-text subset
    (italic letters, <sub>, <sup>, Greek letters) by `tex_to_html`.
Nothing here is a model equation: the LaTeX below DESCRIBES the equations in `src/neuroadapt_model/equations.py` and
`algebra.py`, and `tests/test_app_math.py` evaluates it numerically against the engine so the notation cannot drift.

Authoring rules
  * In prose write `[[name]]` for an engine symbol (`[[tau_p]]`, `[[W1]]`, `[[Ca]]`) and `$...$` for anything else.
  * Bare multi-character engine identifiers (`K_G`, `tau_Ca`, `W1`) found outside `$...$` and code spans are typeset
    automatically by `render`; single letters (A, D, G, S ...) are ambiguous in prose and always need `[[A]]` or `$A$`.
  * `render` is idempotent: text that is already typeset passes through unchanged.
"""
from __future__ import annotations
import re
from typing import Dict, List, Optional
from . import engine_bridge as _eb  # noqa: F401  (puts the engine on sys.path)
from . import display_names as DN
from neuroadapt_model.algebra import Algebraics  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

# ------------------------------------------------------------------------------------------------ symbols
_GREEK = {"alpha": r"\alpha", "beta": r"\beta", "gamma": r"\gamma", "delta": r"\delta", "epsilon": r"\varepsilon",
          "eps": r"\varepsilon", "zeta": r"\zeta", "eta": r"\eta", "theta": r"\theta", "iota": r"\iota",
          "kappa": r"\kappa", "lambda": r"\lambda", "mu": r"\mu", "nu": r"\nu", "xi": r"\xi", "rho": r"\rho",
          "sigma": r"\sigma", "tau": r"\tau", "phi": r"\varphi", "psi": r"\psi", "omega": r"\omega",
          "Gamma": r"\Gamma", "Delta": r"\Delta"}
#: Names whose notation is not derivable from the identifier.
_SPECIAL = {
    "Ca": r"\mathrm{Ca}", "Nu": r"\mathrm{Nu}", "Ad": r"\mathrm{Ad}", "Mr": r"\mathrm{Mr}", "Cy": r"\mathrm{Cy}",
    "Mp": r"\mathrm{Mp}", "Nbar": r"\bar{N}", "S_hat": r"\hat{S}", "c_hat": r"\hat{c}", "d_tilde": r"\tilde{d}",
    "g_tilde": r"\tilde{g}", "M": r"M_{\mathrm{bias}}", "M_bias": r"M_{\mathrm{bias}}", "eps": r"\varepsilon",
    "a2a_n": r"a_{\mathrm{A2A},n}", "a2a_m": r"a_{\mathrm{A2A},m}", "a2a_m0_ref": r"a^{\mathrm{ref}}_{\mathrm{A2A},m,0}",
    "N1_base": r"N_{1,\mathrm{base}}", "N2_base": r"N_{2,\mathrm{base}}", "c0_ref": r"c_0^{\mathrm{ref}}",
    "K_A2A_m_eff": r"K_{\mathrm{A2A},m}", "inv_tau_W1": r"\tau_{W_1}^{-1}", "inv_tau_W2": r"\tau_{W_2}^{-1}", "tau_W1": r"\tau_{W_1}", "tau_W2": r"\tau_{W_2}",
    "N_base_ref": r"N^{\mathrm{ref}}_{\mathrm{base}}", "lead_in": r"t_{\mathrm{lead}}", "x": "x", "s_x": "s_x",
    "Mr0": r"\mathrm{Mr}_0", "Cy0": r"\mathrm{Cy}_0", "Mp0": r"\mathrm{Mp}_0", "a2a_n0": r"a_{\mathrm{A2A},n,0}",
    "t_k": "t_k", "t_end": r"t_{\mathrm{end}}",
    "eps_s": r"\epsilon_s", "S_peak": r"S_{\mathrm{peak}}", "S_AUC": r"S_{\mathrm{AUC}}", "G_peak": r"G_{\mathrm{peak}}",
}


def _sub(text: str) -> str:
    """Subscript body: single characters and plain numbers stay as they are, longer names are upright text."""
    if text in ("max", "min"):
        return "\\" + text
    if re.fullmatch(r"[A-Za-z]|\d+", text):
        return text
    return r"\mathrm{" + text.replace("_", r"\_") + "}"


def _auto(name: str) -> str:
    if name in _SPECIAL:
        return _SPECIAL[name]
    parts = name.split("_")
    head, rest = parts[0], parts[1:]
    m = re.fullmatch(r"([A-Za-z]+?)(\d+)", head)
    if head in _GREEK:
        base = _GREEK[head]
    elif m and (m.group(1) in _GREEK or len(m.group(1)) == 1):
        base = _GREEK.get(m.group(1), m.group(1))
        rest = [m.group(2)] + rest
    elif len(head) == 1:
        base = head
    else:
        base = r"\mathrm{" + head + "}"
    if not rest:
        return base
    body = ",".join(_sub(r) for r in rest)
    return base + ("_" + body if len(body) == 1 else "_{" + body + "}")


def latex_of(name: str) -> str:
    """LaTeX of an engine identifier (state, algebraic quantity or parameter) in the ORIGINAL mathematical notation.
    Used for equations, formulas and the symbol inventory; never replaced by a display name."""
    return _auto(name)


def label_tex(name: str) -> str:
    """LaTeX of the symbol as shown in interface LABELS: the user-defined display name (`display_names`) if the identifier
    has one, otherwise the original notation. Presentation only; the identifier itself is unchanged."""
    return DN.tex_of(name) or latex_of(name)


def inline(name: str) -> str:
    """`$...$` markdown for an engine identifier as an interface label (display name where one is defined)."""
    return f"${label_tex(name)}$"


def original_inline(name: str) -> str:
    """`$...$` markdown in the original equation notation (never the display name)."""
    return f"${latex_of(name)}$"


def description(name: str) -> str:
    """User-facing description of a registry entry: the engine registry text with display names applied
    (`display_names.DESCRIPTION_WORDING`). The registry is not modified."""
    return DN.display_description(name, REGISTRY[name].description)


def alias_reference(name: str) -> str:
    """One sentence linking a display name to the original equation symbol, or '' when `name` has no display name."""
    a = DN.BY_CANONICAL.get(name)
    if a is None:
        return ""
    out = f"Display name {inline(name)}; in the model equations this is {original_inline(name)}."
    return out + (" " + render(a.note, block=False) if a.note else "")


_NOTE_OPEN = '<div class="na-alias-note">'


def aliased_in(text: str) -> List[str]:
    """Identifiers with a display name whose ORIGINAL symbol occurs in the math of `text` (`$...$` spans, or the whole
    string when it has no `$`), in order of first appearance."""
    spans = [m.group(1) or m.group(2) for m in re.finditer(r"\$\$(.+?)\$\$|\$(.+?)\$", text, re.S)] if "$" in text else [text]
    out: List[str] = []
    for tex in spans:
        for n in symbols_in(tex):
            if n in DN.BY_CANONICAL and n not in out:
                out.append(n)
    return out


def alias_note(text: str) -> str:
    """'Display names in this formula: $\\mathrm{exG}$ is $G$, ...' for the aliased symbols that appear in `text`, or ''
    if there are none."""
    names = aliased_in(text)
    if not names:
        return ""
    return "Display names in this formula: " + ", ".join(f"{inline(n)} is ${latex_of(n)}$" for n in names) + "."


def _algebraic_names() -> set:
    return set(Algebraics._fields)


def known(name: str) -> bool:
    return (name in REGISTRY or name in STATE_NAMES or name in _algebraic_names() or name in _SPECIAL
            or name in ("A", "eps", "u", "r") or name in _DERIVED_CONSTANTS)


# ------------------------------------------------------------------------------------------------ equations
#: States: the main equation E1-E12 as it appears in `equations.py` (helper quantities such as J_ect are defined in
#: `EQUATION_HELPERS`). Every symbol resolves through `latex_of`; `tests/test_app_math.py` evaluates each right-hand side against
#: the engine, and `tests/test_equation_terms.py` does the same for every individual term.
EQUATIONS: Dict[str, str] = {
    "E1": r"\frac{dD}{dt} = \frac{1 + A\,\varepsilon(t) - D}{\tau_D}",
    "E2": r"\frac{dG}{dt} = s_G\,r - \frac{V_G\,U\,G}{K_G + G} - k_G\,G",
    "E3": r"\frac{d\mathrm{Ca}}{dt} = \frac{-\mathrm{Ca} + \varphi_{\mathrm{Ca}}\Big[w_D\,\frac{\tilde{d}}{K_{\mathrm{CaD}} + \tilde{d}}"
          r" + (1 - w_D)\,\frac{\tilde{g}}{K_{\mathrm{CaG}} + \tilde{g}}\Big]}{\tau_{\mathrm{Ca}}}",
    "E4": r"\frac{d\mathrm{Nu}}{dt} = a_0 + a_N\,\bar{N} + \rho_A\,\mathrm{Ca} + a_S\,\hat{S} - k_T\,\mathrm{Nu} - J_{\mathrm{ect}}",
    "E5": r"\frac{d\mathrm{Ad}}{dt} = a_{\mathrm{Ad0}} + \xi\,J_{\mathrm{ect}} - k_{\mathrm{Ad}}\,\mathrm{Ad}",
    "E6": r"\frac{d\mathrm{Mr}}{dt} = (1 - \mathrm{Mr})\,\big(k_{\mathrm{X7}}\,x_7 + k_{\mathrm{Cy}}\,\hat{c} + k_{\mathrm{MS}}\,\hat{S}\big)\,\Gamma"
          r" - k_{\mathrm{off}}\,\mathrm{Mr}",
    "E7": r"\frac{d\mathrm{Cy}}{dt} = q_M\,\mathrm{Mr} - k_C\,\mathrm{Cy}",
    "E8": r"\frac{dU}{dt} = \frac{1 - U}{\tau_U} + k_{\mathrm{UG}}\,[G - G_a]_+\,(U_{\max} - U)"
          r" - U\,\big(k_{\mathrm{UC}}\,[\hat{c} - c_0^{\mathrm{ref}}]_+ + k_{\mathrm{UD}}\,H_D\big)",
    "E9": r"\frac{dW_1}{dt} = \eta_1\,g_C\,\big[P_1\,(W_{\max} - W_1) - Q_1\,(W_1 - W_{\min})\big] - \frac{W_1 - 1}{\tau_{W_1}}",
    "E10": r"\frac{dW_2}{dt} = \eta_2\,g_C\,\big[P_2\,(W_{\max} - W_2) - Q_2\,(W_2 - W_{\min})\big] - \frac{W_2 - 1}{\tau_{W_2}}",
    "E11": r"\frac{dS}{dt} = \sigma_G\,[G - G_S]_+ + \sigma_N\,[\bar{N} - N_S]_+ + \sigma_C\,[\mathrm{Cy} - C_S]_+ - \kappa_0\,R\,S",
    "E12": r"\frac{dR}{dt} = k_{\mathrm{Rg}}\,(1 - R) - k_{\mathrm{Ru}}\,\hat{S}\,R",
}
#: Quantities that an equation or relation uses but that the engine computes inline (not Algebraics fields): name -> definition.
EQUATION_HELPERS: Dict[str, Dict[str, str]] = {
    "E4": {"J_ect": r"J_{\mathrm{ect}} = k_E\,(1 + \varepsilon_M\,\mathrm{Mp})\,\mathrm{Nu}"},
    "E5": {"J_ect": r"J_{\mathrm{ect}} = k_E\,(1 + \varepsilon_M\,\mathrm{Mp})\,\mathrm{Nu}"},
    "E8": {"H_D": r"H_D = \frac{\tilde{d}}{K_{\mathrm{UD}} + \tilde{d}}"},
}
RELATION_HELPERS: Dict[str, Dict[str, str]] = {"x7": {"K_7": r"K_7 = r_7\,K_{12}"}}
#: Engine properties built from registry parameters: name -> the parameters they are computed from.
PROPERTY_PARAMETERS: Dict[str, tuple] = {"K_7": ("r7", "K_12"), "K_A2A_m_eff": ("K_A2A", "K_A2A_m"), "J_ect": ("k_E", "eps_M"),
                                         "H_D": ("K_UD",)}
#: Algebraic relations of `algebra.py` (keys are the engine's field names).
RELATIONS: Dict[str, str] = {
    "u": r"u(t) = (1 + \mu_g\,M_{\mathrm{bias}})\,\big[1 + c_{\mathrm{cue}}\,(1 + \mu_c\,M_{\mathrm{bias}})\,\varepsilon(t)\big]",
    "r": r"r = u\,(1 - \varepsilon_{\mathrm{pre}}\,a_1)",
    "d_tilde": r"\tilde{d} = [D - 1]_+",
    "g_tilde": r"\tilde{g} = [G - 1]_+",
    "a1": r"a_1 = \frac{\mathrm{Ad}}{K_{\mathrm{A1}} + \mathrm{Ad}}",
    "a2a_n": r"a_{\mathrm{A2A},n} = \frac{\mathrm{Ad}}{K_{\mathrm{A2A}} + \mathrm{Ad}}",
    "y12": r"y_{12} = \frac{\mathrm{Nu}}{K_{12} + \mathrm{Nu}}",
    "x7": r"x_7 = \frac{\mathrm{Nu}^2}{K_7^2 + \mathrm{Nu}^2}",
    "Mp": r"\mathrm{Mp} = s_M\,y_{12}\,(1 - \nu\,\mathrm{Mr})",
    "c_hat": r"\hat{c} = \frac{\mathrm{Cy}}{K_c + \mathrm{Cy}}",
    "S_hat": r"\hat{S} = \frac{S}{K_S + S}",
    "a2a_m": r"a_{\mathrm{A2A},m} = \frac{\mathrm{Ad}}{K_{\mathrm{A2A},m} + \mathrm{Ad}}",
    "g_C": r"g_C = 1 + \iota_C\,\hat{c}",
    "Gamma": r"\Gamma = 1 + \gamma_{\mathrm{A2A}}\,\big(a_{\mathrm{A2A},m} - a^{\mathrm{ref}}_{\mathrm{A2A},m,0}\big)",
    "I1": r"I_1 = W_1\,r\,(1 + \beta_1\,\tilde{d}) + \zeta\,(G - 1)",
    "I2": r"I_2 = \frac{W_2\,r}{1 + \beta_2\,\tilde{d}\,\big(1 - \omega\,a_{\mathrm{A2A},n}\big)} + \zeta\,(G - 1)",
    "N1": r"N_1 = \operatorname{sigmoid}\!\big(\kappa_N\,(I_1 - \theta_1 - \varepsilon_{\mathrm{A1}}\,a_1)\big)",
    "N2": r"N_2 = \operatorname{sigmoid}\!\big(\kappa_N\,(I_2 - \theta_2 - \varepsilon_{\mathrm{A1}}\,a_1 + \varepsilon_{\mathrm{A2A}}\,a_{\mathrm{A2A},n})\big)",
    "Nbar": r"\bar{N} = \frac{N_1 + N_2}{2}",
    "e1": r"e_1 = [N_1 - N_{1,\mathrm{base}}]_+",
    "e2": r"e_2 = [N_2 - N_{2,\mathrm{base}}]_+",
    "s_DA": r"s_{\mathrm{DA}} = \frac{\tilde{d}}{K_P + \tilde{d}}",
    "P1": r"P_1 = \kappa_1\,e_1\,s_{\mathrm{DA}}",
    "Q1": r"Q_1 = \lambda_1\,e_1\,(1 - s_{\mathrm{DA}})",
    "P2": r"P_2 = \psi_2\,e_2\,(1 - s_{\mathrm{DA}})",
    "Q2": r"Q_2 = \lambda_2\,e_2\,s_{\mathrm{DA}}",
}
#: The smooth positive part used by every bracketed `[x]_+`.
_DERIVED_CONSTANTS = ("s_G", "a_0", "a_Ad0", "xi", "theta1", "theta2", "a2a_m0_ref", "c0_ref")  # state.Derived
_EXTRA_NAMES = ("A", "M", "eps", "J_ect", "H_D", "K_7", "K_A2A_m_eff", "tau_W1", "tau_W2", "N1_base", "N2_base")
#: Quantities evaluated once at the Reference anchors during calibration (subscript 0); used only by `CALIBRATION`.
_ANCHOR_NAMES = ("a1_0", "a2a_n0", "y12_0", "x7_0", "Mr0", "Cy0", "Mp0", "r0", "t_k", "t_end")
_INVENTORY: Optional[Dict[str, str]] = None


def inventory() -> Dict[str, str]:
    """LaTeX string -> engine name for every symbol that can appear in an equation, relation or term."""
    global _INVENTORY
    if _INVENTORY is None:
        inv: Dict[str, str] = {}
        for name in [*REGISTRY, *STATE_NAMES, *_algebraic_names(), *_DERIVED_CONSTANTS, *_EXTRA_NAMES, *_ANCHOR_NAMES]:
            inv.setdefault(latex_of(name), name)
        inv[r"\varepsilon(t)"] = "eps"  # the pulse indicator written with its argument
        _INVENTORY = inv
    return _INVENTORY


def symbols_in(tex: str) -> List[str]:
    """Engine names of the symbols in a LaTeX expression, in order of appearance (control words and digits are skipped).
    Longest match first, so `K_{\\mathrm{CaD}}` is one symbol and not `K` plus `D`."""
    inv = inventory()
    keys = sorted(inv, key=len, reverse=True)
    out, i = [], 0
    while i < len(tex):
        hit = next((k for k in keys if tex.startswith(k, i)), None)
        if hit is not None:
            out.append(inv[hit])
            i += len(hit)
        elif tex[i] == "\\":
            m = re.match(r"\\[A-Za-z]+|\\.", tex[i:])
            i += len(m.group(0))
        else:
            i += 1
    return out


POSITIVE_PART = r"[x]_+ = \frac{x^2}{x + \epsilon_s}\ \ (x > 0),\qquad [x]_+ = 0\ \ (x \le 0)"

#: Reference calibration (`baseline.calibrate_reference`): the anchors are IMPOSED (Nu0 = Ad0 = 1, N1_0 = N2_0 = N_base_ref, the
#: other states at their no-input values), every occupancy is then an explicit number, and the derived constants are solved so the
#: no-input system rests exactly there. Each entry is verified numerically against the engine's calibrated values in
#: tests/test_foundations.py. Mr_0 and Cy_0 are not written here: they are the equilibrium of E6-E7 at the anchors.
CALIBRATION_ANCHORS: Dict[str, str] = {
    "a1_0": r"a_{1,0} = \frac{1}{K_{\mathrm{A1}} + 1}",
    "a2a_n0": r"a_{\mathrm{A2A},n,0} = \frac{1}{K_{\mathrm{A2A}} + 1}",
    "y12_0": r"y_{12,0} = \frac{1}{K_{12} + 1}",
    "x7_0": r"x_{7,0} = \frac{1}{K_7^2 + 1}",
    "r0": r"r_0 = 1 - \varepsilon_{\mathrm{pre}}\,a_{1,0}",
    "Mp0": r"\mathrm{Mp}_0 = s_M\,y_{12,0}\,(1 - \nu\,\mathrm{Mr}_0)",
    "Cy0": r"\mathrm{Cy}_0 = \frac{q_M\,\mathrm{Mr}_0}{k_C}",
}
#: Mr_0 is the root in (0, 1) of E6 at rest (S = 0, Gamma = 1, Cy = Cy_0); the engine solves the equivalent quadratic in closed form.
MR0_CONDITION = (r"(1 - \mathrm{Mr}_0)\,\Big(k_{\mathrm{X7}}\,x_{7,0} + k_{\mathrm{Cy}}\,\frac{\mathrm{Cy}_0}{K_c + \mathrm{Cy}_0}\Big) = "
                 r"k_{\mathrm{off}}\,\mathrm{Mr}_0")
CALIBRATION: Dict[str, str] = {
    "s_G": r"s_G = \frac{\frac{V_G}{K_G + 1} + k_G}{r_0}",
    "a_0": r"a_0 = k_T + k_E\,(1 + \varepsilon_M\,\mathrm{Mp}_0) - a_N\,N^{\mathrm{ref}}_{\mathrm{base}}",
    "a_Ad0": r"a_{\mathrm{Ad0}} = (1 - f_{\mathrm{conv}})\,k_{\mathrm{Ad}}",
    "xi": r"\xi = \frac{f_{\mathrm{conv}}\,k_{\mathrm{Ad}}}{k_E\,(1 + \varepsilon_M\,\mathrm{Mp}_0)}",
    "theta1": r"\theta_1 = r_0 - \varepsilon_{\mathrm{A1}}\,a_{1,0} - \frac{1}{\kappa_N}\ln\frac{N^{\mathrm{ref}}_{\mathrm{base}}}{1 - N^{\mathrm{ref}}_{\mathrm{base}}}",
    "theta2": r"\theta_2 = r_0 - \varepsilon_{\mathrm{A1}}\,a_{1,0} + \varepsilon_{\mathrm{A2A}}\,a_{\mathrm{A2A},n,0} - \frac{1}{\kappa_N}\ln\frac{N^{\mathrm{ref}}_{\mathrm{base}}}{1 - N^{\mathrm{ref}}_{\mathrm{base}}}",
    "a2a_m0_ref": r"a^{\mathrm{ref}}_{\mathrm{A2A},m,0} = \frac{1}{K_{\mathrm{A2A},m} + 1}",
    "c0_ref": r"c_0^{\mathrm{ref}} = \frac{\mathrm{Cy}_0}{K_c + \mathrm{Cy}_0}",
}
#: The protocol input (`protocol.build_segments` / `protocol.eps_at`); verified against the engine's segments in the tests.
INPUT_FUNCTION: Dict[str, str] = {
    "eps": r"\varepsilon(t) = \begin{cases} 1, & t_k \le t < t_k + \tau_p \ \text{ for some } k = 1, \ldots, n \\ 0, & \text{otherwise} \end{cases}",
    "t_k": r"t_k = t_{\mathrm{lead}} + (k - 1)\,T_{\mathrm{int}}",
    "t_end": r"t_{\mathrm{end}} = t_{\mathrm{lead}} + (n - 1)\,T_{\mathrm{int}} + \tau_p + T_{\mathrm{rec}}",
}


def full_equation(eid: str) -> str:
    """Equation `eid` followed by the definitions of the helper quantities it uses (`,\\qquad`-separated), as LaTeX."""
    return r",\qquad ".join([EQUATIONS[eid], *EQUATION_HELPERS.get(eid, {}).values()])


def full_relation(name: str) -> Optional[str]:
    """Relation of an algebraic quantity followed by the helpers it uses, as LaTeX."""
    if name not in RELATIONS:
        return None
    return r",\qquad ".join([RELATIONS[name], *RELATION_HELPERS.get(name, {}).values()])


def equation_of(name: str) -> Optional[str]:
    """Defining equation (state) or relation (algebraic quantity) of a variable, with its helper definitions, as LaTeX
    without `$`."""
    if name in EQUATION_OF_STATE:
        return full_equation(EQUATION_OF_STATE[name])
    return full_relation(name)


def display(*lines: str) -> str:
    """Aligned multi-line display equation (`$$ ... $$`): lines are aligned at their first `=`."""
    out = []
    for ln in lines:
        k = ln.find("=")
        out.append(ln if k < 0 else ln[:k] + "&" + ln[k:])
    return "$$\\begin{aligned}" + r" \\[0.55em] ".join(out) + "\\end{aligned}$$"


# ------------------------------------------------------------------------------------------------ units
_UNITS = {"1/h": r"$\mathrm{h}^{-1}$", "x baseline": r"$\times$ baseline", "x Reference baseline": r"$\times$ Reference baseline",
          "fraction (0-1)": r"fraction ($0$–$1$)", "-": "dimensionless"}


def unit(u) -> str:
    """Unit or normalization label as typeset text."""
    if u is None or u == "":
        return "dimensionless"
    return _UNITS.get(str(u), str(u))


# ------------------------------------------------------------------------------------------------ prose rendering
_MATH = re.compile(r"\$\$.+?\$\$|\$.+?\$|`[^`]*`|</?[A-Za-z][^>\n]*>", re.S)  # spans that must never be rewritten
_TOKEN = re.compile(r"\[\[([A-Za-z0-9_]+)\]\]")
_AUTO_NAMES: Optional[re.Pattern] = None


def _auto_pattern() -> re.Pattern:
    """Bare identifiers safe to typeset inside prose: names with an underscore or a digit suffix, plus the multi-letter
    state symbols. Single letters (A, D, G ...) are deliberately excluded."""
    global _AUTO_NAMES
    if _AUTO_NAMES is None:
        names = {n for n in list(REGISTRY) + list(STATE_NAMES) + list(_algebraic_names()) + list(_SPECIAL)
                 if len(n) > 1 and (("_" in n) or re.search(r"[A-Za-z]\d+$", n) or n in ("Ca", "Nu", "Ad", "Mr", "Cy", "Mp"))}
        names -= {"lead_in", "x", "s_x", "N_base_ref"}
        names |= {"S_hat", "c_hat", "s_x", "K_7"}
        _AUTO_NAMES = re.compile(r"(?<![\w$\\])(" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")(?![\w$])")
    return _AUTO_NAMES


_OPS = [(re.compile(r"\s->\s"), r" $\\rightarrow$ "), (re.compile(r"\s<=\s"), r" $\\le$ "), (re.compile(r"\s>=\s"), r" $\\ge$ ")]


_WJ = "\u2060"  # WORD JOINER: forbids a line break on either side, so "(" and ")" cannot be stranded beside a formula
_OPEN = re.compile(r"([(\[])(\$(?!\$)[^$\n]+?\$)")
_CLOSE = re.compile(r"((?<!\$)\$[^$\n]+?\$)([)\],.;])")
_EQ_OPEN = '<div class="na-eq">'


def glue(text: str) -> str:
    """Keep opening/closing punctuation attached to the typeset expression next to it (idempotent). A formula is an
    unbreakable box, so without this a ")" can wrap onto a line of its own: `Number of pulses ($n$` / `)`."""
    if not text or "$" not in text:
        return text
    text = _OPEN.sub(lambda m: m.group(1) + _WJ + m.group(2), text)
    return _CLOSE.sub(lambda m: m.group(1) + _WJ + m.group(2), text)


def render(text: str, block: bool = True, original: bool = False) -> str:
    """Typeset a prose string: `[[name]]` tokens and bare engine identifiers become KaTeX; operators such as `->` become
    symbols. Existing `$...$`, `$$...$$`, code spans and HTML tags are left exactly as they are (idempotent).
    A display equation (`$$...$$`) is placed in its own `<div class="na-eq">` paragraph (`block=True`), which the stylesheet
    makes horizontally scrollable on narrow screens; table cells pass `block=False` (no paragraphs inside a cell).
    `original=True` typesets tokens in the original equation notation instead of display names (text that quotes where a
    symbol enters an equation)."""
    if not text:
        return text

    def one(chunk: str) -> str:
        # one pass: a `[[name]]` token or a bare identifier is typeset exactly once, never twice
        pat = re.compile(r"\[\[([A-Za-z0-9_]+)\]\]|" + _auto_pattern().pattern)
        sym = original_inline if original else inline
        chunk = pat.sub(lambda m: sym(m.group(1) or m.group(2)), chunk)
        for rx, rep in _OPS:
            chunk = rx.sub(rep, chunk)
        return chunk

    out, last = [], 0
    for m in _MATH.finditer(text):
        out.append(one(text[last:m.start()]))
        if m.group(0).startswith("$$") and block:
            already = text[:m.start()].rstrip().endswith(_EQ_OPEN)
            noted = text[m.end():].lstrip().startswith(_NOTE_OPEN)
            note = alias_note(m.group(0))
            note = f"{_NOTE_OPEN}\n\n{note}\n\n</div>\n\n" if note and not noted else ""
            out.append("\n\n" + m.group(0) + "\n\n" + note if already else f"\n\n{_EQ_OPEN}\n\n{m.group(0)}\n\n{note}</div>\n\n")
        elif m.group(0).startswith("$$"):
            out.append(m.group(0))
        else:
            out.append(m.group(0))
        last = m.end()
    out.append(one(text[last:]))
    res = glue("".join(out))
    return re.sub(r"\n{3,}", "\n\n", res).strip("\n") if "$$" in text else res


# ------------------------------------------------------------------------------------------------ Plotly rich text
_ACCENT = {"bar": "\u0304", "hat": "\u0302", "tilde": "\u0303"}
_GREEK_UNICODE = {r"\tau": "τ", r"\varphi": "φ", r"\eta": "η", r"\kappa": "κ", r"\lambda": "λ", r"\psi": "ψ", r"\rho": "ρ",
                  r"\gamma": "γ", r"\sigma": "σ", r"\nu": "ν", r"\zeta": "ζ", r"\beta": "β", r"\omega": "ω",
                  r"\varepsilon": "ε", r"\epsilon": "ε", r"\iota": "ι", r"\mu": "μ", r"\xi": "ξ", r"\theta": "θ", r"\alpha": "α",
                  r"\delta": "δ", r"\Gamma": "Γ", r"\Delta": "Δ"}
_SYM_UNICODE = {r"\times": "×", r"\cdot": "·", r"\le": "≤", r"\ge": "≥", r"\rightarrow": "→", r"\max": "max", r"\min": "min",
                r"\,": " ", r"\;": " ", r"\ ": " ", r"\quad": "  ", r"\qquad": "    ", r"\!": "", r"\Delta": "Δ"}


def _group(s: str, i: int):
    """Return (content, next_index) of the brace group or single token starting at s[i]."""
    if i >= len(s):
        return "", i
    if s[i] == "{":
        depth, j = 1, i + 1
        while j < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            j += 1
        return s[i + 1:j - 1], j
    if s[i] == "\\":
        m = re.match(r"\\[A-Za-z]+|\\.", s[i:])
        return m.group(0), i + len(m.group(0))
    return s[i], i + 1


def tex_to_html(tex: str, italic: bool = True) -> str:
    """The LaTeX subset used in this app as Plotly rich text (<i>, <sub>, <sup>, Greek and accent characters)."""
    out, i = [], 0
    while i < len(tex):
        c = tex[i]
        if c == "\\":
            m = re.match(r"\\[A-Za-z]+|\\.", tex[i:])
            cmd = m.group(0)
            i += len(cmd)
            if cmd in ("\\mathrm", "\\operatorname"):
                body, i = _group(tex, i)
                out.append(tex_to_html(body, italic=False))
            elif cmd in ("\\bar", "\\hat", "\\tilde"):
                body, i = _group(tex, i)
                letter = body.strip()
                if len(letter) == 1 and letter.isalpha():
                    out.append(f"<i>{letter + _ACCENT[cmd[1:]]}</i>" if italic else letter + _ACCENT[cmd[1:]])
                else:
                    out.append(tex_to_html(body, italic))
            elif cmd in ("\\frac", "\\dfrac", "\\tfrac"):
                a, i = _group(tex, i)
                b, i = _group(tex, i)
                out.append("(" + tex_to_html(a, italic) + ")/(" + tex_to_html(b, italic) + ")")
            elif cmd in _GREEK_UNICODE:
                out.append(f"<i>{_GREEK_UNICODE[cmd]}</i>" if italic else _GREEK_UNICODE[cmd])
            elif cmd in _SYM_UNICODE:
                out.append(_SYM_UNICODE[cmd])
            elif cmd in ("\\left", "\\right", "\\big", "\\Big", "\\displaystyle"):
                pass
            elif cmd == "\\_":
                out.append("_")
            else:
                out.append(cmd[1:])
        elif c in "_^":
            body, i = _group(tex, i + 1)
            tag = "sub" if c == "_" else "sup"
            out.append(f"<{tag}>{tex_to_html(body, italic=False if tag == 'sub' and re.fullmatch(r'[0-9,]+', body) else italic)}</{tag}>")
        elif c == "{":
            body, i = _group(tex, i)
            out.append(tex_to_html(body, italic))
        elif c.isalpha() and italic:
            j = i
            while j < len(tex) and tex[j].isalpha():
                j += 1
            out.append(f"<i>{tex[i:j]}</i>" if j - i == 1 else tex[i:j])
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)


def html(name: str) -> str:
    """Rich-text symbol of an engine identifier for Plotly labels (display name where one is defined)."""
    return tex_to_html(label_tex(name))


def rich(text: str) -> str:
    """Typeset prose for Plotly: `$...$` becomes rich text, markdown emphasis is dropped."""
    text = render(text).replace("**", "")
    text = re.sub(r"\$\$(.+?)\$\$|\$(.+?)\$", lambda m: tex_to_html(m.group(1) or m.group(2)), text, flags=re.S)
    return text


def condition_label(record: dict) -> str:
    """Display label of a run's condition built from its reproducibility record (names and values, typeset)."""
    cond = str(record.get("condition", ""))
    if cond.startswith("Reference"):
        return cond
    head = cond.split(":", 1)[0]
    bits: List[str] = []
    if record.get("M_bias"):
        bits.append(f"${latex_of('M_bias')} = {record['M_bias']:+g}$")
    for k, v in sorted((record.get("model_overrides") or {}).items()):
        bits.append(f"${label_tex(k)} = {v:.4g}$")
    return head + (": " + ", ".join(bits) if bits else "")

"""Registry of the engine's individual equation terms: the 37 named contributions that `equations.rhs_terms` returns.

Each `Term` keeps the engine's own identifier (`E4:ectonucleotidase` = equation E4, term `ectonucleotidase`) and adds
  * `latex`  the term as typeset mathematics, written to be EXACTLY the quantity `rhs_terms` returns (signed, so a loss term
             starts with a minus sign) and verified numerically against the engine by `tests/test_equation_terms.py`;
  * `destination`, `sources`, `parameters`, `derived_constants`, `mediators`: not typed by hand but read from the LaTeX itself
             (every symbol resolves through `mathtext.symbols_in`; algebraic quantities such as the mean activity N-bar are
             expanded through their own relations), and checked against numerical perturbations of the engine;
  * `switch` / `disabled_sources`: the contested parameters (`rho_A`, `psi2`, `gamma_A2A`, `iota_C`) that are 0 in the frozen
             Reference and therefore switch a term, or one dependency of a term, off;
  * `role` (the term's mathematical contribution) and `evidence` / `interpretation` (taken from the evidence registry, never
             invented: a term without a registry entry says so).
Nothing here computes a model quantity; the registry only DESCRIBES the engine, so the dependency graph, the mechanism pages
and the tooltips can all be built from one verified source.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
from . import evidence as EV
from . import mathtext as MT
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

STATE_OF_EQUATION = {e: s for s, e in EQUATION_OF_STATE.items()}
#: Condition-specific constants that the engine takes from the condition's own no-input baseline (not parameters).
BASELINE_CONSTANTS = ("N1_base", "N2_base")


@dataclass(frozen=True)
class Term:
    equation: str                 # "E4"
    engine_term: str              # "ectonucleotidase": the exact key in rhs_terms["E4"]
    latex: str                    # the signed term, KaTeX without `$`
    effect: str                   # "+" adds to the destination, "-" removes from it, "±" has no fixed sign
    role: str                     # its mathematical contribution (prose with `[[symbol]]` tokens)
    switch: Optional[str] = None  # a parameter that is 0 in the frozen Reference and makes the whole term 0
    disabled_sources: Tuple[Tuple[str, str], ...] = ()  # (state, switch): dependence that is 0 at the frozen defaults

    # ---- identity
    @property
    def id(self) -> str:
        return f"{self.equation}:{self.engine_term}"

    @property
    def destination(self) -> str:
        return STATE_OF_EQUATION[self.equation]

    # ---- what the LaTeX contains (read, not typed)
    @property
    def direct(self) -> Tuple[str, ...]:
        return tuple(dict.fromkeys(MT.symbols_in(self.latex)))

    @property
    def _closure(self) -> "Closure":
        return _closure(self.id)

    @property
    def mediators(self) -> Tuple[str, ...]:
        """Algebraic quantities written in the term (N-bar, x_7, g_C ...): the engine computes them from the states."""
        return tuple(n for n in self.direct if n not in STATE_NAMES and n not in REGISTRY and n not in MT._DERIVED_CONSTANTS
                     and n not in BASELINE_CONSTANTS and n != "eps")

    @property
    def direct_parameters(self) -> Tuple[str, ...]:
        return tuple(n for n in self.direct if n in REGISTRY)

    @property
    def sources(self) -> Tuple[str, ...]:
        """States whose value the term depends on, directly or through algebraic quantities (structural: the dependence
        exists in the equations even where a switched-off parameter currently multiplies it by 0)."""
        return self._closure.states

    @property
    def parameters(self) -> Tuple[str, ...]:
        """Registry parameters the term depends on, directly or through algebraic quantities (protocol input `A` included)."""
        return self._closure.parameters

    @property
    def derived_constants(self) -> Tuple[str, ...]:
        """Constants derived once at the Reference calibration (`state.Derived`) that the term uses."""
        return self._closure.derived

    @property
    def driven_by_input(self) -> bool:
        """True when the pulse indicator eps(t) enters the term (directly or through the cortical drive u)."""
        return self._closure.input

    # ---- status under the frozen Reference defaults
    @property
    def active(self) -> bool:
        return self.switch is None or float(REGISTRY[self.switch].default) != 0.0

    @property
    def active_sources(self) -> Tuple[str, ...]:
        """Sources that actually influence the term at the frozen defaults (none if the whole term is switched off)."""
        if not self.active:
            return ()
        off = {s for s, sw in self.disabled_sources if float(REGISTRY[sw].default) == 0.0}
        return tuple(s for s in self.sources if s not in off)

    @property
    def status(self) -> str:
        if self.active:
            return "active"
        return f"disabled at the frozen defaults ({self.switch} = {REGISTRY[self.switch].default:g})"

    # ---- evidence (from the registry, verbatim)
    @property
    def evidence(self) -> List[Dict[str, str]]:
        return EV.rows_for(self.equation, set(self.parameters))

    @property
    def interpretation(self) -> str:
        rows = self.evidence
        if not rows:
            return "No dedicated evidence-registry entry: this is a purely mathematical term of the model."
        statuses = sorted({r["source_status"] for r in rows})
        parts = [f"{r['id']}: {r['claim'].rstrip('.')} ({r['literature_assessment'].replace('_', ' ')})" for r in rows]
        return (f"Evidence registry (value status exploratory; source status {', '.join(statuses)}): " + "; ".join(parts) + ".")

    @property
    def typeset(self) -> str:
        """`$...$` for a markdown cell or caption."""
        return f"${self.latex}$"

    @property
    def role_text(self) -> str:
        return MT.render(self.role)


@dataclass(frozen=True)
class Closure:
    states: Tuple[str, ...]
    parameters: Tuple[str, ...]
    derived: Tuple[str, ...]
    algebraics: Tuple[str, ...]
    input: bool


def _definition_symbols(name: str) -> List[str]:
    """Symbols that algebraic quantity / helper `name` is computed from, read from its LaTeX definition."""
    if name in MT.PROPERTY_PARAMETERS:
        return [p for p in MT.PROPERTY_PARAMETERS[name] if p in REGISTRY]
    if name in ("tau_W1", "tau_W2"):
        return ["inv_" + name]
    defs = []
    if name in MT.RELATIONS:
        defs.append(MT.RELATIONS[name])
    for helper in {**{k: v for d in MT.EQUATION_HELPERS.values() for k, v in d.items()}}.items():
        if helper[0] == name:
            defs.append(helper[1])
    for rel, helpers in MT.RELATION_HELPERS.items():
        if name in helpers:
            defs.append(helpers[name])
    out: List[str] = []
    for tex in defs:
        rhs = tex.split("=", 1)[1]
        out += [n for n in MT.symbols_in(rhs) if n != name]
    return out


@lru_cache(maxsize=None)
def _closure(term_id: str) -> Closure:
    term = TERMS[term_id]
    states, params, derived, algebraics, seen = set(), set(), set(), set(), set()
    inputs = False
    stack = list(MT.symbols_in(term.latex))
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if n in STATE_NAMES:
            states.add(n)
        elif n == "eps":
            inputs = True
        elif n in BASELINE_CONSTANTS:
            continue
        elif n in MT._DERIVED_CONSTANTS:
            derived.add(n)
        elif n in REGISTRY:
            params.add(n)
        else:
            algebraics.add(n)
            deps = _definition_symbols(n)
            if n not in MT.PROPERTY_PARAMETERS and n not in ("tau_W1", "tau_W2") and not deps:
                raise KeyError(f"term {term_id}: no definition found for {n!r}")
            stack.extend(deps)
    if "K_A2A_m" in params:                      # K_A2A_m = None means "use K_A2A" (`Params.K_A2A_m_eff`)
        params.add("K_A2A")
    order = lambda items, ref: tuple(x for x in ref if x in items)  # noqa: E731
    return Closure(states=order(states, STATE_NAMES), parameters=tuple(sorted(params)), derived=tuple(sorted(derived)),
                   algebraics=tuple(sorted(algebraics)), input=inputs)


def _t(eq, name, latex, effect, role, switch=None, disabled=()):
    return Term(eq, name, latex, effect, role, switch, tuple(disabled))


_TERMS = (
    # ---- E1 dopamine
    _t("E1", "target", r"\dfrac{1 + A\,\varepsilon(t)}{\tau_D}", "+",
       "Input of the first-order dopamine filter: drives [[D]] toward $1 + A\\,\\varepsilon(t)$, i.e. toward $1 + A$ while a pulse is on."),
    _t("E1", "relax", r"-\dfrac{D}{\tau_D}", "-", "Relaxation of [[D]] at rate $1/\\tau_D$ (with the input term it forms the filter)."),
    # ---- E2 glutamate
    _t("E2", "release", r"s_G\,r", "+",
       "Glutamate release, scaled by the release drive [[r]] (cortical drive reduced by A1 occupancy [[a1]])."),
    _t("E2", "uptake", r"-\dfrac{V_G\,U\,G}{K_G + G}", "-",
       "Saturable (Michaelis–Menten) astrocytic uptake with capacity $V_G\\,U$; removes [[G]]."),
    _t("E2", "other_loss", r"-k_G\,G", "-", "Linear loss of glutamate by routes other than astrocytic uptake."),
    # ---- E3 astrocytic calcium
    _t("E3", "relax", r"-\dfrac{\mathrm{Ca}}{\tau_{\mathrm{Ca}}}", "-", "Relaxation of [[Ca]] toward $0$ with time constant [[tau_Ca]]."),
    _t("E3", "dopamine_drive", r"\dfrac{\varphi_{\mathrm{Ca}}\,w_D}{\tau_{\mathrm{Ca}}}\,\dfrac{\tilde{d}}{K_{\mathrm{CaD}} + \tilde{d}}", "+",
       "Saturating drive of [[Ca]] by the dopamine elevation [[d_tilde]], weight [[w_D]], gain [[phi_Ca]]."),
    _t("E3", "glutamate_drive", r"\dfrac{\varphi_{\mathrm{Ca}}\,(1 - w_D)}{\tau_{\mathrm{Ca}}}\,\dfrac{\tilde{g}}{K_{\mathrm{CaG}} + \tilde{g}}", "+",
       "Saturating drive of [[Ca]] by the glutamate elevation [[g_tilde]], weight $1 - w_D$, gain [[phi_Ca]]."),
    # ---- E4 nucleotides
    _t("E4", "tonic_a0", r"a_0", "+", "Constant tonic nucleotide release (a derived constant that anchors the Reference baseline $\\mathrm{Nu}_0 = 1$)."),
    _t("E4", "activity_release", r"a_N\,\bar{N}", "+", "Nucleotide release proportional to the mean population activity [[Nbar]]."),
    _t("E4", "astro_release_rhoA", r"\rho_A\,\mathrm{Ca}", "+",
       "Astrocytic calcium-to-nucleotide release. Contested coupling: [[rho_A]] $= 0$ in the frozen Reference, so the term is identically zero "
       "and [[Ca]] has no downstream effect.", switch="rho_A"),
    _t("E4", "stress_efflux", r"a_S\,\hat{S}", "+", "Stress-linked nucleotide efflux, proportional to the saturating stress [[S_hat]]."),
    _t("E4", "loss_kT", r"-k_T\,\mathrm{Nu}", "-", "Linear loss of nucleotide."),
    _t("E4", "ectonucleotidase", r"-k_E\,(1 + \varepsilon_M\,\mathrm{Mp})\,\mathrm{Nu}", "-",
       "Ectonucleotidase conversion of nucleotide to adenosine at rate [[k_E]], boosted by microglial sensing engagement [[Mp]]."),
    # ---- E5 adenosine
    _t("E5", "tonic_aAd0", r"a_{\mathrm{Ad0}}", "+", "Constant tonic adenosine release (a derived constant that anchors $\\mathrm{Ad}_0 = 1$)."),
    _t("E5", "conversion", r"\xi\,k_E\,(1 + \varepsilon_M\,\mathrm{Mp})\,\mathrm{Nu}", "+",
       "Adenosine produced from the converted nucleotide, with yield [[xi]] (the same flux that leaves [[Nu]] in E4)."),
    _t("E5", "clearance", r"-k_{\mathrm{Ad}}\,\mathrm{Ad}", "-", "Linear adenosine clearance."),
    # ---- E6 microglia
    _t("E6", "activation", r"(1 - \mathrm{Mr})\,\big(k_{\mathrm{X7}}\,x_7 + k_{\mathrm{Cy}}\,\hat{c} + k_{\mathrm{MS}}\,\hat{S}\big)\,\Gamma", "+",
       "Activation of microglial reactivity by P2X7-type activation [[x7]], cytokine feedback [[c_hat]] and stress [[S_hat]], limited by "
       "$1 - \\mathrm{Mr}$ and modulated by [[Gamma]].", disabled=(("Ad", "gamma_A2A"),)),
    _t("E6", "decay", r"-k_{\mathrm{off}}\,\mathrm{Mr}", "-", "Linear decay of reactivity back toward rest."),
    # ---- E7 cytokine
    _t("E7", "production", r"q_M\,\mathrm{Mr}", "+", "Cytokine production proportional to microglial reactivity [[Mr]]."),
    _t("E7", "clearance", r"-k_C\,\mathrm{Cy}", "-", "Linear cytokine clearance."),
    # ---- E8 uptake capacity
    _t("E8", "recovery", r"\dfrac{1 - U}{\tau_U}", "±", "Relaxation of the uptake capacity [[U]] toward its resting value $1$ with time constant [[tau_U]]."),
    _t("E8", "adaptive_up", r"k_{\mathrm{UG}}\,[G - G_a]_+\,(U_{\max} - U)", "+",
       "Adaptive upregulation of [[U]] toward [[U_max]] while glutamate exceeds the threshold [[G_a]]."),
    _t("E8", "cytokine_suppression", r"-U\,k_{\mathrm{UC}}\,[\hat{c} - c_0^{\mathrm{ref}}]_+", "-",
       "Suppression of [[U]] by the cytokine signal [[c_hat]] above its Reference level."),
    _t("E8", "exposure_suppression", r"-U\,k_{\mathrm{UD}}\,\dfrac{\tilde{d}}{K_{\mathrm{UD}} + \tilde{d}}", "-",
       "Suppression of [[U]] by dopamine exposure through the saturating function $H_D$."),
    # ---- E9 / E10 synaptic strength
    _t("E9", "potentiation", r"\eta_1\,g_C\,P_1\,(W_{\max} - W_1)", "+",
       "Potentiation of [[W1]] toward [[W_max]], gated by the potentiation drive [[P1]] and the plasticity gain [[g_C]].",
       disabled=(("Cy", "iota_C"),)),
    _t("E9", "depression", r"-\eta_1\,g_C\,Q_1\,(W_1 - W_{\min})", "-",
       "Depression of [[W1]] toward [[W_min]], gated by the depression drive [[Q1]] and [[g_C]].", disabled=(("Cy", "iota_C"),)),
    _t("E9", "recovery", r"-\dfrac{W_1 - 1}{\tau_{W_1}}", "±", "Slow relaxation of [[W1]] toward its resting value $1$.") ,
    _t("E10", "potentiation", r"\eta_2\,g_C\,P_2\,(W_{\max} - W_2)", "+",
       "Potentiation of [[W2]] gated by [[P2]] $= \\psi_2\\,e_2\\,(1 - s_{\\mathrm{DA}})$. Contested: [[psi2]] $= 0$ in the frozen Reference, so the "
       "term is identically zero.", switch="psi2", disabled=(("Cy", "iota_C"),)),
    _t("E10", "depression", r"-\eta_2\,g_C\,Q_2\,(W_2 - W_{\min})", "-",
       "Depression of [[W2]] toward [[W_min]], gated by [[Q2]] (D2 activity together with a dopamine rise) and [[g_C]].",
       disabled=(("Cy", "iota_C"),)),
    _t("E10", "recovery", r"-\dfrac{W_2 - 1}{\tau_{W_2}}", "±", "Slow relaxation of [[W2]] toward its resting value $1$."),
    # ---- E11 stress
    _t("E11", "glutamate", r"\sigma_G\,[G - G_S]_+", "+", "Stress input while glutamate exceeds the threshold [[G_S]]."),
    _t("E11", "activity", r"\sigma_N\,[\bar{N} - N_S]_+", "+", "Stress input while the mean activity [[Nbar]] exceeds the threshold [[N_S]]."),
    _t("E11", "cytokine", r"\sigma_C\,[\mathrm{Cy} - C_S]_+", "+", "Stress input while the cytokine level exceeds the threshold [[C_S]]."),
    _t("E11", "repair", r"-\kappa_0\,R\,S", "-", "Repair of accumulated stress, proportional to the reserve [[R]] and to [[S]]."),
    # ---- E12 reserve
    _t("E12", "refill", r"k_{\mathrm{Rg}}\,(1 - R)", "+", "Refill of the repair reserve [[R]] toward $1$."),
    _t("E12", "use", r"-k_{\mathrm{Ru}}\,\hat{S}\,R", "-", "Consumption of the reserve in proportion to the saturating stress [[S_hat]] and to [[R]]."),
)
TERMS: Dict[str, Term] = {t.id: t for t in _TERMS}


def terms_of(equation: str) -> Tuple[Term, ...]:
    return tuple(t for t in _TERMS if t.equation == equation)


def edges(include_inactive: bool = True) -> List[dict]:
    """State-to-state dependencies implied by the terms: one record per (source state, term). `active` is True when the
    dependence is non-zero at the frozen defaults; the structural edges that a switched-off parameter silences are marked
    inactive and name the switch."""
    out = []
    for t in _TERMS:
        off = {s: sw for s, sw in t.disabled_sources}
        act = set(t.active_sources)
        for s in t.sources:
            if s == t.destination:
                continue
            active = s in act
            if not active and not include_inactive:
                continue
            out.append({"source": s, "destination": t.destination, "term": t.id, "active": active,
                        "switch": t.switch if not t.active else off.get(s)})
    return out

"""Verified, human-readable guide for every adjustable parameter.

Single source of the friendly names, biological categories, and increase/decrease effects used by Explore Mode and the
Tutorial. Every fact here was checked against the engine during the Phase 1 audit:
  * `symbol`, `unit`, `default`, bounds come from `neuroadapt_model.registry.REGISTRY` at runtime (never hard-coded here).
  * `equation` is the equation/term where the symbol actually appears in `equations.py` / `algebra.py`.
  * `increase` / `decrease` describe the DIRECT effect on the model variable, read from the sign of the term in the ODE;
    they are mathematical statements about this model, not biological claims.
  * `evidence` is taken from the evidence registry's `parameter_value_status` / `literature_assessment`; parameters with
    no dedicated evidence row are marked exploratory with that gap stated (do not invent a status).
Abstract parameters (M_bias) get no biological interpretation.

Biological categories (Phase 3) use only groupings that exist in the model:
  1 Dopamine signaling & stimulation   2 Glutamate signaling & astrocytic regulation
  3 Neuronal activity & circuit dynamics   4 Neuroimmune signaling   5 Recovery & adaptation
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, Optional, Tuple

from . import engine_bridge as eb  # noqa: F401  (engine on sys.path)
from . import equation_terms as ET
from . import evidence as EV
from . import mathtext as MT
from neuroadapt_model.registry import REGISTRY  # noqa: E402

CATEGORIES = (
    "Dopamine signaling & stimulation",
    "Glutamate signaling & astrocytic regulation",
    "Neuronal activity & circuit dynamics",
    "Neuroimmune signaling",
    "Recovery & adaptation",
)


@dataclass(frozen=True)
class ParamGuide:
    param: str  # engine/registry symbol
    name: str  # plain-language name (verified against the registry description)
    category: str
    kind: str  # 'protocol' | 'model' | 'bias'
    equation: str  # where the symbol enters the model (verified in source)
    represents: str  # what it represents (no invented biology)
    increase: str  # direct model effect of increasing it
    decrease: str  # direct model effect of decreasing it
    limitation: str = ""

    def __post_init__(self):
        # typeset once at construction: `[[symbol]]` tokens and bare identifiers become KaTeX (idempotent)
        for f in ("equation", "represents", "increase", "decrease", "limitation"):
            # `equation` quotes where the symbol enters the model, so it keeps the original equation notation
            object.__setattr__(self, f, MT.render(getattr(self, f), original=(f == "equation")))
    # ---- live facts pulled from the registry so they cannot drift ----
    @property
    def symbol(self) -> str:
        """Engine identifier (e.g. 'tau_p'). Use `.sym` / `MT.inline` for anything shown to a user."""
        return self.param

    @property
    def sym(self) -> str:
        """The symbol as inline KaTeX, e.g. '$\\tau_p$'."""
        return MT.inline(self.param)

    @property
    def unit(self) -> str:
        u = REGISTRY[self.param].unit
        return "dimensionless" if u in ("-", "", None) else u

    @property
    def default(self) -> float:
        return float(REGISTRY[self.param].default)

    @property
    def bounds(self) -> Tuple[float, float]:
        lo, hi = REGISTRY[self.param].sample_range
        return float(lo), float(hi)

    @property
    def is_int(self) -> bool:
        return bool(REGISTRY[self.param].is_int)


# --------------------------------------------------------------------------- evidence status (read, never invented)
@lru_cache(maxsize=1)
def _evidence() -> Dict[str, Dict[str, str]]:
    out: Dict[str, Dict[str, str]] = {}
    for r in EV.rows():                      # one reader of evidence/registry.csv for the whole app (read-only)
        for sym in r["parameter_symbols"].split(";"):
            sym = sym.strip()
            if sym and sym != "none":
                out[sym] = {"value_status": r.get("parameter_value_status", ""),
                            "assessment": r.get("literature_assessment", "")}
    return out


def evidence_status(param: str) -> str:
    """One-line, honest status string. Every registered value is exploratory; add the literature assessment if present."""
    ev = _evidence().get(param)
    if not ev:
        return "exploratory (no dedicated evidence-registry entry)"
    base = ev["value_status"] or "exploratory"
    assess = ev["assessment"]
    return f"{base}; literature assessment: {assess.replace('_', ' ')}" if assess else base  # codes shown as words


# --------------------------------------------------------------------------- the guide (facts verified in audit)
# The mathematics quoted in the `equation` fragments is NOT retyped here: whole terms, helpers and relations are taken from the
# single typeset source (`mathtext`, `equation_terms`), so they cannot drift from the engine-verified equations;
# tests/test_app_math.py checks that every remaining fragment is an exact piece of one of them.
def _term(term_id: str) -> str:
    """A whole engine term as inline math, e.g. `$-\\dfrac{V_G U G}{K_G + G}$`."""
    return "$" + ET.TERMS[term_id].latex.replace(r"\frac", r"\dfrac") + "$"
def _tex(tex: str) -> str:
    return "$" + tex.replace(r"\frac", r"\dfrac") + "$"
def _plasticity(i: int) -> str:
    """The plasticity bracket of E9 (i = 1) / E10 (i = 2); it is a literal piece of `MT.EQUATIONS`, checked by the tests."""
    return (f"$\\eta_{i}\\,g_C\\,\\big[P_{i}\\,(W_{{\\max}} - W_{i}) - Q_{i}\\,(W_{i} - W_{{\\min}})\\big]$")
_GUIDE = (
    # ---- protocol inputs: the repeated dopamine-elevating stimulation ----
    ParamGuide("A", "Dopamine stimulation intensity", CATEGORIES[0], "protocol",
               "equation E1 (dopamine input): $\\displaystyle " + MT.EQUATIONS["E1"] + "$",
               "How far each stimulation pulse raises the dopamine signal above its resting level ($1$).",
               "Each pulse drives the dopamine signal [[D]] toward $1 + A$, a larger transient dopamine elevation.",
               "Smaller dopamine elevation per pulse; at $A = 0$ the pulse train delivers no dopamine rise.",
               "A generic dopamine-elevating input, not a specific drug, dose, or release kinetics."),
    ParamGuide("tau_p", "Stimulation pulse duration", CATEGORIES[0], "protocol",
               "protocol timing: each pulse holds the input on for [[tau_p]] hours (enters E1 through $\\varepsilon(t)$)",
               "How long each individual stimulation pulse stays on.",
               "Longer pulses hold the dopamine input on longer, so more input is delivered per pulse.",
               "Shorter pulses deliver less input per pulse.",
               "Abstract pulse timing, not a pharmacokinetic duration."),
    ParamGuide("n", "Number of stimulation pulses", CATEGORIES[0], "protocol",
               "protocol timing: $n$ pulses spaced by [[T_int]] (enter E1 through $\\varepsilon(t)$)",
               "How many stimulation pulses are delivered in the train.",
               "More pulses deliver more total stimulation over the run.",
               "Fewer pulses; at $n = 1$ it is a single-pulse challenge.",
               "Integer count of abstract pulses."),
    ParamGuide("T_int", "Interval between pulses", CATEGORIES[0], "protocol",
               "protocol timing: onset spacing of the pulse train (enters E1 through $\\varepsilon(t)$)",
               "The time between the start of one pulse and the start of the next.",
               "Longer gaps let the system relax more between pulses.",
               "Shorter gaps stack pulses closer together.",
               "Abstract inter-pulse interval in model hours."),
    ParamGuide("T_rec", "Post-stimulation recovery period", CATEGORIES[4], "protocol",
               "protocol timing: no-input window after the last pulse (sets the simulated horizon)",
               "How long the model is observed with no input after the last pulse, to see whether it returns to baseline.",
               "A longer observation window allows slower recovery to be seen (and more time for a persistent state to confirm).",
               "A shorter window may censor recovery that would have happened later.",
               "An observation window, not a biological timescale."),
    # ---- Glutamate signaling & astrocytic regulation ----
    ParamGuide("V_G", "Astrocytic glutamate uptake capacity", CATEGORIES[1], "model",
               "equation E2 (glutamate): the uptake term " + _term("E2:uptake"),
               "The maximal rate at which astrocytes clear extracellular glutamate.",
               "Faster glutamate clearance, so extracellular glutamate [[G]] falls.",
               "Slower clearance, so extracellular glutamate [[G]] rises.",
               "A lumped single-pool uptake capacity; the Michaelis–Menten form and value are not calibrated."),
    ParamGuide("K_G", "Glutamate uptake half-saturation", CATEGORIES[1], "model",
               "equation E2 (glutamate): the half-saturation in " + _term("E2:uptake"),
               "The glutamate level at which astrocytic uptake runs at half its maximal rate.",
               "Uptake saturates later, so it is less effective at low glutamate and [[G]] tends to rise.",
               "Uptake saturates sooner, so clearance is more effective and [[G]] tends to fall.",
               "Normalized to baseline glutamate, not a concentration."),
    ParamGuide("phi_Ca", "Astrocytic calcium response gain", CATEGORIES[1], "model",
               "equation E3 (astrocytic calcium): scales the calcium drive (the ceiling of $\\mathrm{Ca}$)",
               "How strongly astrocytic calcium responds to dopamine and glutamate drive.",
               "Larger astrocytic calcium excursions.",
               "Smaller calcium excursions; at $\\varphi_{\\mathrm{Ca}} = 0$ the calcium response is abolished.",
               "OBSERVATIONAL: with the contested astrocyte-to-nucleotide coupling off ($\\rho_A = 0$, frozen default), "
               "calcium has no downstream effect, so changing this changes only the $\\mathrm{Ca}$ trace."),
    ParamGuide("tau_Ca", "Astrocytic calcium time constant", CATEGORIES[1], "model",
               "equation E3 (astrocytic calcium): the time constant $\\tau_{\\mathrm{Ca}}$ that divides the whole right-hand side of $\\dfrac{d\\mathrm{Ca}}{dt}$",
               "How quickly astrocytic calcium follows its drive (its response speed).",
               "Slower calcium kinetics (calcium lags its drive more).",
               "Faster calcium kinetics (calcium tracks its drive more tightly).",
               "OBSERVATIONAL (see calcium gain); no downstream effect at $\\rho_A = 0$."),
    # ---- Neuroimmune signaling: purinergic + microglia ----
    ParamGuide("a_N", "Activity-driven nucleotide release", CATEGORIES[3], "model",
               "equation E4 (nucleotides): the release term " + _term("E4:activity_release"),
               "How much extracellular nucleotide (ATP-like signal) neuronal activity releases.",
               "More activity-driven nucleotide release, raising the nucleotide pool [[Nu]].",
               "Less activity-driven release; at $a_N = 0$ activity contributes no nucleotide.",
               "A lumped activity-to-nucleotide gain; not calibrated."),
    ParamGuide("k_E", "Nucleotide-to-adenosine conversion rate", CATEGORIES[3], "model",
               "equations E4/E5 (ectonucleotidase flux): " + _tex(MT.EQUATION_HELPERS["E4"]["J_ect"]),
               "How fast extracellular nucleotides are converted to adenosine.",
               "Faster conversion: lowers nucleotides [[Nu]] and raises adenosine [[Ad]].",
               "Slower conversion: nucleotides accumulate and less adenosine is produced.",
               "Lumps the CD39/CD73 steps into one rate; not calibrated."),
    ParamGuide("k_Ad", "Adenosine clearance rate", CATEGORIES[3], "model",
               "equation E5 (adenosine): the clearance term " + _term("E5:clearance"),
               "How fast extracellular adenosine is removed (transport and metabolism).",
               "Faster clearance, so adenosine [[Ad]] falls.",
               "Slower clearance, so adenosine [[Ad]] rises.",
               "A one-way linear rate; real transport is bidirectional and was not calibrated."),
    ParamGuide("r7", "P2X7/P2Y12 activation-threshold ratio", CATEGORIES[3], "model",
               "P2X7-type activation " + _tex(MT.RELATIONS["x7"]) + " with " + _tex(MT.RELATION_HELPERS["x7"]["K_7"]) + " (algebra), "
               "which enters equation E6 (microglial reactivity)",
               "How much higher the P2X7-type (inflammatory) activation threshold is than the P2Y12-type sensing threshold.",
               "A higher threshold ratio: P2X7-type activation needs more nucleotide, so inflammatory drive is harder to trigger.",
               "A lower ratio: P2X7-type activation triggers more readily.",
               "A NORMALIZED ratio, NOT an experimentally established affinity or concentration; uncalibrated."),
    ParamGuide("s_M", "Microglial nucleotide sensing capacity", CATEGORIES[3], "model",
               "microglial sensing engagement " + _tex(MT.RELATIONS["Mp"]) + " (algebra), which scales "
               "ectonucleotidase conversion in equations E4/E5",
               "How strongly surveilling microglia sense extracellular nucleotides (P2Y12-type).",
               "Stronger sensing engagement [[Mp]] (and, through it, more ectonucleotidase conversion).",
               "Weaker sensing; at $s_M = 0$ microglial sensing engagement is removed.",
               "A lumped sensing capacity; not calibrated."),
    ParamGuide("k_X7", "P2X7-type drive to microglial reactivity", CATEGORIES[3], "model",
               "equation E6 (microglial reactivity): the drive term $k_{\\mathrm{X7}}\\,x_7$",
               "How strongly P2X7-type activation pushes microglia toward the reactive state.",
               "Stronger drive to reactivity, raising microglial reactivity [[Mr]].",
               "Weaker drive; at $k_{\\mathrm{X7}} = 0$ P2X7-type activation does not drive reactivity.",
               "A lumped drive term; not calibrated."),
    ParamGuide("k_Cy", "Cytokine feedback to reactivity", CATEGORIES[3], "model",
               "equation E6 (microglial reactivity): the feedback term $k_{\\mathrm{Cy}}\\,\\hat{c}$",
               "How strongly cytokines feed back to further increase microglial reactivity (a positive loop).",
               "Stronger positive cytokine $\\rightarrow$ reactivity feedback.",
               "Weaker feedback; at $k_{\\mathrm{Cy}} = 0$ cytokines do not reinforce reactivity.",
               "No dedicated evidence-registry entry; a lumped, uncalibrated feedback term. Part of the loop that "
               "contributes to the model's persistent high-stress state."),
    ParamGuide("k_off", "Microglial reactivity decay rate", CATEGORIES[4], "model",
               "equation E6 (microglial reactivity): the decay term " + _term("E6:decay"),
               "How fast reactive microglia return toward the resting state.",
               "Faster return to rest, lowering reactivity [[Mr]].",
               "Slower return, so reactivity persists longer.",
               "No dedicated evidence-registry entry; a lumped, uncalibrated decay rate."),
    # ---- Neuronal activity & circuit dynamics: plasticity ----
    ParamGuide("eta1", "D1-pathway plasticity rate", CATEGORIES[2], "model",
               "equation E9 (D1 synaptic strength [[W1]]): the overall plasticity rate $\\eta_1$ in "
               + _plasticity(1),
               "How fast the D1-pathway synaptic strength [[W1]] changes in response to activity and dopamine.",
               "Faster D1-pathway plasticity ([[W1]] moves more quickly).",
               "Slower D1-pathway plasticity.",
               "A rate-based surrogate for calcium-dependent plasticity; not calibrated."),
    ParamGuide("eta2", "D2-pathway plasticity rate", CATEGORIES[2], "model",
               "equation E10 (D2 synaptic strength [[W2]]): the overall plasticity rate $\\eta_2$ in "
               + _plasticity(2),
               "How fast the D2-pathway synaptic strength [[W2]] changes.",
               "Faster D2-pathway plasticity ([[W2]] moves more quickly).",
               "Slower D2-pathway plasticity.",
               "No dedicated evidence-registry entry; a rate-based surrogate, not calibrated."),
    ParamGuide("kappa1", "D1 potentiation gain", CATEGORIES[2], "model",
               "D1 potentiation drive " + _tex(MT.RELATIONS["P1"]) + " (algebra), which enters equation E9 (the rate of change of [[W1]])",
               "How strongly coincident D1 activity and dopamine potentiate (strengthen) the D1 synapse.",
               "Stronger D1 potentiation, pushing [[W1]] upward when activity and dopamine coincide.",
               "Weaker potentiation; at $\\kappa_1 = 0$ there is no dopamine-gated D1 potentiation.",
               "A lumped gain; not calibrated."),
    ParamGuide("lambda2", "D2 depression gain (with dopamine)", CATEGORIES[2], "model",
               "D2 depression drive " + _tex(MT.RELATIONS["Q2"]) + " (algebra), which enters equation E10 (the rate of change of [[W2]])",
               "How strongly D2 activity with dopamine depresses (weakens) the D2 synapse.",
               "Stronger D2 depression, pushing [[W2]] downward when activity and dopamine coincide.",
               "Weaker depression; at $\\lambda_2 = 0$ there is no dopamine-gated D2 depression.",
               "A lumped gain; literature assessment: contested (see evidence E18)."),
    # ---- the abstract bias knob: NO biological interpretation ----
    ParamGuide("M", "Hypothetical circuit-bias parameter", CATEGORIES[0], "bias",
               "cortical drive " + _tex(MT.RELATIONS["u"]) + ": [[M]] scales tonic drive and cue gain together",
               "An ABSTRACT bias knob ($M = 0$ is the Reference) that jointly scales tonic cortical drive and cue gain. It is "
               "NOT a biological measurement and NOT a validated bipolar-disorder parameter.",
               "Raises tonic drive and cue gain together (a stronger abstract bias).",
               "Lowers tonic drive and cue gain together; $M = 0$ is the mathematical Reference setting.",
               "A hypothetical mathematical perturbation. Literature assessment: challenged as a single static scalar "
               "representation of bipolar disorder. Do not read non-zero $M$ as a patient or a disease state."),
)
GUIDE: Dict[str, ParamGuide] = {g.param: g for g in _GUIDE}


def by_category() -> Dict[str, Tuple[ParamGuide, ...]]:
    return {cat: tuple(g for g in _GUIDE if g.category == cat) for cat in CATEGORIES}


def get(param: str) -> Optional[ParamGuide]:
    return GUIDE.get(param)

# --------------------------------------------------------------------------- derived quantities named in the equations
@dataclass(frozen=True)
class Derived:
    """A named algebraic quantity that appears in equations but is NOT an adjustable parameter."""
    symbol: str
    name: str
    formula: str  # plain-text form copied from `algebra.algebraics` (kept for the source-matching test)
    note: str

    @property
    def latex(self) -> str:
        """The same relation as KaTeX (verified numerically against the engine in the tests)."""
        return MT.RELATIONS[self.symbol]


DERIVED: Dict[str, Derived] = {d.symbol: d for d in (
    Derived("P1", "D1-type potentiation drive", "P1 = kappa1·e1·s_DA",
            "Rate-weighting for strengthening the D1-type synapse [[W1]] (equation E9): needs D1 activity above its own "
            "baseline ([[e1]]) and a dopamine rise ([[s_DA]]). A derived quantity, not a parameter."),
    Derived("Q1", "D1-type depression drive", "Q1 = lambda1·e1·(1 − s_DA)",
            "Rate-weighting for weakening [[W1]] (equation E9) when D1 activity is raised without a dopamine rise. Derived; "
            "[[lambda1]] is fixed in this app."),
    Derived("P2", "D2-type potentiation drive", "P2 = psi2·e2·(1 − s_DA)",
            "Rate-weighting for strengthening [[W2]] (equation E10). [[psi2]] is the contested switch and is $0$ in the frozen "
            "Reference, so [[P2]] is identically $0$ in every run of this app."),
    Derived("Q2", "D2-type depression drive", "Q2 = lambda2·e2·s_DA",
            "Rate-weighting for weakening the D2-type synapse [[W2]] (equation E10) when D2 activity coincides with a "
            "dopamine rise. Derived from the adjustable parameter [[lambda2]]."),
)}


def display(param: str) -> str:
    """The one parameter label used everywhere outside sliders: 'Scientific name (symbol)'. Falls back to the engine
    registry description for fixed parameters, and to the bare symbol only if the registry has no entry."""
    g = GUIDE.get(param)
    if g is not None:
        return MT.glue(f"{g.name} ({g.sym})")
    spec = REGISTRY.get(param)
    return MT.glue(f"{MT.render(MT.description(param))} ({MT.inline(param)})") if spec is not None and MT.known(param) else param


def preset_plain(preset: str) -> str:
    """'G1 · astrocytic glutamate-uptake capacity (V_G)': plain text for data (CSV, records, dictionary keys)."""
    from neuroadapt_model.scenarios import PRESETS
    return f"{preset} · {PRESETS[preset][3]}"


def preset_display(preset: str) -> str:
    """The same label typeset for display ('(V_G)' becomes KaTeX)."""
    return MT.render(preset_plain(preset))

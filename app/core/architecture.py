"""Data layer of the Model Architecture & Mechanisms page (no UI, no engine changes).
Everything the page shows is assembled here from the project's existing verified registries, never retyped:
  * equations and relations           `mathtext.EQUATIONS / RELATIONS / EQUATION_HELPERS` (numerically verified against the engine)
  * terms, sources, parameters, status  `equation_terms.TERMS` (37 engine terms; verified by perturbation)
  * dependency graph                  `equation_terms.edges()`, cross-checked against the numerical Jacobian structure stored
                                      in `app/docs/dependency_verification.json` (regenerated and compared by the tests)
  * variables, groups, modules        `variables`, `modules`, `param_guide`, `controls`
  * evidence                          `evidence.rows()` (read-only `evidence/registry.csv`)
  * Reference values, solver, hashes  the frozen engine through `engine_bridge`
What is written here by hand is limited to (1) which variable belongs to which mechanism / component, (2) one short, model-side
sentence per mechanism, and (3) the list of what the model does NOT represent, each item with its source. Tests check that
(1) is a complete partition, that every [[symbol]] in (2) exists, and that (3) is backed by documents or by the engine itself.
Epistemic standing is DERIVED from the evidence registry and can only be as strong as the registry says. No row currently
qualifies as "established": every citation is `recalled_unverified` and every parameter value is `exploratory`."""
from __future__ import annotations
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
from . import controls as C
from . import engine_bridge as eb
from . import equation_terms as ET
from . import evidence as EV
from . import mathtext as MT
from . import modules as MOD
from . import param_guide as PG
from . import variables as V
from neuroadapt_model.algebra import Algebraics, algebraics  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

ALGEBRAIC_NAMES: Tuple[str, ...] = tuple(Algebraics._fields)
INPUT_NODE = "input"        # the protocol input eps(t) with amplitude A (and cortical drive u(t))

# ============================================================================================ epistemic standing
LEVELS = ("established", "proposed_mechanism", "exploratory_hypothesis", "model_assumption")
LEVEL_LABEL = {
    "established": "Established biological knowledge",
    "proposed_mechanism": "Proposed mechanism",
    "exploratory_hypothesis": "Exploratory hypothesis",
    "model_assumption": "Model assumption",
}
LEVEL_MEANING = {
    "established": "A directly measured finding whose citation was verified against supplied text and whose literature "
                   "assessment is 'supported'. No entry of the evidence registry currently qualifies.",
    "proposed_mechanism": "A mechanism reported in the literature (citation recalled, not verified in this project) and "
                          "assessed as weakly supported. The equation form and parameter values remain unvalidated.",
    "exploratory_hypothesis": "Contested, challenged or insufficiently supported: the model includes it as a hypothesis or "
                              "scenario, not as a finding.",
    "model_assumption": "A modelling choice made by this project, not a biological claim.",
}


@dataclass(frozen=True)
class Standing:
    level: str
    evidence_id: str
    evidence_type: str
    assessment: str
    source_status: str
    citation_verified: bool
    label: str       # level label + the facts it rests on; never stronger than the registry

    @property
    def level_label(self) -> str:
        return LEVEL_LABEL[self.level]


def standing(row: Dict[str, str]) -> Standing:
    """Epistemic level of one evidence-registry row, derived (never assigned by hand) from its recorded fields."""
    etype, assess, src = row["evidence_type"], row["literature_assessment"], row["source_status"]
    verified = src == "verified_from_supplied_text"
    if verified and etype == "directly_measured" and assess == "supported":
        level = "established"
    elif assess == "no_change":
        level = "model_assumption"
    elif assess in ("contested", "challenged", "insufficient_evidence") or etype == "contested":
        level = "exploratory_hypothesis"
    else:
        level = "proposed_mechanism"
    cite = "citation verified" if verified else "citation recalled, not verified"
    label = (f"{LEVEL_LABEL[level]} ({cite}; evidence type: {etype.replace('_', ' ')}; "
             f"literature assessment: {assess.replace('_', ' ')})")
    return Standing(level, row["id"], etype, assess, src, verified, label)


def registry_summary() -> Dict[str, object]:
    rows = EV.rows()
    levels = {k: [] for k in LEVELS}
    for r in rows:
        levels[standing(r).level].append(r["id"])
    return {"entries": len(rows), "levels": levels,
            "citations_verified": sum(r["source_status"] == "verified_from_supplied_text" for r in rows),
            "values_empirically_supported": sum(r["parameter_value_status"] == "empirically_supported" for r in rows),
            "values_exploratory": sum(r["parameter_value_status"] == "exploratory" for r in rows)}


def _norm_tokens(value: str) -> set:
    return {re.sub(r"\(t\)$", "", t) for t in EV.tokens(value)}


#: Registry rows that are about the project as a whole, not about one mechanism.
CROSS_CUTTING_EVIDENCE = ("E26", "E27")


# ============================================================================================ components (section A)
@dataclass(frozen=True)
class Component:
    key: str
    label: str
    kind: str          # input | neuronal_population | astrocyte | microglia | extracellular_signal | abstract_index
    members: Tuple[str, ...]   # states and algebraic quantities that represent it
    summary: str       # what the model represents (model-side)


COMPONENTS: Tuple[Component, ...] = (
    Component("input", "Stimulation input and cortical drive", "input", ("u",),
              "The protocol input $\\varepsilon(t)$ (pulses of height [[A]]) and the cortical drive [[u]] it accompanies."),
    Component("dopamine", "Extracellular dopamine signal", "extracellular_signal", ("D", "d_tilde"),
              "A filtered dopamine elevation relative to rest; not a concentration."),
    Component("d1", "D1-type neuron population", "neuronal_population", ("I1", "N1", "e1", "W1"),
              "One lumped population: input drive, normalized firing rate, plasticity eligibility and cortical synaptic strength."),
    Component("d2", "D2-type neuron population", "neuronal_population", ("I2", "N2", "e2", "W2"),
              "One lumped population with the same structure as the D1-type population."),
    Component("neuron_shared", "Neuronal signals shared by both populations", "neuronal_population",
              ("Nbar", "r", "s_DA", "P1", "Q1", "P2", "Q2", "g_C"),
              "Mean activity, presynaptic release drive, the dopamine plasticity gate and the plasticity drives."),
    Component("glutamate", "Extracellular glutamate", "extracellular_signal", ("G", "g_tilde"),
              "A normalized ambient glutamate pool."),
    Component("astrocyte", "Astrocyte (lumped)", "astrocyte", ("U", "Ca"),
              "Glutamate-uptake capacity [[U]] and an astrocytic calcium response [[Ca]]."),
    Component("purinergic", "Extracellular nucleotide and adenosine", "extracellular_signal",
              ("Nu", "Ad", "a1", "a2a_n", "a2a_m"), "Two normalized pools (nucleotide, adenosine) and adenosine receptor occupancies."),
    Component("microglia", "Microglia (lumped)", "microglia", ("y12", "x7", "Mp", "Mr", "Gamma"),
              "Nucleotide sensing, a reactive fraction [[Mr]] and its modulation."),
    Component("cytokine", "Cytokine signal", "extracellular_signal", ("Cy", "c_hat"), "One generic pro-inflammatory cytokine level."),
    Component("stress", "Stress and repair (abstract indices)", "abstract_index", ("S", "S_hat", "R"),
              "Accumulated stress and repair reserve: dimensionless indices, not measured biological quantities."),
)
COMPONENT_OF: Dict[str, str] = {m: c.key for c in COMPONENTS for m in c.members}


# ============================================================================================ mechanisms (section B)
@dataclass(frozen=True)
class Mechanism:
    number: int
    key: str
    title: str
    states: Tuple[str, ...]
    algebraics: Tuple[str, ...]
    group_key: Optional[str]            # variables.GROUPS key whose explanation the Results page already uses
    module_keys: Tuple[str, ...]        # Model Modules entries that describe the same process
    represents: str                     # model-side, one short paragraph

    # ---- structure (derived)
    @property
    def equations(self) -> Tuple[str, ...]:
        return tuple(EQUATION_OF_STATE[s] for s in self.states)

    @property
    def relations(self) -> Tuple[str, ...]:
        return tuple(a for a in self.algebraics if a in MT.RELATIONS)

    @property
    def terms(self) -> Tuple[ET.Term, ...]:
        if self.number == 9:
            return tuple(t for t in ET.TERMS.values() if t.switch or t.disabled_sources)
        return tuple(t for e in self.equations for t in ET.terms_of(e))

    @property
    def variables(self) -> Tuple[str, ...]:
        return self.states + self.algebraics

    @property
    def parameters(self) -> Tuple[str, ...]:
        """Registry parameters in this mechanism's terms (through algebraic quantities too) and relations, registry order."""
        if self.number == 9:
            return tuple(p for p in SWITCH_PARAMETERS)
        found = set()
        for t in self.terms:
            found |= set(t.parameters)
        for a in self.algebraics:
            found |= {s for s in MT.symbols_in(MT.RELATIONS.get(a, "")) if s in REGISTRY}
        if self.number == 1:
            found |= {"A", "tau_p", "n", "T_int", "T_rec", "lead_in"} & set(REGISTRY)
        return tuple(p for p in REGISTRY if p in found)

    @property
    def switches(self) -> Tuple[str, ...]:
        return tuple(sorted({t.switch for t in self.terms if t.switch} | {sw for t in self.terms for _, sw in t.disabled_sources},
                            key=SWITCH_PARAMETERS.index))

    @property
    def evidence(self) -> List[Dict[str, str]]:
        """Registry rows about this mechanism: rows naming one of its equations or algebraic quantities (mechanisms 1-8), or
        naming one of the switch parameters / M (mechanism 9). Rows about the project as a whole are listed separately."""
        if self.number == 9:
            keys = set(SWITCH_PARAMETERS) | {"M"}
            return [r for r in EV.rows() if EV.tokens(r["parameter_symbols"]) & keys]
        owned = set(self.equations) | set(self.algebraics) | set(self.states)
        return [r for r in EV.rows() if r["id"] not in CROSS_CUTTING_EVIDENCE and _norm_tokens(r["equation_ids"]) & owned]

    @property
    def standings(self) -> List[Standing]:
        return [standing(r) for r in self.evidence]

    @property
    def standing_counts(self) -> Dict[str, int]:
        c = {k: 0 for k in LEVELS}
        for s in self.standings:
            c[s.level] += 1
        return c

    @property
    def limitations(self) -> List[str]:
        """Limits written in the registry itself (verbatim), plus the shared limits of the variable group."""
        out = []
        g = next((x for x in V.GROUPS if x.key == self.group_key), None)
        if g:
            out.append(g.limits)
        for r in self.evidence:
            if r["what_it_cannot_justify"]:
                out.append(f"{r['id']} cannot justify: {r['what_it_cannot_justify']}.")
            if r["key_challenge"]:
                out.append(f"{r['id']} challenge: {r['key_challenge']}")
        return out

    @property
    def passes_through(self) -> List[dict]:
        """State-to-state links whose dependence runs through this mechanism's algebraic quantities (how a mechanism without
        state variables of its own, such as neuronal activity, takes part in the graph)."""
        return [L for L in graph()["links"] if self.number in L["via"]]

    @property
    def upstream(self) -> Dict[int, List[dict]]:
        """Dependencies that other mechanisms (or the input) send INTO this mechanism: {source mechanism number: [link ...]}."""
        out: Dict[int, List[dict]] = {}
        for k in graph()["links"] + graph()["input_links"]:
            if MECH_OF_VARIABLE.get(k["destination"]) == self.number and MECH_OF_VARIABLE.get(k["source"], 0) != self.number:
                out.setdefault(MECH_OF_VARIABLE.get(k["source"], 0), []).append(k)
        return out

    @property
    def downstream(self) -> Dict[int, List[dict]]:
        out: Dict[int, List[dict]] = {}
        for k in graph()["links"] + graph()["input_links"]:
            if MECH_OF_VARIABLE.get(k["source"]) == self.number and MECH_OF_VARIABLE.get(k["destination"]) != self.number:
                out.setdefault(MECH_OF_VARIABLE.get(k["destination"]), []).append(k)
        return out


#: The four contested switches (0 in the frozen Reference). Order = the order the page presents them.
SWITCH_PARAMETERS: Tuple[str, ...] = ("rho_A", "gamma_A2A", "iota_C", "psi2")

MECHANISMS: Tuple[Mechanism, ...] = (
    Mechanism(1, "dopamine_input", "Dopamine input", ("D",), ("d_tilde", "u"), "A", ("Dopamine-related input", "Repeated input"),
              "A generic dopamine-elevating stimulation delivered as rectangular pulses. E1 relaxes the dopamine signal [[D]] "
              "toward $1 + A$ while a pulse is on and back to $1$ when it is off. Each pulse also raises the cortical drive [[u]] "
              "by a cue-related amount, so a pulse reaches the neuronal populations through [[D]] and through [[u]]. The model does "
              "not represent a specific substance, dose, release site or receptor binding."),
    Mechanism(2, "neuronal_activity", "Neuronal activity", (), ("I1", "I2", "N1", "N2", "Nbar", "e1", "e2"), "A", (),
              "Two lumped populations (D1-type and D2-type). Each has an input drive built from its synaptic strength, the "
              "release drive and ambient glutamate, a normalized sigmoid firing rate, and a plasticity eligibility (activity "
              "above the condition's own baseline). Dopamine above baseline facilitates D1 drive and divides D2 drive. A1-type "
              "adenosine occupancy lowers the release drive and both firing rates; A2A-type occupancy raises D2 activity and weakens "
              "the dopamine division of the D2 drive. These are algebraic functions of the current state, not dynamical variables."),
    Mechanism(3, "glutamate", "Glutamate release and uptake", ("G", "U"), ("r", "g_tilde"), "B", ("Astrocytic glutamate uptake",),
              "Ambient glutamate [[G]] is released in proportion to the release drive [[r]] and removed by saturable "
              "astrocytic uptake with capacity $V_G\\,U$ plus a linear loss. The uptake capacity [[U]] is itself a slow "
              "state: it relaxes to rest, rises while glutamate is above a threshold, and is suppressed by cytokines and by dopamine "
              "exposure. The registry records the direction of both suppressions as contested (E02, E03)."),
    Mechanism(4, "calcium", "Astrocytic calcium", ("Ca",), (), "B", ("Astrocytic calcium response",),
              "An astrocytic calcium response [[Ca]] driven by the dopamine and glutamate elevations. At the frozen defaults it "
              "is observational: it is computed and plotted but nothing reads it, because the contested calcium-to-nucleotide "
              "coupling [[rho_A]] is $0$."),
    Mechanism(5, "purinergic", "Purinergic signaling", ("Nu", "Ad"), ("a1", "a2a_n", "a2a_m", "y12", "x7", "Mp"), "C",
              ("Purinergic signaling",),
              "Neuronal activity and stress release an extracellular nucleotide pool [[Nu]], converted to adenosine [[Ad]] by an "
              "ectonucleotidase step that microglial sensing boosts, and cleared. Nucleotide is sensed through a sensitive "
              "(P2Y12-type) and a steep high-threshold (P2X7-type) occupancy; adenosine acts on neurons through A1- and "
              "A2A-type occupancies. Two further parts are switched off in the Reference: a third nucleotide source driven by "
              "astrocytic calcium ([[rho_A]]) and a microglial A2A-type effect on reactivity ([[gamma_A2A]])."),
    Mechanism(6, "microglia", "Microglia and cytokines", ("Mr", "Cy"), ("c_hat", "Gamma"), "D", ("Microglial state",),
              "A single reactive fraction [[Mr]] is activated by P2X7-type activation, cytokine feedback and stress, and decays "
              "passively. Reactive microglia produce one generic cytokine level [[Cy]]. Within these equations the cytokine arm only "
              "amplifies reactivity (positive feedback). An A2A-type modulation of the activation drive exists but is switched off in "
              "the Reference ([[gamma_A2A]])."),
    Mechanism(7, "plasticity", "Plasticity", ("W1", "W2"), ("s_DA", "P1", "Q1", "P2", "Q2", "g_C"), "A", ("Synaptic plasticity",),
              "The strength of cortical synapses onto each population ([[W1]], [[W2]]) moves between [[W_min]] and [[W_max]] "
              "under a dopamine-gated, activity-eligible potentiation and depression, and relaxes slowly to $1$. It is a "
              "rate-based surrogate, not a model of calcium-dependent synaptic mechanisms. The cytokine modulation of the "
              "plasticity gain ([[iota_C]]) and the D2-type potentiation ([[psi2]]) are switched off in the Reference."),
    Mechanism(8, "stress", "Stress and repair", ("S", "R"), ("S_hat",), "E", ("Stress & repair reserve",),
              "Accumulated stress [[S]] is driven when glutamate, mean activity or cytokines exceed thresholds and repaired in "
              "proportion to the reserve [[R]]; the reserve refills and is used up while stress is present. Both are abstract "
              "dimensionless indices, not measured quantities."),
    Mechanism(9, "switches", "Disabled and abstract model switches", (), (), None, (),
              "Four switchable mechanisms are present in the equations but multiplied by a parameter that is $0$ in the frozen "
              "Reference ([[rho_A]], [[gamma_A2A]], [[iota_C]], [[psi2]]), plus the abstract circuit-bias knob [[M]]. The registry "
              "records the evidence type of all four as contested; for [[iota_C]] the literature assessment is 'weakly supported' and "
              "the sign of the effect is variable. They are shown so that what is switched off is explicit; none of them acts in the "
              "Reference simulation."),
)
BY_KEY: Dict[str, Mechanism] = {m.key: m for m in MECHANISMS}
BY_NUMBER: Dict[int, Mechanism] = {m.number: m for m in MECHANISMS}
MECH_OF_VARIABLE: Dict[str, int] = {v: m.number for m in MECHANISMS for v in m.variables}
MECH_OF_VARIABLE[INPUT_NODE] = 1


# ============================================================================================ not represented
@dataclass(frozen=True)
class Omission:
    key: str
    label: str
    kind: str                 # documented_omission | by_construction
    text: str
    source: str               # where this is documented (or the engine fact it follows from)
    guard_terms: Tuple[str, ...] = ()   # words that must NOT occur in any variable/parameter description (negative-claim guard)


OMISSIONS: Tuple[Omission, ...] = (
    Omission("homeostatic_feedback", "Homeostatic or opposing cytokine feedback", "documented_omission",
             "The cytokine arm only amplifies microglial reactivity. Astrocyte-derived TNF can act as a stabilizing, "
             "activity-dependent negative feedback in homeostatic plasticity; no such arm exists in the model.",
             "docs/literature_review.md section 1.4 (item 2)"),
    Omission("resolution", "Inflammation resolution and active return to surveillance", "documented_omission",
             "Microglial recovery is passive decay at rate [[k_off]] only; no resolution process is represented.",
             "docs/literature_review.md section 1.4 (item 3)", ("resolution",)),
    Omission("glial_states", "Multidimensional reactive glial states", "documented_omission",
             "Microglial and astrocytic states are single scalars; reactive glial states are not a single binary axis in the literature.",
             "docs/literature_review.md section 1.4 (item 5)"),
    Omission("lumping", "Distinct transporters, cytokines, receptor cell types and drug classes", "documented_omission",
             "Transporter subtypes, cytokine identities, microglial states and A2A cell types are each collapsed into one scalar; the "
             "dopamine input is generic, not substance-specific.", "docs/literature_review.md section 3 (item 1)"),
    Omission("space", "Space, individual cells and synapses", "by_construction",
             "The model is 12 coupled ordinary differential equations in time. Every pool is one well-mixed normalized "
             "quantity; there is no spatial coordinate, no explicit transport (diffusional loss of glutamate is one lumped "
             "linear term, [[k_G]]) and no individual cell or synapse.",
             "engine: the 12 state variables (E1\u2013E12) contain no spatial variable", ("spatial", "synapse count")),
    Omission("membrane", "Membrane potentials, spikes and ion channels", "by_construction",
             "Neuronal activity is a normalized sigmoid rate; no spikes, membrane voltage or channel dynamics exist.",
             "engine: the firing rates [[N1]] and [[N2]] are logistic functions of an input drive (algebraic relations)", ("membrane potential", "spike", "channel")),
    Omission("other_transmitters", "Other neurotransmitter and modulator systems", "by_construction",
             "Only dopamine (input), glutamate, nucleotide/adenosine and one generic cytokine are represented; no GABA, "
             "serotonin, acetylcholine or neuropeptide signaling.", "engine: no state variable or parameter stands for them",
             ("gaba", "serotonin", "acetylcholine", "neuropeptide")),
    Omission("other_cells", "Other cell types and the vasculature", "by_construction",
             "No oligodendrocyte, endothelial or peripheral immune cell, and no blood flow or blood-brain barrier.",
             "engine: no state variable or parameter stands for them", ("oligodendro", "endothelial", "vascul", "blood")),
    Omission("receptor_trafficking", "Receptor and transporter protein dynamics", "by_construction",
             "Receptor occupancy is an instantaneous saturating function of the pool. Uptake capacity [[U]] is one scalar whose slow "
             "changes (E8) stand for everything that changes transporter capacity; receptor expression, trafficking and "
             "desensitization are not modelled separately.", "engine: occupancy is an algebraic saturating function; uptake capacity is the single state [[U]] (E8)",
             ("trafficking", "desensitization")),
)
OMISSION_BY_KEY: Dict[str, Omission] = {o.key: o for o in OMISSIONS}


# ============================================================================================ status vocabulary (sections A and C)
#: One vocabulary for the status of a dependence, used everywhere on the page.
PRESENT = "Present in the equations"     # the dependence exists mathematically (all 44 links)
ENABLED = "Enabled in the Reference"     # at least one responsible term is non-zero at the frozen defaults
DISABLED = "Disabled in the Reference"   # every responsible term (or this source's part of it) is switched off by a switch at 0
STATUS_DEFINITIONS = (
    (PRESENT, "the dependence exists in the equations: one quantity appears in another quantity's equation, directly or through "
              "computed quantities. Every connection shown on this page is present in the equations."),
    (ENABLED, "the term that carries the dependence is non-zero under the frozen Reference configuration."),
    (DISABLED, "the term is multiplied by a switch parameter that is $0$ in the Reference, so the dependence contributes nothing there."),
)
#: How the route of a dependence was determined, stated wherever a route is shown.
MEDIATION_NOTE = ("The route of a dependence (direct, or through computed quantities such as neuronal activity) is read from the "
                  "verified algebraic relations. Its existence is checked numerically: perturbing the source in the frozen engine changes "
                  "the responsible terms. The route itself has not been tested numerically by holding the intermediate quantities fixed, "
                  "so it describes how the equations are written, not a numerically demonstrated chain of effects.")


# ============================================================================================ dependency graph (section C)
HUB_VARIABLES: Tuple[str, ...] = BY_NUMBER[2].algebraics   # the neuronal-activity mediator: I1, I2, N1, N2, Nbar, e1, e2


def _deps(name: str) -> List[str]:
    """Symbols that algebraic quantity / helper `name` is computed from, read from its typeset definition."""
    defs = []
    if name in MT.RELATIONS:
        defs.append(MT.RELATIONS[name])
    defs += [d[name] for d in MT.EQUATION_HELPERS.values() if name in d]
    defs += [d[name] for d in MT.RELATION_HELPERS.values() if name in d]
    return [x for tex in defs for x in MT.symbols_in(tex.split("=", 1)[1]) if x != name]


@lru_cache(maxsize=None)
def _reach(name: str) -> frozenset:
    """States, the input `eps` and algebraic quantities that `name` depends on (itself included when algebraic)."""
    if name in STATE_NAMES or name == "eps":
        return frozenset({name})
    out = {name} if name in ALGEBRAIC_NAMES else set()
    for d in _deps(name):
        out |= _reach(d)
    return frozenset(out)


@lru_cache(maxsize=None)
def _reach_avoiding_hub(name: str) -> frozenset:
    """Like `_reach`, but never passing through (or counting) the neuronal-activity mediator."""
    if name in HUB_VARIABLES:
        return frozenset()
    if name in STATE_NAMES or name == "eps":
        return frozenset({name})
    out = set()
    for d in _deps(name):
        out |= _reach_avoiding_hub(d)
    return frozenset(out)


def has_direct_path(source: str, term: ET.Term) -> bool:
    """True if `source` reaches the term by some route that does NOT pass through the neuronal-activity mediator."""
    leaf = "eps" if source == INPUT_NODE else source
    return any(leaf in _reach_avoiding_hub(x) for x in MT.symbols_in(term.latex))


def path_mediators(source: str, term: ET.Term) -> Tuple[str, ...]:
    """Algebraic quantities that lie on a dependence path from `source` (a state, or `eps`) to the term: those the term
    reads that themselves depend on the source. Read from the typeset definitions, not typed."""
    leaf = "eps" if source == INPUT_NODE else source
    reach = set().union(*[_reach(x) for x in MT.symbols_in(term.latex)]) if MT.symbols_in(term.latex) else set()
    return tuple(a for a in ALGEBRAIC_NAMES if a in reach and leaf in _reach(a))

def _switch_text(switch: str) -> str:
    spec = REGISTRY[switch]
    return f"{spec.description} ({switch} = {float(spec.default):g} in the frozen Reference)"


def disabled_reason(term: ET.Term, source: Optional[str] = None) -> str:
    """Why a term, or one of its dependencies, is inactive under the Reference defaults. Facts come from the registry."""
    if not term.active:
        return (f"The whole term is multiplied by [[{term.switch}]]; {_switch_text(term.switch)}, so it is identically $0$. "
                f"Setting [[{term.switch}]] above $0$ turns it on.")
    off = dict(term.disabled_sources)
    if source in off:
        sw = off[source]
        return (f"The term reads [[{source}]] only through a factor that vanishes when [[{sw}]] $= 0$; {_switch_text(sw)}. "
                f"The term itself is enabled in the Reference, but it does not depend on [[{source}]] there.")
    return ""


@lru_cache(maxsize=1)
def graph() -> Dict[str, object]:
    """Nodes (12 states, the algebraic quantities as intermediates, the input) and aggregated state-to-state links.
    One link per (source, destination); `terms` lists every engine term responsible; `active` is True when at least one of
    them depends on the source at the frozen defaults."""
    links: Dict[Tuple[str, str], dict] = {}
    for e in ET.edges():
        key = (e["source"], e["destination"])
        term = ET.TERMS[e["term"]]
        L = links.setdefault(key, {"source": e["source"], "destination": e["destination"], "terms": [], "inactive_terms": [],
                                   "active": False, "mediators": set(), "switches": set()})
        L["terms"].append(e["term"])
        L["mediators"] |= set(path_mediators(e["source"], term))
        L["direct"] = L.get("direct", False) or has_direct_path(e["source"], term)
        if e["active"]:
            L["active"] = True
        else:
            L["inactive_terms"].append(e["term"])
            L["switches"].add(e["switch"])
    out = []
    for L in links.values():
        L["mediators"] = tuple(a for a in ALGEBRAIC_NAMES if a in L["mediators"])
        L["via_hub"] = bool(set(L["mediators"]) & set(HUB_VARIABLES))
        L["switches"] = tuple(sorted(s for s in L["switches"] if s))
        L["active_terms"] = [t for t in L["terms"] if t not in L["inactive_terms"]]
        L["reasons"] = [disabled_reason(ET.TERMS[t], L["source"]) for t in L["inactive_terms"]]
        L["pathway"] = pathway(L["source"], L["destination"])
        out.append(L)
    out.sort(key=lambda L: (STATE_NAMES.index(L["destination"]), STATE_NAMES.index(L["source"])))
    for L in out:   # mechanisms the dependence passes through (via algebraic quantities), other than its two ends
        ends = {MECH_OF_VARIABLE[L["source"]], MECH_OF_VARIABLE[L["destination"]]}
        L["via"] = tuple(sorted({MECH_OF_VARIABLE[m] for m in L["mediators"] if m in MECH_OF_VARIABLE} - ends))
    # protocol input -> state links (terms that contain eps(t) or A)
    by_dest: Dict[str, dict] = {}
    for t in ET.TERMS.values():
        if t.driven_by_input:
            d = by_dest.setdefault(t.destination, {"source": INPUT_NODE, "destination": t.destination, "terms": [],
                                                   "inactive_terms": [], "active": False, "switches": (), "reasons": []})
            d["terms"].append(t.id)
            d["mediators"] = tuple(a for a in ALGEBRAIC_NAMES if a in set(d.get("mediators", ())) | set(path_mediators(INPUT_NODE, t)))
            d["via_hub"] = bool(set(d["mediators"]) & set(HUB_VARIABLES))
            d["direct"] = d.get("direct", False) or has_direct_path(INPUT_NODE, t)
            d["active"] = d["active"] or t.active
            if not t.active:
                d["inactive_terms"].append(t.id)
    inputs = sorted(by_dest.values(), key=lambda d: STATE_NAMES.index(d["destination"]))
    nodes = ([{"id": s, "kind": "state", "mechanism": MECH_OF_VARIABLE[s], "component": COMPONENT_OF[s]} for s in STATE_NAMES]
             + [{"id": a, "kind": "algebraic", "mechanism": MECH_OF_VARIABLE[a], "component": COMPONENT_OF[a]} for a in ALGEBRAIC_NAMES]
             + [{"id": INPUT_NODE, "kind": "input", "mechanism": 1, "component": "input"}])
    return {"nodes": nodes, "links": out, "input_links": inputs}


def pathway(source: str, destination: str) -> str:
    a, b = MECH_OF_VARIABLE.get(source), MECH_OF_VARIABLE.get(destination)
    ta, tb = BY_NUMBER[a].title if a else source, BY_NUMBER[b].title if b else destination
    return ta if a == b else f"{ta} \u2192 {tb}"


def pathways() -> Dict[str, List[dict]]:
    """Links grouped by pathway, ordered by the mechanism sequence of the page."""
    out: Dict[str, List[dict]] = {}
    for L in sorted(graph()["links"], key=lambda L: (MECH_OF_VARIABLE[L["source"]], MECH_OF_VARIABLE[L["destination"]],
                                                     STATE_NAMES.index(L["source"]), STATE_NAMES.index(L["destination"]))):
        out.setdefault(L["pathway"], []).append(L)
    return out


def links_of(variable: str) -> Dict[str, List[dict]]:
    """Incoming and outgoing state-to-state links of a state variable."""
    g = graph()["links"]
    return {"incoming": [L for L in g if L["destination"] == variable], "outgoing": [L for L in g if L["source"] == variable]}


def component_links() -> List[dict]:
    """Links between the cell-level components of section A (aggregated from the same graph; no new dependency information)."""
    agg: Dict[Tuple[str, str], dict] = {}
    for L in graph()["links"]:
        a, b = COMPONENT_OF[L["source"]], COMPONENT_OF[L["destination"]]
        if a == b:
            continue
        d = agg.setdefault((a, b), {"source": a, "destination": b, "variables": [], "active": False})
        d["variables"].append((L["source"], L["destination"]))
        d["active"] = d["active"] or L["active"]
    return list(agg.values())


def verification_summary() -> Dict[str, object]:
    """The registry's graph versus the numerical dependency structure measured on the frozen engine (stored artifact
    `app/docs/dependency_verification.json`, regenerated and compared by tests/test_architecture.py)."""
    art = json.loads((eb.ROOT / "app" / "docs" / "dependency_verification.json").read_text())
    num_s = {tuple(p) for p in art["structural_pairs"]}
    num_a = {tuple(p) for p in art["active_pairs"]}
    structural = {(L["source"], L["destination"]) for L in graph()["links"]}
    active = {(L["source"], L["destination"]) for L in graph()["links"] if L["active"]}
    current = art["config_hash"] == eb.load_engine().config_hash
    return {"links": len(structural), "active": len(active), "inactive": sorted(structural - active),
            "numerical_structural": len(num_s), "numerical_active": len(num_a), "method": art["method"],
            "sample_states": art["sample_states"], "artifact_matches_config": current,
            "agrees": current and structural == num_s and active == num_a}


# ============================================================================================ labels for quantities without a catalogue entry
#: Plain-language names of the algebraic quantities that `variables.VARS` and `param_guide.DERIVED` do not describe. Each is a
#: paraphrase of the comment beside the field in `algebra.Algebraics` (see `describe`); a test checks that the set is exactly
#: the quantities that have no other label.
ALGEBRAIC_LABELS: Dict[str, str] = {
    "d_tilde": "Dopamine above baseline", "g_tilde": "Glutamate above baseline", "u": "Cortical drive",
    "r": "Presynaptic release drive", "a2a_n": "A2A-type occupancy on D2-type neurons",
    "a2a_m": "A2A-type occupancy on microglia", "g_C": "Cytokine modulation of plasticity gain",
    "Gamma": "Microglial A2A modulation of reactivity",
}


def label_with_symbol(name: str) -> str:
    """'Dopamine above baseline $\\tilde{d}$': a plain-language name followed by the typeset symbol (markdown)."""
    return f"{describe(name)[0]} {MT.inline(name)}" if name not in V.BY_NAME else V.BY_NAME[name].math_label


# ============================================================================================ cell-level diagram (section A)
@dataclass(frozen=True)
class DiagramGroup:
    key: str
    title: str
    family: str         # colour family (app/ui/theme.py FAMILY) used for the panel
    summary: str        # what the panel stands for, in model terms
    states: Tuple[str, ...]
    derived: Tuple[str, ...]


DIAGRAM_GROUPS: Tuple[DiagramGroup, ...] = (
    DiagramGroup("neurons", "Neurons and neuronal activity", "d2",
                 "Two lumped striatal populations (D1-type and D2-type). Their activity is an intermediate quantity computed from "
                 "the current state; it is not a state variable.", (), ("r",) + HUB_VARIABLES),
    DiagramGroup("astro", "Astrocytes and calcium signaling", "calcium",
                 "One lumped astrocyte: a slow glutamate-uptake capacity and an observational calcium response.", ("Ca", "U"), ()),
    DiagramGroup("transmitters", "Extracellular neurotransmitters and neuromodulators", "dopamine",
                 "Two normalized extracellular signals: the dopamine elevation and ambient glutamate.", ("D", "G"),
                 ("d_tilde", "g_tilde")),
    DiagramGroup("purinergic", "Purinergic signaling", "adenosine",
                 "An extracellular nucleotide pool, the adenosine made from it, and the receptor-type occupancies that read them.",
                 ("Nu", "Ad"), ("a1", "a2a_n", "a2a_m", "y12", "x7", "Mp")),
    DiagramGroup("microglia", "Microglia and cytokines", "microglia",
                 "One lumped microglial reactive fraction and one generic cytokine level.", ("Mr", "Cy"), ("c_hat", "Gamma")),
    DiagramGroup("plasticity", "Plasticity, stress and repair", "stress",
                 "Synaptic strengths of the two pathways and two abstract, dimensionless indices (stress, repair reserve).",
                 ("W1", "W2", "S", "R"), ("s_DA", "g_C", "P1", "Q1", "P2", "Q2", "S_hat")),
)
GROUP_BY_KEY: Dict[str, DiagramGroup] = {g.key: g for g in DIAGRAM_GROUPS}
GROUP_OF: Dict[str, str] = {v: g.key for g in DIAGRAM_GROUPS for v in g.states + g.derived}
GROUP_OF[INPUT_NODE] = "input"
GROUP_OF["u"] = "input"     # the cortical drive belongs to the protocol input, not to a cell
HUB = "neurons"             # the neuronal-activity mediator sits inside the neurons panel
#: One short noun phrase per state variable (and for the input / the mediator), shown under its symbol in the diagram.
NODE_CAPTION: Dict[str, str] = {
    "D": "Dopamine signal", "G": "Glutamate", "Ca": "Calcium (observational)", "U": "Uptake capacity",
    "Nu": "Nucleotide pool", "Ad": "Adenosine", "Mr": "Reactivity", "Cy": "Cytokine",
    "W1": "D1 synaptic strength", "W2": "D2 synaptic strength", "S": "Accumulated stress", "R": "Repair reserve",
    INPUT_NODE: "Protocol input", HUB: "Neuronal activity",
}


def plain_label(name: str) -> str:
    """Plain-language name with the engine identifier taken out ('Saturating cytokine signal c_hat' -> 'Saturating cytokine
    signal'). For places that cannot typeset math, such as tooltips."""
    label = describe(name)[0]
    token = {"Nbar": "N-bar"}.get(name, name)
    out = re.sub(rf"(?<![\w-]){re.escape(token)}(?![\w-])", "", label, count=1)
    return re.sub(r"\s+", " ", out).replace(" )", ")").replace("( ", "(").strip()


def diagram_label(name: str) -> str:
    """Plain-language name of any node or derived quantity (no identifiers)."""
    return NODE_CAPTION.get(name) or plain_label(name)


@dataclass(frozen=True)
class Segment:
    """One drawn arrow of the diagram: all verified links that run from `origin` to `target` with the same status, where
    origin/target are panels (or the protocol input). Links through the neuronal-activity mediator are drawn as two
    segments that meet at the mediator."""
    origin: str
    target: str
    active: bool
    links: Tuple[Tuple[str, str], ...]              # (source, destination) of every verified link carried

    @property
    def key(self) -> str:
        return f"{self.origin}>{self.target}>{'on' if self.active else 'off'}"

    @property
    def switches(self) -> Tuple[str, ...]:
        if self.active:
            return ()
        return tuple(sorted({sw for sd in self.links for sw in link(*sd)["switches"]}, key=SWITCH_PARAMETERS.index))


def link(source: str, destination: str) -> dict:
    """The verified link (state-to-state, or input-to-state) with this source and destination."""
    for L in graph()["links"] + graph()["input_links"]:
        if L["source"] == source and L["destination"] == destination:
            return L
    raise KeyError((source, destination))


def link_routes(L: dict) -> List[Tuple[str, ...]]:
    """Panel sequences a link is drawn along: direct (origin -> target), through the neuronal-activity mediator, or both."""
    a, b = GROUP_OF[L["source"]], GROUP_OF[L["destination"]]
    routes = []
    if L["direct"] or not L["via_hub"]:
        routes.append((a, b))
    if L["via_hub"]:
        routes.append((a, HUB, b))
    return routes


def link_is_local(L: dict) -> bool:
    """A link between two nodes of the same panel that does not pass through the neuronal-activity mediator."""
    return GROUP_OF[L["source"]] == GROUP_OF[L["destination"]] and not L["via_hub"]


@lru_cache(maxsize=1)
def segments() -> Tuple[Segment, ...]:
    acc: Dict[Tuple[str, str, bool], List[Tuple[str, str]]] = {}
    for L in graph()["links"] + graph()["input_links"]:
        if link_is_local(L):
            continue
        for route in link_routes(L):
            for o, t in zip(route, route[1:]):
                if o == t:
                    continue
                for active in ([True] if L["active"] else [False]):
                    acc.setdefault((o, t, active), []).append((L["source"], L["destination"]))
    order = ["input"] + [g.key for g in DIAGRAM_GROUPS]
    return tuple(Segment(o, t, a, tuple(dict.fromkeys(ls))) for (o, t, a), ls in
                 sorted(acc.items(), key=lambda kv: (order.index(kv[0][0]), order.index(kv[0][1]), not kv[0][2])))


def local_links() -> Tuple[dict, ...]:
    return tuple(L for L in graph()["links"] if link_is_local(L))


def link_detail(source: str, destination: str) -> Dict[str, object]:
    """Everything the inspector shows for one verified link: the responsible terms, parameters, mediators and the switch."""
    L = link(source, destination)
    terms = [ET.TERMS[t] for t in L["terms"]]
    params = sorted({p for t in terms for p in t.parameters}, key=list(REGISTRY).index)
    return {"link": L, "terms": terms, "parameters": params, "mediators": L["mediators"],
            "switches": L["switches"], "reasons": L["reasons"], "active": L["active"],
            "inactive_terms": L["inactive_terms"], "via_hub": L["via_hub"], "direct": L["direct"]}


def numerical_status(source: str, destination: str) -> str:
    """How the measured dependency structure of the frozen engine (stored artifact) classifies this link:
    'active' (present in the Reference), 'disabled' (appears only with the contested switches on) or 'input' (not a
    state-to-state pair, so not part of the Jacobian check)."""
    if INPUT_NODE in (source, destination):
        return "input"
    art = json.loads((eb.ROOT / "app" / "docs" / "dependency_verification.json").read_text())
    if [source, destination] in art["active_pairs"]:
        return "active"
    return "disabled" if [source, destination] in art["structural_pairs"] else "absent"


def connection_options() -> List[Dict[str, object]]:
    """Everything the diagram can show as one arrow, for the inspector's selector: the drawn segments and the local arrows."""
    def title(k: str) -> str:
        return "Neuronal activity (mediator)" if k == HUB else ("Protocol input" if k == "input" else GROUP_BY_KEY[k].title)
    out: List[Dict[str, object]] = []
    for sg in segments():
        out.append({"key": sg.key, "label": f"{title(sg.origin)} \u2192 {title(sg.target)}" + ("" if sg.active else " (disabled in the Reference)"),
                    "links": list(sg.links), "active": sg.active, "kind": "segment"})
    for L in local_links():
        g = GROUP_BY_KEY[GROUP_OF[L["source"]]].title
        out.append({"key": f"local:{L['source']}>{L['destination']}",
                    "label": f"Within {g}: {NODE_CAPTION[L['source']]} \u2192 {NODE_CAPTION[L['destination']]}",
                    "links": [(L["source"], L["destination"])], "active": L["active"], "kind": "local"})
    return out


# ============================================================================================ switches (mechanism 9)
def switch_cards() -> List[dict]:
    """One card per contested switch and for the abstract bias knob M, from the registry and the equation terms."""
    cards = []
    for p in SWITCH_PARAMETERS + ("M",):
        spec = REGISTRY[p]
        rows = [r for r in EV.rows() if p in EV.tokens(r["parameter_symbols"])]
        own = [t for t in ET.TERMS.values() if t.switch == p]
        gated = [(t, s) for t in ET.TERMS.values() for s, sw in t.disabled_sources if sw == p]
        cards.append({"param": p, "description": MT.description(p), "default": float(spec.default), "unit": spec.unit,
                      "kind": "abstract bias" if p == "M" else "contested switch",
                      "terms_off": [t.id for t in own], "dependencies_off": [(t.id, s) for t, s in gated],
                      "links_silenced": sorted({(s, t.destination) for t, s in gated} |
                                               {(s, t.destination) for t in own for s in t.sources if s != t.destination
                                                and (s, t.destination) in {(L["source"], L["destination"]) for L in graph()["links"]
                                                                          if not L["active"]}}),
                      "evidence": rows, "standings": [standing(r) for r in rows],
                      "adjustable_in_explore": p in C.BY_PARAM or p == "M", "relation": MT.RELATIONS.get("u") if p == "M" else None})
    return cards


# ============================================================================================ variable explorer (section D)
def explore_info(param: str) -> Dict[str, object]:
    """Whether the parameter has an Explore slider, and if not, why not (from the engine's own whitelist)."""
    c = C.BY_PARAM.get(param)
    if c is not None:
        return {"param": param, "adjustable": True, "kind": c.kind, "group": c.group, "reason": ""}
    if param == "M":
        return {"param": param, "adjustable": True, "kind": "bias", "group": "Hypothetical circuit-bias parameter",
                "reason": ""}
    if param in SWITCH_PARAMETERS:
        reason = "A contested switch fixed at $0$ (its Reference value); Explore does not enable it."
    else:
        reason = "Fixed at its frozen Reference value (calibration anchor, structural constant or derived quantity)."
    return {"param": param, "adjustable": False, "kind": None, "group": None, "reason": reason}


@lru_cache(maxsize=1)
def _reference_algebraics() -> Dict[str, float]:
    eng = eb.load_engine()
    b = eng.cal.baseline()
    a = algebraics(list(b.x), 0.0, eng.mp, eng.cal.derived, b.N1, b.N2)
    return {k: float(v) for k, v in a._asdict().items()}


def reference_value(name: str) -> float:
    """Value at the Reference no-input baseline (eps = 0)."""
    if name in STATE_NAMES:
        return float(eb.load_engine().cal.baseline().x[STATE_NAMES.index(name)])
    return _reference_algebraics()[name]


def uses(name: str) -> Dict[str, List[str]]:
    """Where a variable is READ (one step): terms and algebraic relations whose LaTeX contains its symbol."""
    terms = [t.id for t in ET.TERMS.values() if name in MT.symbols_in(t.latex)]
    rels = [k for k, tex in MT.RELATIONS.items() if k != name and name in MT.symbols_in(tex.split("=", 1)[1])]
    return {"terms": terms, "relations": rels}


def variable_card(name: str) -> Dict[str, object]:
    """Everything the variable explorer shows for one of the 12 states or 26 algebraic quantities."""
    var = V.BY_NAME.get(name)
    is_state = name in STATE_NAMES
    mech = BY_NUMBER[MECH_OF_VARIABLE[name]]
    if is_state:
        eq = EQUATION_OF_STATE[name]
        terms = ET.terms_of(eq)
        params = tuple(sorted({p for t in terms for p in t.parameters}, key=list(REGISTRY).index))
        defined_by = MT.equation_of(name)
    else:
        eq, terms = None, ()
        defined_by = MT.RELATIONS.get(name)
        params = tuple(p for p in REGISTRY if p in set(MT.symbols_in(defined_by.split("=", 1)[1])) ) if defined_by else ()
    own_tokens = {eq, name} - {None}
    direct = {p for t in terms for p in t.direct_parameters} if is_state else set(params)
    rows = [r for r in EV.rows() if r["id"] not in CROSS_CUTTING_EVIDENCE
            and (_norm_tokens(r["equation_ids"]) & own_tokens or EV.tokens(r["parameter_symbols"]) & direct)]
    card = {"name": name, "kind": "state" if is_state else "algebraic", "symbol": MT.inline(name),
            "label": describe(name)[0], "meaning": describe(name)[1],
            "scale": var.scale if var else "dimensionless", "unit": MT.unit(var.scale) if var else "dimensionless",
            "reference_value": reference_value(name), "equation_id": eq, "definition": defined_by,
            "terms": [t.id for t in terms], "mechanism": mech.number, "component": COMPONENT_OF.get(name),
            "group": next((g.key for g in V.GROUPS if name in g.variables), None),
            "parameters": params, "explore": [explore_info(p) for p in params],
            "evidence": rows, "standings": [standing(r) for r in rows], "uses": uses(name),
            "family": var.family if var else None}
    card.update(links_of(name) if is_state else {"incoming": [], "outgoing": []})
    return card


@lru_cache(maxsize=1)
def _engine_comments() -> Dict[str, str]:
    """The one-line comments written next to each field of `algebra.Algebraics` in the engine source (read-only)."""
    import inspect
    out = {}
    for line in inspect.getsource(Algebraics).splitlines():
        m = re.match(r"\s+(\w+): float\s*(?:#\s*(.*))?$", line)
        if m and m.group(2):
            out[m.group(1)] = m.group(2).strip()
    return out


def describe(name: str) -> Tuple[str, str]:
    """(label, meaning) of any state or algebraic quantity: the variable catalogue if it has an entry, else the parameter
    guide's derived quantities, else the comment in the engine source."""
    v = V.BY_NAME.get(name)
    if v:
        return v.label, v.meaning
    d = PG.DERIVED.get(name)
    if d:
        return d.name, d.note
    c = _engine_comments().get(name, "")
    if name in ALGEBRAIC_LABELS:
        return ALGEBRAIC_LABELS[name], f"{c[:1].upper() + c[1:]}." if c else ""
    return (c[:1].upper() + c[1:]) if c else name, f"Algebraic quantity `{name}` of the engine (`algebra.algebraics`)."


def variable_names() -> Tuple[str, ...]:
    return tuple(STATE_NAMES) + ALGEBRAIC_NAMES


# ============================================================================================ foundations (section E)
#: Numerical constraints the engine enforces (`params.check_params`); each is exercised by tests/test_architecture.py.
NUMERICAL_CONSTRAINTS: Tuple[Tuple[str, str], ...] = (
    ("range", "every parameter lies inside its registry hard range"),
    ("T_int", "T_int >= tau_p + w (a pulse must finish, plus the analysis window w, before the next one starts)"),
    ("T_rec", "T_rec > T_conf (recovery must be confirmable) and T_rec >= 48 h"),
    ("n", "n is a positive integer"),
    ("K_A2A", "K_A2A > K_A1 (A1 is the higher-affinity receptor)"),
    ("Gamma", "the microglial A2A factor Gamma stays positive over the whole occupancy range"),
)


@lru_cache(maxsize=1)
def foundations() -> Dict[str, object]:
    eng = eb.load_engine()
    b = eng.cal.baseline()
    repro = json.loads((eb.ROOT / "experiments" / "reproducibility_hashes.json").read_text())
    dv = eng.cal.derived
    solver, an = eng.cfg.solver, eng.cfg.analysis
    return {
        "equations": {f"E{i}": MT.EQUATIONS[f"E{i}"] for i in range(1, 13)},
        "helpers": {k: dict(v) for k, v in MT.EQUATION_HELPERS.items()},
        "relations": dict(MT.RELATIONS), "relation_helpers": {k: dict(v) for k, v in MT.RELATION_HELPERS.items()},
        "positive_part": MT.POSITIVE_PART,
        "parameters": [{"name": n, "section": s.section, "group": s.group, "description": MT.description(n), "unit": s.unit,
                        "default": s.default, "sample_range": s.sample_range, "hard_range": s.hard_range, "scale": s.scale,
                        "tier": s.tier, "value_class": s.value_class, "evidence_id": s.evidence_id,
                        "explore": explore_info(n)} for n, s in REGISTRY.items()],
        "states": [{"name": n, "equation": EQUATION_OF_STATE[n], "initial": float(b.x[i])} for i, n in enumerate(STATE_NAMES)],
        "baseline_activity": {"N1": float(b.N1), "N2": float(b.N2)},
        "derived_constants": {f: float(getattr(dv, f)) for f in dv.__dataclass_fields__},
        "solver": {"method": solver.method, "rtol": solver.rtol, "atol": solver.atol, "seed": solver.seed},
        "analysis": {"T_conf": an.T_conf, "w": an.w, "f_rec": an.f_rec, "f_band": an.f_band, "scale_mode": an.scale_mode,
                     "required_recovery": tuple(an.required_recovery), "grid_dt": an.grid_dt},
        "smoothing_epsilon": 0.01,
        "constraints": NUMERICAL_CONSTRAINTS,
        "config_hash": eng.config_hash, "frozen_config_hash": eb.FROZEN_CONFIG_HASH,
        "engine_version": eng.engine_version,
        "reproducibility": {"config_file": repro["config_file"], "config_hash": repro["config_hash"], "runs": repro["runs"],
                            "versions": repro["versions"]},
        "frozen_files": eb.frozen_status(),
        "implementation_notes": IMPLEMENTATION_NOTES,
    }


IMPLEMENTATION_NOTES: Tuple[str, ...] = (
    "The system is integrated as one closed set of 12 ordinary differential equations with the implicit Radau method; the "
    "tolerances above are part of the frozen configuration.",
    "The positive part $[x]_+$ is smoothed ($x^2/(x + \\epsilon_s)$ for $x > 0$, exactly $0$ otherwise) so that a baseline "
    "sitting on a threshold produces no drift.",
    "Algebraic quantities (firing rates, occupancies, drives) are recomputed from the 12 states at every evaluation; they have "
    "no state of their own.",
    "The Reference baseline and the derived constants are calibrated once from the frozen configuration so that the no-input "
    "system rests at its Reference values.",
    "Each condition has its own no-input baseline for the plasticity eligibility reference ($N_{1,\\mathrm{base}}$, $N_{2,\\mathrm{base}}$).",
    "All variables are dimensionless and normalized to the Reference baseline; no physical units are implied.",
)

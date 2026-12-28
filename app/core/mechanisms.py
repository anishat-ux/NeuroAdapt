"""Content and derived data for Section B (Mechanisms) of the Model Architecture page. No UI, no engine changes.
Everything that can be derived is derived from the existing registries (`architecture`, `equation_terms`, `mathtext`,
`evidence`, `param_guide`, `modules`); nothing is retyped. The only hand-written text is:
  * BACKGROUND: one or two sentences of general orientation per mechanism. They carry no citations, numbers or findings, are not
    part of the evidence registry and are labelled as such; the literature claims the project actually records come from the
    registry (`architecture.Mechanism.evidence`) with their recalled, unverified status.
  * ABSTRACTIONS / CANNOT_CONCLUDE: what the implementation leaves out and what must not be inferred from it. Each statement is a
    description of this model; tests check that every symbol they mention exists.
  * TERM_TITLES: a short readable name for each of the 37 engine terms (so no engine identifier is shown).
Biological claims therefore never come from this file: they come from the evidence registry, with its classification unchanged."""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
from . import architecture as AR
from . import equation_terms as ET
from . import evidence as EV
from . import mathtext as MT
from . import modules as MOD
from . import param_guide as PG
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

# ============================================================================================ readable names of the 37 terms
TERM_TITLES: Dict[str, str] = {
    "E1:target": "Dopamine input drive", "E1:relax": "Relaxation to rest",
    "E2:release": "Glutamate release", "E2:uptake": "Astrocytic uptake", "E2:other_loss": "Other glutamate loss",
    "E3:relax": "Calcium relaxation", "E3:dopamine_drive": "Dopamine drive of calcium", "E3:glutamate_drive": "Glutamate drive of calcium",
    "E4:tonic_a0": "Tonic nucleotide release", "E4:activity_release": "Activity-driven nucleotide release",
    "E4:astro_release_rhoA": "Astrocytic calcium-driven release", "E4:stress_efflux": "Stress-linked efflux",
    "E4:loss_kT": "Nucleotide loss", "E4:ectonucleotidase": "Ectonucleotidase conversion",
    "E5:tonic_aAd0": "Tonic adenosine release", "E5:conversion": "Adenosine from converted nucleotide", "E5:clearance": "Adenosine clearance",
    "E6:activation": "Activation of reactivity", "E6:decay": "Reactivity decay",
    "E7:production": "Cytokine production", "E7:clearance": "Cytokine clearance",
    "E8:recovery": "Recovery of uptake capacity", "E8:adaptive_up": "Adaptive upregulation", "E8:cytokine_suppression": "Cytokine suppression",
    "E8:exposure_suppression": "Dopamine-exposure suppression",
    "E9:potentiation": "D1 potentiation", "E9:depression": "D1 depression", "E9:recovery": "D1 relaxation to rest",
    "E10:potentiation": "D2 potentiation", "E10:depression": "D2 depression", "E10:recovery": "D2 relaxation to rest",
    "E11:glutamate": "Stress from glutamate", "E11:activity": "Stress from activity", "E11:cytokine": "Stress from cytokines",
    "E11:repair": "Repair of stress", "E12:refill": "Reserve refill", "E12:use": "Reserve use",
}

# ============================================================================================ authored content
BACKGROUND_CAPTION = ("Background statements are short, general orientation. They are not findings of this project, carry no "
                      "citations and are not part of the evidence registry. The literature claims the project actually records are "
                      "listed under *Evidence and uncertainty*, with their recalled and unverified citations.")

BACKGROUND: Dict[str, Tuple[str, ...]] = {
    "dopamine_input": (
        "Dopamine is a neuromodulator. In the striatum it acts mainly through two receptor families, D1-type and D2-type, which "
        "are largely expressed by different populations of medium spiny neurons.",
        "Experimental studies use a wide range of dopamine-elevating challenges, and the substance, dose, timing and release site "
        "differ widely between them, so a single generic input is a strong simplification."),
    "neuronal_activity": (
        "Striatal medium spiny neurons are commonly divided into D1-type and D2-type populations that respond differently to "
        "dopamine and receive input from the cortex, among other sources.",
        "Real neurons fire discrete spikes with rich dynamics. A population firing rate is a common but coarse summary."),
    "glutamate": (
        "Glutamate is the main excitatory neurotransmitter of the brain. Astrocytes help remove it from the extracellular space "
        "through transporters, so reduced clearance can let extracellular glutamate rise.",
        "How much glutamate is present between signalling events, and how it varies between preparations, is itself debated."),
    "calcium": (
        "Astrocytes show intracellular calcium signals that are widely studied as a readout of their activity.",
        "What these signals do functionally, and whether they trigger the release of ATP-like signalling molecules, is debated."),
    "purinergic": (
        "Cells can release ATP-like nucleotides into the extracellular space. Enzymes on cell surfaces convert them to adenosine, "
        "which acts on adenosine receptors of the A1 and A2A types.",
        "Microglia carry nucleotide-sensing receptors, including P2Y12 and P2X7 types, that are generally described as differing "
        "in how much nucleotide they need to respond."),
    "microglia": (
        "Microglia are the brain's resident immune cells. They can move between a surveillance state and reactive states and release "
        "signalling molecules such as cytokines.",
        "In the literature, 'reactive' is generally described as covering many different states rather than a single on/off switch."),
    "plasticity": (
        "The strength of synapses changes with experience. In the striatum, dopamine is thought to influence how coincident activity "
        "strengthens or weakens cortical inputs, with the D1-type and D2-type pathways responding differently.",),
    "stress": (
        "In real cells, stress and repair involve many specific processes.",),
    "switches": (
        "These switches stand for mechanisms whose existence, direction or size is contested or unsettled in the literature "
        "(the evidence below says which), plus one abstract bias knob that does not correspond to a measured biological quantity.",),
}

ABSTRACTIONS: Dict[str, Tuple[str, ...]] = {
    "dopamine_input": (
        "The input is one generic dopamine elevation: no substance, dose, release site or receptor binding is represented, and "
        "[[tau_D]] is one effective filter time constant, not release or reuptake kinetics.",
        "Pulses are rectangular and identical; the spacing and number are set by the protocol, not by any biological process."),
    "neuronal_activity": (
        "Two lumped populations, no individual cells, spikes or membrane potentials.",
        "Firing rates follow the current state instantaneously (quasi-steady); neuronal activity has no memory of its own. Memory in the "
        "model lies in the state variables, for example the synaptic strengths [[W1]], [[W2]] and the slow glial and stress variables."),
    "glutamate": (
        "One well-mixed glutamate pool normalized to its Reference value, not a concentration; no synaptic versus extrasynaptic compartments.",
        "Uptake is one saturable astrocytic term with a single capacity [[U]] standing for all astrocytic transporters; other removal routes are one linear loss term."),
    "calcium": (
        "One scalar with no spatial or subcellular structure.",
        "At the Reference defaults [[Ca]] is observational: it is computed and plotted, but no other equation reads it."),
    "purinergic": (
        "Two lumped pools and one conversion step; receptor occupancies follow the pools instantaneously.",
        "The P2X7-type threshold ratio [[r7]] is a normalized, uncalibrated ratio, not an affinity."),
    "microglia": (
        "One reactive fraction and one generic cytokine level; within these equations the cytokine loop only amplifies reactivity.",
        "No active homeostatic feedback or resolution process exists in the equations; recovery is passive decay only (see the not-represented list in Section A)."),
    "plasticity": (
        "A rate-based surrogate: the synaptic strengths [[W1]] and [[W2]] move between bounds under a dopamine-gated, activity-eligible "
        "drive, with no calcium-dependent synaptic mechanisms, spines or structural change.",
        "Two parts of the plasticity equations are switched off in the Reference: the D2-type potentiation term and the cytokine modulation of the gain (see the switches below)."),
    "stress": (
        "[[S]] and [[R]] are abstract indices with no operational definition in terms of measurable quantities.",
        "Stress is driven when glutamate, activity or cytokines exceed fixed thresholds; the thresholds are exploratory placeholders."),
    "switches": (
        "A switch set to $0$ removes a term or a dependence from the Reference simulation; it is a modelling choice, not a measurement.",
        "[[M]] enters only the cortical drive and has no biological counterpart."),
}

CANNOT_CONCLUDE: Dict[str, Tuple[str, ...]] = {
    "dopamine_input": ("That any real stimulation protocol maps onto these pulses, or that the model's response to them predicts a real response.",),
    "neuronal_activity": ("That real striatal populations compute a sigmoid of a summed drive, or that these two populations are the only relevant ones.",
                          "That dopamine facilitates D1 and suppresses D2 drive in the way and size shown: the registry records this direction as state dependent (E16)."),
    "glutamate": ("That real extracellular glutamate or transporter capacity follows these equations, or that the suppression of uptake by cytokines and by dopamine exposure has the sign shown: the registry records both as contested (E02, E03).",),
    "calcium": ("That astrocytic calcium is functionally irrelevant. The coupling is off because it is contested (see the evidence), not because calcium is known to be inert.",),
    "purinergic": ("That the model's thresholds, affinities or conversion rates match real tissue.",),
    "microglia": ("That the model's persistent high-stress state (reached for some protocols and parameter settings, not in every run) implies persistent glial reactivity in biology: the project's literature review found no support for that reading in the sources it retrieved.",),
    "plasticity": ("That the model's synaptic strengths correspond to real synaptic changes, or that an equation form shown here has been validated.",
                   "That real plasticity follows the dopamine-present / dopamine-absent rule used here: the registry notes that real plasticity is bidirectional and depends on more factors (E17)."),
    "stress": ("That a high value of $S$ corresponds to damage, disease or any measured biomarker.",),
    "switches": ("That a mechanism is absent in biology because its switch is $0$, or that setting a switch above $0$ describes a real condition.",),
}

#: Omissions of Section A that bear on each mechanism (keys of `architecture.OMISSIONS`).
MECH_OMISSIONS: Dict[str, Tuple[str, ...]] = {
    "dopamine_input": ("lumping",), "neuronal_activity": ("membrane", "space"), "glutamate": ("lumping", "space"),
    "calcium": ("lumping",), "purinergic": ("receptor_trafficking", "other_transmitters"),
    "microglia": ("homeostatic_feedback", "resolution", "glial_states", "lumping"), "plasticity": ("receptor_trafficking",),
    "stress": (), "switches": (),
}

#: Diagram panels (keys of `architecture.DIAGRAM_GROUPS`) in which each mechanism's variables are drawn.
MECH_GROUPS: Dict[str, Tuple[str, ...]] = {
    "dopamine_input": ("transmitters",), "neuronal_activity": ("neurons",), "glutamate": ("transmitters", "astro"),
    "calcium": ("astro",), "purinergic": ("purinergic",), "microglia": ("microglia",), "plasticity": ("plasticity",),
    "stress": ("plasticity",), "switches": (),
}

#: Short panel names for buttons (the full titles are too long for a button on a narrow screen).
GROUP_SHORT = {"transmitters": "Extracellular signals", "neurons": "Neurons", "astro": "Astrocytes", "purinergic": "Purinergic signaling",
               "microglia": "Microglia", "plasticity": "Plasticity, stress and repair"}
PROTOCOL_PARAMETERS = ("A", "tau_p", "n", "T_int", "T_rec")


def number_tex(v: float) -> str:
    """A number as KaTeX: plain for ordinary sizes, `m \\times 10^{e}` for very small or large ones (so a minus sign is a
    superscript, never a subtraction)."""
    if v == 0:
        return "0"
    if abs(v) < 1e-3 or abs(v) >= 1e5:
        m, e = f"{v:.3e}".split("e")
        return f"{float(m):g}\\times10^{{{int(e)}}}"
    return f"{v:.4g}"
PROTOCOL_ROLE = {"tau_p": "Sets how long each pulse holds the input $\\varepsilon(t)$ on.", "n": "Sets how many pulses the schedule contains.",
                 "T_int": "Sets the spacing between pulse onsets.", "T_rec": "Sets only how long the run continues after the last pulse; it enters no equation."}


# ============================================================================================ derived data
def term_title(term: ET.Term) -> str:
    return TERM_TITLES[term.id]


def reference_status(m: AR.Mechanism) -> Dict[str, str]:
    """How the mechanism behaves in the frozen Reference, derived from the verified graph."""
    if m.number == 9:
        return {"kind": "disabled", "label": "Not active in the Reference",
                "detail": "Every switch is $0$ in the frozen Reference, so none of these mechanisms acts in the Reference simulation."}
    if m.states and not any(L["active"] for s in m.states for L in AR.links_of(s)["outgoing"]):
        return {"kind": "observational", "label": "Observational in the Reference",
                "detail": "Computed and plotted, but no other variable depends on it at the frozen defaults."}
    off = [t for t in m.terms if not t.active or t.disabled_sources]
    if off:
        return {"kind": "active", "label": "Active in the Reference",
                "detail": f"{len(off)} of its terms {'has' if len(off) == 1 else 'have'} a switched-off part (see below)."}
    return {"kind": "active", "label": "Active in the Reference", "detail": ""}


@lru_cache(maxsize=None)
def direct_parameters(key: str) -> Tuple[str, ...]:
    """Registry parameters written directly in the mechanism's terms, relations and helper definitions (not those that reach it
    only through another mechanism's quantities)."""
    m = AR.BY_KEY[key]
    if m.number == 9:
        return tuple(AR.SWITCH_PARAMETERS) + ("M",)
    found = set()
    for t in m.terms:
        found |= set(t.direct_parameters)
    for a in m.algebraics:
        defs = [MT.RELATIONS.get(a, "")] + list(MT.RELATION_HELPERS.get(a, {}).values())
        for tex in defs:
            if tex:
                found |= {s for s in MT.symbols_in(tex.split("=", 1)[-1]) if s in REGISTRY}
    for e in m.equations:
        for tex in MT.EQUATION_HELPERS.get(e, {}).values():
            found |= {s for s in MT.symbols_in(tex.split("=", 1)[1]) if s in REGISTRY}
    if m.number == 1:
        found |= set(PROTOCOL_PARAMETERS)
    return tuple(p for p in REGISTRY if p in found)


def indirect_parameter_count(key: str) -> int:
    m = AR.BY_KEY[key]
    return len(set(m.parameters) - set(direct_parameters(key)))


def where_used(key: str, param: str) -> List[str]:
    """Readable places in the mechanism where the parameter is written: term titles and relation symbols (typeset)."""
    m = AR.BY_KEY[key]
    if m.number == 9:
        card = next(c for c in AR.switch_cards() if c["param"] == param)
        out = [f"{ET.TERMS[t].equation} \u00b7 {term_title(ET.TERMS[t])} (whole term)" for t in card["terms_off"]]
        out += [f"{ET.TERMS[t].equation} \u00b7 {term_title(ET.TERMS[t])}: dependence on {MT.inline(s)}" for t, s in card["dependencies_off"]]
        if param == "M":
            out.append(f"relation {MT.inline('u')}")
        return out
    out = [f"{t.equation} \u00b7 {term_title(t)}" for t in m.terms if param in t.direct_parameters]
    for a in m.algebraics:
        for tex in [MT.RELATIONS.get(a, "")] + list(MT.RELATION_HELPERS.get(a, {}).values()):
            if tex and param in MT.symbols_in(tex.split("=", 1)[-1]):
                out.append(f"relation {MT.inline(a)}")
                break
    if param in PROTOCOL_ROLE:
        out.append(PROTOCOL_ROLE[param])
    return list(dict.fromkeys(out))


def parameter_rows(key: str) -> List[Dict[str, object]]:
    rows = []
    for p in direct_parameters(key):
        spec = REGISTRY[p]
        g = PG.GUIDE.get(p)
        ev = [r["id"] for r in EV.rows() if p in EV.tokens(r["parameter_symbols"])]
        rows.append({"param": p, "symbol": MT.inline(p), "name": g.name if g else MT.description(p), "unit": MT.unit(spec.unit),
                     "reference": None if spec.default is None else float(spec.default),
                     "reference_text": ("not set: it takes the value of " + MT.inline("K_A2A")) if spec.default is None else f"${float(spec.default):g}$ {MT.unit(spec.unit)}",
                     "where": where_used(key, p),
                     "increase": g.increase if g else "", "decrease": g.decrease if g else "",
                     "explore": AR.explore_info(p), "evidence_ids": ev, "value_status": PG.evidence_status(p)})
    return rows


def derived_constants(key: str) -> List[Dict[str, object]]:
    """Constants fixed once by the Reference calibration (not parameters) that are written directly in the mechanism."""
    m = AR.BY_KEY[key]
    found = {c for t in m.terms for c in t.direct if c in MT._DERIVED_CONSTANTS}
    for a in m.algebraics:
        found |= {c for c in MT.symbols_in(MT.RELATIONS.get(a, "").split("=", 1)[-1]) if c in MT._DERIVED_CONSTANTS}
    f = AR.foundations()["derived_constants"]
    return [{"name": c, "symbol": MT.inline(c), "value": f[c]} for c in MT._DERIVED_CONSTANTS if c in found]


def term_rows(key: str) -> List[Dict[str, object]]:
    m = AR.BY_KEY[key]
    return [{"id": t.id, "equation": t.equation, "title": term_title(t), "latex": t.latex, "effect": t.effect, "active": t.active,
             "switch": t.switch, "disabled_sources": t.disabled_sources, "destination": t.destination, "role": t.role,
             "sources": t.sources, "parameters": t.parameters} for t in m.terms]


def equation_blocks(key: str) -> List[Dict[str, str]]:
    """Main equations with their helper definitions, straight from the mathematical registry."""
    return [{"id": e, "latex": MT.full_equation(e)} for e in AR.BY_KEY[key].equations]


def relation_blocks(key: str) -> List[Dict[str, str]]:
    return [{"name": a, "latex": MT.full_relation(a)} for a in AR.BY_KEY[key].relations]


def connection_for(src: str, dst: str) -> str:
    """Key of the Section A connection (drawn arrow) that carries a link, for the cross-links."""
    for sg in AR.segments():
        if (src, dst) in sg.links:
            return sg.key
    return f"local:{src}>{dst}"


def mechanism_links(key: str) -> List[Tuple[str, str]]:
    """Every verified link whose source or destination is one of the mechanism's variables (state-to-state and from the input)."""
    m = AR.BY_KEY[key]
    own = set(m.states) | ({AR.INPUT_NODE} if m.number == 1 else set())
    if m.number == 9:
        return [(L["source"], L["destination"]) for L in AR.graph()["links"] if not L["active"] or L["inactive_terms"]]
    out = [(L["source"], L["destination"]) for L in AR.graph()["links"] + AR.graph()["input_links"]
           if L["source"] in own or L["destination"] in own]
    if m.number == 2:
        out = [(L["source"], L["destination"]) for L in m.passes_through]
    return list(dict.fromkeys(out))


def connection_groups(key: str) -> Dict[str, List[dict]]:
    """{'upstream': [...], 'downstream': [...]} grouped by the mechanism at the other end; each entry lists links with status."""
    m = AR.BY_KEY[key]
    def pack(d):
        return [{"other": AR.BY_NUMBER[n].title if n in AR.BY_NUMBER else "Protocol input", "number": n,
                 "links": [(L["source"], L["destination"], L["active"]) for L in ls]} for n, ls in sorted(d.items())]
    return {"upstream": pack(m.upstream), "downstream": pack(m.downstream)}


def plain_registry_text(text: str) -> str:
    """Registry prose with markdown code backticks removed (so identifiers in it are typeset like everywhere else) and the ASCII
    arrow '->' set as an arrow. Only typography changes; the words are unchanged."""
    return (text or "").replace("`", "").replace("->", "\u2192")


def evidence_rows(key: str) -> List[Dict[str, object]]:
    m = AR.BY_KEY[key]
    return [{"row": r, "standing": AR.standing(r)} for r in m.evidence]


def evidence_gaps(key: str) -> List[str]:
    """Direct parameters of the mechanism with no dedicated evidence-registry entry (stated, not filled)."""
    return [p for p in direct_parameters(key) if not any(p in EV.tokens(r["parameter_symbols"]) for r in EV.rows())]


def overview() -> List[Dict[str, object]]:
    out = []
    for m in AR.MECHANISMS:
        st = reference_status(m)
        out.append({"number": m.number, "key": m.key, "title": m.title, "status": st, "variables": m.variables if m.number != 9 else (),
                    "states": m.states, "equations": m.equations, "terms": len(m.terms),
                    "parameters": len(direct_parameters(m.key)), "evidence": len(m.evidence), "standing": m.standing_counts,
                    "groups": MECH_GROUPS[m.key]})
    return out


def omissions_for(key: str) -> List[AR.Omission]:
    return [AR.OMISSION_BY_KEY[k] for k in MECH_OMISSIONS[key]]


def module_for(key: str) -> Optional[MOD.Module]:
    m = AR.BY_KEY[key]
    return MOD.BY_KEY.get(m.module_keys[0]) if m.module_keys else None

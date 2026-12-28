"""Data for Section C (Interactions) of the Model Architecture page. No UI, no engine changes, no second graph.
Every interaction shown on the page is a `LinkInfo` built from a link of the verified dependency graph (`architecture.graph()`: the
38 state-to-state links and the 6 links from the protocol input) and the engine terms responsible for it (`equation_terms.TERMS`).
What this module adds is classification and aggregation, all derived:
  * origin / target mechanism of a link (`architecture.MECH_OF_VARIABLE`; the protocol input is its own origin, "input"),
  * `direct`: the source symbol is written in at least one responsible term; `mediated`: the dependence also (or only) runs through
    algebraic quantities (`architecture.path_mediators`, read from the verified relations); `via_neuronal`: it runs through the
    neuronal-activity mediator,
  * status under the Reference (`active`, `inactive_terms`, `switches`) exactly as in the graph,
  * evidence entries attached to the responsible terms (`equation_terms.Term.evidence`), with the registry's own standing.
An edge here is a mathematical dependence in the equations. Nothing in this module says that it is a biological interaction."""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
from . import architecture as AR
from . import equation_terms as ET
from . import evidence as EV
from . import mathtext as MT
from . import mechanisms as X
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

INPUT = "input"
#: Mechanisms that own at least one state variable (the others, 2 and 9, can be neither the origin nor the target of a link).
STATE_MECHANISMS: Tuple[int, ...] = tuple(m.number for m in AR.MECHANISMS if m.states)
ORIGINS: Tuple[object, ...] = (INPUT,) + STATE_MECHANISMS
TARGETS: Tuple[int, ...] = STATE_MECHANISMS


@dataclass(frozen=True)
class LinkInfo:
    source: str                    # a state, or `input`
    destination: str               # a state
    origin: object                 # mechanism number, or `input`
    target: int
    terms: Tuple[str, ...]         # ids of the engine terms responsible
    inactive_terms: Tuple[str, ...]
    active: bool                   # present at the frozen defaults (at least one responsible term is active)
    switches: Tuple[str, ...]      # switches responsible for the inactive part
    direct: bool                   # the source symbol is written in a responsible term
    mediated: bool                 # the dependence also (or only) runs through algebraic quantities
    mediators: Tuple[str, ...]
    via_neuronal: bool             # ... through the neuronal-activity mediator
    evidence_ids: Tuple[str, ...]

    @property
    def pair(self) -> Tuple[str, str]:
        return (self.source, self.destination)

    @property
    def partly_disabled(self) -> bool:
        return self.active and bool(self.inactive_terms)

    @property
    def route(self) -> str:
        if self.direct and self.mediated:
            return "both"
        return "direct" if self.direct else "mediated"


def _source_symbol(source: str) -> str:
    return "eps" if source == INPUT else source


@lru_cache(maxsize=1)
def links() -> Tuple[LinkInfo, ...]:
    out = []
    for L in AR.graph()["links"] + AR.graph()["input_links"]:
        terms = [ET.TERMS[t] for t in L["terms"]]
        sym = _source_symbol(L["source"])
        direct = any(sym in MT.symbols_in(t.latex) for t in terms)
        mediators = tuple(L["mediators"])
        origin = INPUT if L["source"] == INPUT else AR.MECH_OF_VARIABLE[L["source"]]
        inactive = tuple(L["inactive_terms"])
        out.append(LinkInfo(L["source"], L["destination"], origin, AR.MECH_OF_VARIABLE[L["destination"]], tuple(L["terms"]),
                            inactive, bool(L["active"]), _switches(L["source"], terms, inactive), direct, bool(mediators), mediators,
                            bool(L["via_hub"]), ()))
    # evidence needs the finished LinkInfo (mediators), so it is attached in a second pass
    return tuple(_with_evidence(L) for L in out)


def _switches(source: str, terms: List[ET.Term], inactive: Tuple[str, ...]) -> Tuple[str, ...]:
    """Switches responsible for the disabled part of a link: the switch of every wholly disabled term, and the switch that removes
    this source from a term (`disabled_sources`)."""
    sw = {t.switch for t in terms if t.id in inactive and t.switch}
    sw |= {w for t in terms for s, w in t.disabled_sources if s == source}
    return tuple(sorted(sw, key=AR.SWITCH_PARAMETERS.index))


def _relation_params(name: str) -> set:
    return {s for s in MT.symbols_in(MT.RELATIONS.get(name, "").split("=", 1)[-1]) if s in REGISTRY}


def _evidence_rows(L: LinkInfo) -> Dict[str, dict]:
    """Registry rows about what is written in this connection. A row counts when it names the equation of a responsible term (or a
    mediating quantity of the connection) AND a parameter that is written in that term or in the relation of a mediating quantity.
    One level only (no transitive closure), so a link is not credited with evidence about distant parameters. Links with no such row
    are purely mathematical dependences."""
    out: Dict[str, dict] = {}
    med_params = set().union(*[_relation_params(m) for m in L.mediators]) if L.mediators else set()
    for r in EV.rows():
        eq, pp = AR._norm_tokens(r["equation_ids"]), EV.tokens(r["parameter_symbols"])
        for tid in L.terms:
            t = ET.TERMS[tid]
            if (t.equation in eq or any(m in eq for m in L.mediators)) and pp & (set(t.direct_parameters) | med_params):
                out[r["id"]] = r
    return out


def _with_evidence(L: LinkInfo) -> LinkInfo:
    from dataclasses import replace
    return replace(L, evidence_ids=tuple(sorted(_evidence_rows(L))))


def link(source: str, destination: str) -> LinkInfo:
    return next(L for L in links() if L.source == source and L.destination == destination)


def name_of_origin(o) -> str:
    return "Protocol input (external)" if o == INPUT else f"{o} \u00b7 {AR.BY_NUMBER[o].title}"


def short_origin(o) -> str:
    return "Input" if o == INPUT else str(o)


# ------------------------------------------------------------------------------------------------ mechanism-to-mechanism
def cell(origin, target) -> List[LinkInfo]:
    return [L for L in links() if L.origin == origin and L.target == target]


def matrix() -> Dict[Tuple[object, int], List[LinkInfo]]:
    return {(o, t): cell(o, t) for o in ORIGINS for t in TARGETS}


def cell_status(ls: List[LinkInfo]) -> str:
    """'none', 'active' (all links present in the Reference), 'mixed' (some disabled or partly disabled) or 'disabled' (all disabled)."""
    if not ls:
        return "none"
    if all(not L.active for L in ls):
        return "disabled"
    return "mixed" if any((not L.active) or L.partly_disabled for L in ls) else "active"


def pair_options() -> List[Tuple[object, int, int]]:
    """(origin, target, number of links) for every non-empty cell of the matrix, in reading order."""
    return [(o, t, len(cell(o, t))) for o in ORIGINS for t in TARGETS if cell(o, t)]


def pair_key(origin, target) -> str:
    return f"{origin}>{target}"


def parse_pair_key(key: str) -> Tuple[object, int]:
    o, t = key.split(">")
    return (INPUT if o == INPUT else int(o)), int(t)


def term_titles(L: LinkInfo) -> List[str]:
    return [f"{ET.TERMS[t].equation} \u00b7 {X.TERM_TITLES[t]}" for t in L.terms]


def link_evidence(L: LinkInfo) -> List[dict]:
    """Registry rows attached to the responsible terms, with their standing (never upgraded)."""
    by_id = _evidence_rows(L)
    return [{"row": by_id[i], "standing": AR.standing(by_id[i])} for i in sorted(by_id)]


# ------------------------------------------------------------------------------------------------ overview numbers
def overview_counts() -> Dict[str, int]:
    ls = links()
    state_links = [L for L in ls if L.origin != INPUT]
    return {"state_links": len(state_links), "state_active": sum(L.active for L in state_links),
            "state_disabled": sum(not L.active for L in state_links), "input_links": len(ls) - len(state_links),
            "via_neuronal": sum(L.via_neuronal for L in ls), "direct_only": sum(L.route == "direct" for L in ls),
            "mediated_only": sum(L.route == "mediated" for L in ls), "both": sum(L.route == "both" for L in ls),
            "partly_disabled": sum(L.partly_disabled for L in ls), "with_evidence": sum(bool(L.evidence_ids) for L in ls),
            "without_evidence": sum(not L.evidence_ids for L in ls), "total": len(ls)}


# ------------------------------------------------------------------------------------------------ mediators and shared variables
def mediator_rows() -> List[Dict[str, object]]:
    """Every algebraic quantity that lies on a dependence path, with the links that run through it."""
    out = []
    for a in AR.ALGEBRAIC_NAMES:
        ls = [L for L in links() if a in L.mediators]
        if ls:
            out.append({"name": a, "label": AR.label_with_symbol(a), "owner": AR.MECH_OF_VARIABLE[a], "links": len(ls),
                        "active": sum(L.active for L in ls), "neuronal": a in AR.HUB_VARIABLES})
    return sorted(out, key=lambda r: (-r["links"], r["name"]))


def neuronal_mediator() -> Dict[str, object]:
    ls = [L for L in links() if L.via_neuronal]
    return {"quantities": AR.HUB_VARIABLES, "links": ls, "origins": sorted({L.source for L in ls}, key=lambda s: (s != INPUT, s)),
            "targets": sorted({L.destination for L in ls}, key=STATE_NAMES.index)}


def shared_signals(min_mechanisms: int = 3) -> List[Dict[str, object]]:
    """States on which at least `min_mechanisms` other mechanisms depend (outgoing links), from the verified graph."""
    out = []
    for s in STATE_NAMES:
        ls = [L for L in links() if L.source == s and L.target != AR.MECH_OF_VARIABLE[s]]
        mechs = sorted({L.target for L in ls})
        if len(mechs) >= min_mechanisms:
            out.append({"name": s, "owner": AR.MECH_OF_VARIABLE[s], "mechanisms": mechs, "links": len(ls), "active": sum(L.active for L in ls)})
    return sorted(out, key=lambda r: (-len(r["mechanisms"]), r["name"]))


def convergence_points(min_mechanisms: int = 3) -> List[Dict[str, object]]:
    """States that depend on at least `min_mechanisms` other mechanisms (incoming links)."""
    out = []
    for s in STATE_NAMES:
        ls = [L for L in links() if L.destination == s and L.origin not in (AR.MECH_OF_VARIABLE[s],)]
        origins = sorted({L.origin for L in ls}, key=lambda o: (o != INPUT, o if o != INPUT else 0))
        if len(origins) >= min_mechanisms:
            out.append({"name": s, "owner": AR.MECH_OF_VARIABLE[s], "origins": origins, "links": len(ls)})
    return sorted(out, key=lambda r: (-len(r["origins"]), r["name"]))


# ------------------------------------------------------------------------------------------------ active and inactive
def switch_rows() -> List[Dict[str, object]]:
    """For each switch: where it enters and which links it removes (wholly or in part) in the Reference."""
    rows = []
    cards = {c["param"]: c for c in AR.switch_cards()}
    for p in AR.SWITCH_PARAMETERS:
        c = cards[p]
        whole = [L for L in links() if not L.active and p in L.switches]
        part = [L for L in links() if L.partly_disabled and p in L.switches]
        rows.append({"param": p, "description": AR.REGISTRY[p].description, "default": float(AR.REGISTRY[p].default),
                     "terms_off": c["terms_off"], "dependencies_off": c["dependencies_off"], "links_disabled": whole,
                     "links_partly": part, "evidence": c["evidence"], "standings": c["standings"]})
    return rows


def partly_disabled_links() -> List[LinkInfo]:
    return [L for L in links() if L.partly_disabled]


# ------------------------------------------------------------------------------------------------ protocol input
def input_rows() -> List[LinkInfo]:
    return [L for L in links() if L.origin == INPUT]


def reach_layers() -> Dict[str, int]:
    """Structural distance from the protocol input over the links that are ACTIVE in the Reference: step 1 = states whose
    equations depend on the input (directly or through mediators), step k+1 = states that depend on a step-k state. It counts
    dependency steps, not elapsed time."""
    layer: Dict[str, int] = {L.destination: 1 for L in input_rows() if L.active}
    k = 1
    while True:
        new = {L.destination for L in links() if L.origin != INPUT and L.active and layer.get(L.source) == k and L.destination not in layer}
        if not new:
            break
        k += 1
        layer.update({s: k for s in new})
    return layer


def reach_by_step() -> List[Tuple[int, List[str]]]:
    lay = reach_layers()
    return [(k, [s for s in STATE_NAMES if lay[s] == k]) for k in sorted(set(lay.values()))]


def two_way_pairs() -> List[Tuple[str, str]]:
    """Pairs of state variables that each appear in the other's equation, over the dependences present in the Reference."""
    have = {L.pair for L in links() if L.origin != INPUT and L.active}
    return [(a, b) for a in STATE_NAMES for b in STATE_NAMES if STATE_NAMES.index(a) < STATE_NAMES.index(b) and (a, b) in have and (b, a) in have]


def input_components() -> Dict[str, str]:
    return {"pulse indicator": MT.inline("eps"), "amplitude": MT.inline("A"), "cortical drive": MT.inline("u")}

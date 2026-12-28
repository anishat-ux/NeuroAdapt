"""Data for Section D (Explore a mechanism) of the Model Architecture page. No UI and no engine changes.
Everything here is read from the existing registries: the variable cards of `architecture`, the terms of `equation_terms`, the
parameter guide (`param_guide`), the slider catalogue (`controls`), the modules of `modules` (for the live comparison) and the
evidence registry. It adds only:
  * `direct_parameters(name)`: the registry parameters WRITTEN in a variable's own equation (or relation) and its helpers, so the
    list a user sees is short and every entry is literally in the shown mathematics;
  * `definition_inputs(name)`: what an algebraic quantity is computed from (states, other computed quantities, parameters, constants);
  * `explore_handoff(...)`: a validated request to open Explore with one slider set. It changes nothing by itself: Explore applies
    it to its own inputs, and the simulation runs only when the user presses Run simulation there.
A parameter's "raising / lowering" text is the parameter guide's statement about the model's equations; it is not a biological
effect, and the page says so."""
from __future__ import annotations
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
from . import architecture as AR
from . import controls as C
from . import engine_bridge as eb
from . import equation_terms as ET
from . import mathtext as MT
from . import mechanisms as X
from . import modules as MOD
from . import param_guide as PG
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

#: Quantities the engine bridge exports over time (the 12 states and these algebraics) can be plotted; the rest are shown as values.
PLOTTABLE = frozenset(STATE_NAMES) | frozenset(eb.ALGEBRAIC_OUTPUTS)
HANDOFF_KEY = "ex_handoff"          # session-state key Explore reads once (see app/views/explore.py)


# ------------------------------------------------------------------------------------------------ choosing a quantity
def options() -> List[Tuple[str, str]]:
    """(name, group label) for the 12 states and the 26 computed quantities, grouped by mechanism, states first."""
    out = []
    for m in AR.MECHANISMS:
        for s in m.states:
            out.append((s, f"{m.number} \u00b7 {m.title}"))
        for a in m.algebraics:
            out.append((a, f"{m.number} \u00b7 {m.title}"))
    return out


def kind_label(name: str) -> str:
    if name in STATE_NAMES:
        return "State variable (evolved by the equations)"
    if name in AR.HUB_VARIABLES:
        return "Computed quantity, part of the neuronal-activity mediator (not a state variable)"
    return "Computed quantity (recomputed from the states; no state of its own)"


# ------------------------------------------------------------------------------------------------ what it is computed from
def _def_rhs(name: str) -> List[str]:
    tex = [MT.RELATIONS[name]] if name in MT.RELATIONS else []
    tex += list(MT.RELATION_HELPERS.get(name, {}).values())
    return [t.split("=", 1)[1] for t in tex]


def definition_inputs(name: str) -> Dict[str, Tuple[str, ...]]:
    """For a computed quantity: the symbols written in its relation (and helper), split by kind."""
    syms = list(dict.fromkeys(s for t in _def_rhs(name) for s in MT.symbols_in(t)))
    return {"states": tuple(s for s in syms if s in STATE_NAMES),
            "computed": tuple(s for s in syms if s in AR.ALGEBRAIC_NAMES and s != name),
            "parameters": tuple(s for s in syms if s in REGISTRY),
            "constants": tuple(s for s in syms if s in MT._DERIVED_CONSTANTS),
            "input": tuple(s for s in syms if s == "eps")}


@lru_cache(maxsize=None)
def direct_parameters(name: str) -> Tuple[str, ...]:
    """Registry parameters written in the variable's own equation (terms + helpers) or relation (+ helper), registry order."""
    found = set()
    if name in STATE_NAMES:
        eq = EQUATION_OF_STATE[name]
        for t in ET.terms_of(eq):
            found |= set(t.direct_parameters)
        for h in MT.EQUATION_HELPERS.get(eq, {}).values():
            found |= {s for s in MT.symbols_in(h.split("=", 1)[1]) if s in REGISTRY}
    else:
        found |= set(definition_inputs(name)["parameters"])
    return tuple(p for p in REGISTRY if p in found)


# ------------------------------------------------------------------------------------------------ parameters and Explore
def slider_spec(param: str) -> Optional[Dict[str, object]]:
    """The Explore slider of a parameter: its session key, its discrete options and its Reference value; None if Explore has none."""
    if param == "M":
        return {"key": "ctl_M", "options": [float(x) for x in C.M_OPTIONS], "reference": 0.0, "kind": "bias", "needs_altered": True}
    c = C.BY_PARAM.get(param)
    if c is None:
        return None
    return {"key": f"ctl_{param}", "options": list(c.options()), "reference": float(c.default), "kind": c.kind,
            "needs_altered": c.kind == "model"}


def parameter_rows(name: str) -> List[Dict[str, object]]:
    rows = []
    for p in direct_parameters(name):
        spec = REGISTRY[p]
        g = PG.GUIDE.get(p)
        rows.append({"param": p, "symbol": MT.inline(p), "name": g.name if g else MT.description(p),
                     "reference": None if spec.default is None else float(spec.default),
                     "unit": MT.unit(spec.unit), "increase": g.increase if g else "", "decrease": g.decrease if g else "",
                     "explore": AR.explore_info(p), "slider": slider_spec(p), "value_status": PG.evidence_status(p)})
    return rows


def explore_handoff(param: str, value: float) -> Dict[str, object]:
    """A request for Explore to show one slider at `value`. Validated against the slider catalogue: the value must be one of
    the slider's own options. Model parameters (and the bias knob) are only adjustable in a hypothetical altered condition, so the
    request also asks Explore to select that condition; the Reference itself is never modified."""
    spec = slider_spec(param)
    if spec is None:
        raise ValueError(f"{param} has no Explore slider: {AR.explore_info(param)['reason']}")
    if float(value) not in spec["options"]:
        raise ValueError(f"{value} is not an option of the {param} slider")
    return {"param": param, "key": spec["key"], "value": float(value), "altered": bool(spec["needs_altered"])}


# ------------------------------------------------------------------------------------------------ the card
def card(name: str) -> Dict[str, object]:
    """The Stage 1 variable card plus what Section D adds (parameters written in its mathematics, inputs, plot, comparison)."""
    c = dict(AR.variable_card(name))
    m = AR.BY_NUMBER[c["mechanism"]]
    c["kind_label"] = kind_label(name)
    c["mechanism_title"] = m.title
    c["parameter_rows"] = parameter_rows(name)
    c["inputs"] = None if name in STATE_NAMES else definition_inputs(name)
    c["plottable"] = name in PLOTTABLE
    c["modules"] = [MOD.BY_KEY[k] for k in m.module_keys if k in MOD.BY_KEY]
    c["limitations"] = X.ABSTRACTIONS[m.key]
    c["cannot_conclude"] = X.CANNOT_CONCLUDE[m.key]
    c["term_rows"] = [{"id": t.id, "title": X.TERM_TITLES[t.id], "latex": t.latex, "active": t.active, "switch": t.switch,
                       "disabled_sources": t.disabled_sources} for t in (ET.terms_of(c["equation_id"]) if c["equation_id"] else ())]
    used = AR.uses(name)
    c["read_by_terms"] = [{"id": t, "title": X.TERM_TITLES[t], "equation": ET.TERMS[t].equation, "destination": ET.TERMS[t].destination}
                          for t in used["terms"]]
    c["read_by_relations"] = list(used["relations"])
    return c


def default_module(name: str) -> str:
    """Module whose live comparison is offered first: the variable's own module when its mechanism has one, else the first module
    that lists it among its primary variables, else the first module with adjustable controls."""
    m = AR.BY_NUMBER[AR.MECH_OF_VARIABLE[name]]
    own = [k for k in m.module_keys if k in MOD.BY_KEY and MOD.BY_KEY[k].params]
    if own:
        return own[0]
    for mod in MOD.MODULES:
        if name in mod.primary and mod.params:
            return mod.key
    return next(mod.key for mod in MOD.MODULES if mod.params)


def comparable_modules() -> List[str]:
    return [m.key for m in MOD.MODULES if m.params]

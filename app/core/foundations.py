"""Data for Section E (Mathematical foundations) of the Model Architecture page. No UI and no engine changes.
Equations, relations, terms, parameters, constants, initial conditions and solver settings come from the engine and the existing
registries (`mathtext`, `equation_terms`, `architecture.foundations()`, `mechanisms`, `explorer`, the parameter and evidence
registries). The few mathematical definitions that were not yet typeset (the Reference calibration of the derived constants and the
protocol input) live in `mathtext.CALIBRATION*` / `mathtext.INPUT_FUNCTION`, and tests/test_foundations.py verifies each against the
engine. This module only classifies and groups."""
from __future__ import annotations
import re
from functools import lru_cache
from typing import Dict, List, Optional, Tuple
from . import architecture as AR
from . import controls as C
from . import engine_bridge as eb
from . import equation_terms as ET
from . import explorer as EXP
from . import mathtext as MT
from . import mechanisms as X
from . import param_guide as PG
from neuroadapt_model.params import EPS_S, PROTOCOL_NAMES  # noqa: E402
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

#: Parameters that enter only through a quantity derived from them (the engine stores 1/tau_W and the effective K_A2A,m).
VIA_PROPERTY = {"inv_tau_W1": "tau_W1", "inv_tau_W2": "tau_W2"}
ROLE_LABEL = {
    "equation": "Written in an equation or relation",
    "property": "Enters through a quantity derived from it",
    "calibration": "Enters only the Reference calibration of the derived constants",
    "protocol_eq": "Protocol input, written in E1",
    "protocol": "Protocol timing (sets the input function; in no equation)",
}


# ------------------------------------------------------------------------------------------------ where a symbol is written
def _tex_sources() -> List[Tuple[str, str]]:
    """(place, LaTeX right-hand side) for every equation term, helper and relation."""
    out = [(t.equation, t.latex) for t in ET.TERMS.values()]
    out += [(e, h.split("=", 1)[1]) for e, d in MT.EQUATION_HELPERS.items() for h in d.values()]
    out += [(f"rel:{k}", v.split("=", 1)[1]) for k, v in MT.RELATIONS.items()]
    out += [(f"rel:{k}", h.split("=", 1)[1]) for k, d in MT.RELATION_HELPERS.items() for h in d.values()]
    return out


@lru_cache(maxsize=None)
def written_in(param: str) -> Tuple[str, ...]:
    """Equations (E-numbers) and relations (`rel:name`) in which the parameter's symbol is written."""
    target = VIA_PROPERTY.get(param, param)
    places = [p for p, tex in _tex_sources() if target in MT.symbols_in(tex)]
    eqs = sorted({p for p in places if not p.startswith("rel:")}, key=lambda e: int(e[1:]))
    rels = [p for p in dict.fromkeys(places) if p.startswith("rel:")]
    return tuple(eqs) + tuple(rels)


def calibration_uses(param: str) -> Tuple[str, ...]:
    """Derived constants (and anchors) whose calibration formula contains the parameter."""
    out = [k for k, tex in {**MT.CALIBRATION_ANCHORS, **MT.CALIBRATION}.items() if param in MT.symbols_in(tex.split("=", 1)[1])]
    if param in MT.symbols_in(MT.MR0_CONDITION):
        out.append("Mr0")
    return tuple(dict.fromkeys(out))


def role(param: str) -> str:
    if param in PROTOCOL_NAMES:
        return "protocol_eq" if written_in(param) else "protocol"
    if param in VIA_PROPERTY:
        return "property"
    if written_in(param):
        return "equation"
    return "calibration"


# ------------------------------------------------------------------------------------------------ grouping by mechanism
def owner(param: str) -> int:
    """Mechanism a parameter is listed under: the first of mechanisms 1-8 that writes it directly; calibration-only parameters
    go with the mechanism they anchor; protocol timing goes with the input (mechanism 1)."""
    if param in PROTOCOL_NAMES:
        return 1
    for m in AR.MECHANISMS[:8]:
        if param in X.direct_parameters(m.key) or VIA_PROPERTY.get(param) and any(
                VIA_PROPERTY[param] in MT.symbols_in(t.latex) for t in m.terms):
            return m.number
    return {"f_conv": 5, "N_base_ref": 2}[param]


def parameter_groups() -> List[Dict[str, object]]:
    groups = []
    for m in AR.MECHANISMS[:8]:
        ps = [p for p in REGISTRY if owner(p) == m.number]
        groups.append({"number": m.number, "title": m.title, "params": ps})
    return groups


def parameter_row(param: str) -> Dict[str, object]:
    spec = REGISTRY[param]
    g = PG.GUIDE.get(param)
    return {"param": param, "symbol": MT.inline(param), "description": MT.description(param), "name": g.name if g else MT.description(param),
            "default": spec.default, "unit": MT.unit(spec.unit), "hard_range": spec.hard_range, "role": role(param),
            "written_in": written_in(param), "calibration": calibration_uses(param), "switch": param in AR.SWITCH_PARAMETERS,
            "explore": AR.explore_info(param), "value_status": PG.evidence_status(param), "constraint": spec.constraint}


def reference_text(param: str) -> str:
    spec = REGISTRY[param]
    if spec.default is None:
        return "not set: equals " + MT.inline("K_A2A")
    v = float(spec.default)
    return f"${int(v) if spec.is_int else X.number_tex(v)}$"


# ------------------------------------------------------------------------------------------------ initial conditions
#: How each state's Reference initial value is fixed (from `baseline.calibrate_reference`; verified in the tests).
INITIAL_ORIGIN = {
    "D": "rest value with no input ($D = 1$, so $\\tilde{d} = 0$)",
    "G": "imposed anchor ($1$)", "Nu": "imposed anchor ($1$)", "Ad": "imposed anchor ($1$)", "U": "imposed anchor ($1$)",
    "W1": "imposed anchor ($1$)", "W2": "imposed anchor ($1$)", "R": "imposed anchor ($1$, full reserve)",
    "Ca": "rest value with no input ($0$)", "S": "rest value with no input ($0$)",
    "Mr": "solved: the equilibrium of E6 and E7 at the anchors", "Cy": "solved: the equilibrium of E6 and E7 at the anchors",
}


def initial_rows() -> List[Dict[str, object]]:
    f = AR.foundations()
    out = []
    for s in f["states"]:
        v = AR.V.BY_NAME[s["name"]]
        out.append({"name": s["name"], "symbol": MT.inline(s["name"]), "label": v.label, "value": s["initial"],
                    "scale": MT.unit(v.scale), "equation": s["equation"], "origin": INITIAL_ORIGIN[s["name"]]})
    return out


# ------------------------------------------------------------------------------------------------ constants and input
DERIVED_ROLE = {
    "s_G": "glutamate release scale (anchors $G_0 = 1$)", "a_0": "tonic nucleotide release (anchors $\\mathrm{Nu}_0 = 1$)",
    "a_Ad0": "tonic adenosine release (anchors $\\mathrm{Ad}_0 = 1$)", "xi": "nucleotide-to-adenosine conversion yield",
    "theta1": "D1-type firing offset (anchors $N_1 = N^{\\mathrm{ref}}_{\\mathrm{base}}$ at rest)",
    "theta2": "D2-type firing offset (anchors $N_2 = N^{\\mathrm{ref}}_{\\mathrm{base}}$ at rest)",
    "a2a_m0_ref": "Reference microglial A2A-type occupancy (centres the factor $\\Gamma$)",
    "c0_ref": "Reference saturating cytokine level (threshold of the cytokine suppression in E8)",
}


def derived_rows() -> List[Dict[str, object]]:
    f = AR.foundations()["derived_constants"]
    return [{"name": k, "symbol": MT.inline(k), "value": f[k], "role": DERIVED_ROLE[k], "formula": MT.CALIBRATION[k],
             "used_in": tuple(e for e in sorted({t.equation for t in ET.TERMS.values() if k in MT.symbols_in(t.latex)}, key=lambda e: int(e[1:])))
                        + tuple(f"rel:{r}" for r, tex in MT.RELATIONS.items() if k in MT.symbols_in(tex.split("=", 1)[1]))}
            for k in MT._DERIVED_CONSTANTS]


def protocol_rows() -> List[Dict[str, object]]:
    return [{"key": p.key, "role": p.role, "values": dict(p.values), "lead_in": float(REGISTRY["lead_in"].default)}
            for p in eb.named_protocols()]


# ------------------------------------------------------------------------------------------------ numerics
CONVERGENCE_REPORT = eb.ROOT / "experiments" / "convergence_report.md"


@lru_cache(maxsize=1)
def convergence_facts() -> Dict[str, object]:
    """Facts quoted from the convergence study (experiments/convergence_report.md), parsed, never typed."""
    txt = CONVERGENCE_REPORT.read_text()
    ratio = re.search(r"stiffness ratio (\d+)", txt)
    coarsest = re.search(r"Coarsest tolerance acceptable in ALL cases: \*\*rtol = ([0-9.e-]+)\*\*", txt)
    num = r"(\d+(?:\.\d+)?(?:e-?\d+)?)"
    ref = re.search(rf"Reference solution: (\w+), rtol {num}, atol {num}", txt)
    rule = re.search(r"\*\*Acceptance rule:\*\* (.+)", txt)
    cases = re.search(r"Radau rtol 1e-08: acceptable in (\d+)/(\d+) cases", txt)
    return {"stiffness_ratio": int(ratio.group(1)), "coarsest_rtol": float(coarsest.group(1)),
            "reference_method": ref.group(1), "reference_rtol": float(ref.group(2)), "reference_atol": float(ref.group(3)),
            "acceptance_rule": rule.group(1).strip(), "frozen_cases": (int(cases.group(1)), int(cases.group(2))),
            "source": "experiments/convergence_report.md"}


def numerics() -> Dict[str, object]:
    f = AR.foundations()
    return {"solver": f["solver"], "analysis": f["analysis"], "eps_s": EPS_S, "constraints": f["constraints"],
            "convergence": convergence_facts(), "config_hash": f["config_hash"], "frozen_config_hash": f["frozen_config_hash"],
            "reproducibility": f["reproducibility"], "frozen_files": f["frozen_files"], "engine_version": f["engine_version"]}


#: The engine's run constraints (`params.check_params`), typeset. Keys are the codes of `architecture.NUMERICAL_CONSTRAINTS`, so the
#: two lists cannot drift; the engine-side enforcement of each is tested in tests/test_architecture.py.
CONSTRAINTS_TEX = {
    "range": "every parameter lies inside its registry hard range",
    "T_int": "$T_{\\mathrm{int}} \\ge \\tau_p + w$: a pulse, plus the analysis window $w$ after it, ends before the next pulse starts",
    "T_rec": "$T_{\\mathrm{rec}} > T_{\\mathrm{conf}}$ (recovery must be confirmable within the run) and $T_{\\mathrm{rec}} \\ge 48$ h",
    "n": "$n$ is a positive integer",
    "K_A2A": "$K_{\\mathrm{A2A}} > K_{\\mathrm{A1}}$ (the A1-type receptor is the higher-affinity one)",
    "Gamma": "the microglial A2A-type factor $\\Gamma$ stays positive over the whole occupancy range",
}


# ------------------------------------------------------------------------------------------------ overview counts
def overview() -> Dict[str, int]:
    protocol = [p for p in REGISTRY if p in PROTOCOL_NAMES]
    return {"states": len(STATE_NAMES), "computed": len(AR.ALGEBRAIC_NAMES), "terms": len(ET.TERMS), "equations": len(MT.EQUATIONS),
            "parameters": len(REGISTRY), "model_parameters": len(REGISTRY) - len(protocol), "protocol_parameters": len(protocol),
            "derived_constants": len(MT._DERIVED_CONSTANTS), "switches": len(AR.SWITCH_PARAMETERS),
            "written": sum(role(p) in ("equation", "protocol_eq") for p in REGISTRY)}

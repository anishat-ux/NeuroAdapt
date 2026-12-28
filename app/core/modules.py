"""Catalogue and live comparison of the model's functional modules.

WHAT A "MODULE" IS HERE
The engine has no on/off switches and no module objects: it is one closed 12-state ODE system (E1-E12). A "module" in the
app is a group of controls that act on one biological process (the grouping in `app.core.controls`). This file documents
what each module is wired to in the equations and measures, with the real engine, what changing it does. Nothing here
contains an equation or changes a model value: the comparison only builds two `RunRequest`s (Reference vs. the module's
controls scaled by a chosen ratio) and subtracts the engine's own outputs.

Implementation status of each module (verified by tracing `equations.py`/`algebra.py` and by running the engine):
  protocol       controls the experimental input eps(t) / pulse schedule; changes the simulation.
  parameters     controls model parameters in the equations; changes the simulation.
  observational  its equation is computed but nothing reads it at the frozen settings (Ca, because rho_A = 0).
  always_on      always part of the simulation but has no adjustable control (stress and repair reserve).
The explore page's "Variables shown" selector (previously labelled "Model module") is DISPLAY-ONLY: it chooses which
variables are plotted and never reaches the engine.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import numpy as np
from . import controls as C
from . import engine_bridge as eb
from . import mathtext as MT
from . import param_guide as PG
from .variables import BY_NAME
from neuroadapt_model.state import STATE_NAMES  # noqa: E402

#: |difference| at or below this (relative to max(1, max|Reference|)) is reported as numerically unchanged (adaptive-step
#: solver noise: two runs with different step sequences differ by ~1e-9 even where the model says they are identical). The
#: single definition: `app.ui.plots` imports it.
NOISE_ABS = 1e-6

STATUS_LABEL = {
    "protocol": "Changes the simulation (experimental input)",
    "parameters": "Changes the simulation (model parameters)",
    "observational": "Computed but observational (no downstream effect at the frozen settings)",
    "always_on": "Always active; no adjustable control",
}


@dataclass(frozen=True)
class Module:
    key: str  # = the label used by the Explore "Variables shown" selector
    status: str  # key of STATUS_LABEL
    params: Tuple[str, ...]  # adjustable controls that belong to this module
    primary: Tuple[str, ...]  # variables the module acts on most directly (plotted by default)
    mechanism: str  # 1. biological mechanism represented (as modelled)
    function: str  # 2. mathematical / computational function
    equations: str  # 3. equations and algebraic relations it touches
    expected: str  # 4. expected observable effects on outputs
    interpretation: str  # 5. biological interpretation (kept separate from the mathematics)
    trace: str  # what the implementation trace found

    @property
    def title(self) -> str:
        return self.key

    @property
    def status_label(self) -> str:
        return STATUS_LABEL[self.status]


_FIREWALL = ("This is a statement about the model's equations. Whether a real neuron-glia system behaves this way is an "
             "open empirical question the model does not resolve.")

MODULES: Tuple[Module, ...] = (
    Module(
        "Dopamine-related input", "protocol", ("A", "tau_p"), C.GROUP_VARIABLES["Dopamine-related input"],
        mechanism="A repeated dopamine-elevating stimulation delivered to the circuit as rectangular pulses. It is a "
                  "generic dopamine elevation, not a specific substance, dose or release profile.",
        function="E1 relaxes the dopamine signal [[D]] toward $1 + A$ while a pulse is on ($\\varepsilon = 1$) and back to $1$ "
                 "when it is off: $$" + MT.EQUATIONS["E1"] + "$$ [[A]] sets the height and [[tau_p]] the duration of every pulse.",
        equations="E1 directly. Through $\\tilde{d} = [D - 1]_+$ it also enters: the dopamine gate [[s_DA]] (plasticity drives "
                  "[[P1]] and [[Q2]] in E9/E10), the D1 and D2 input drives [[I1]] and [[I2]] (D1 facilitation [[beta1]], D2 "
                  "division by [[beta2]]), the calcium drive in E3, and the exposure term of E8 ([[k_UD]]).",
        expected="[[D]] peaks near $1 + A$ during each pulse. D1/D2 activity ([[N1]], [[N2]]) and the dopamine gate change at "
                 "once; synaptic strengths [[W1]]/[[W2]] and, through activity, nucleotides follow. " + C.DOPAMINE_NOTE +
                 " The two controls do not act alike: in protocol A-secondary, raising [[A]] alone lowered peak stress, "
                 "whereas lengthening [[tau_p]] by $\\times 1.5$ alone moved the run to the persistent state. Changing both together "
                 "(the default in the live comparison) therefore mixes both effects; change one at a time to separate them.",
        interpretation="An abstract dopamine-elevating perturbation of a reward-circuit module. " + _FIREWALL,
        trace="Protocol input. [[A]] and [[tau_p]] are passed to `make_protocol` and change $\\varepsilon(t)$, which the solver "
              "integrates through E1. Verified: changing either changes [[D]] and the downstream variables.",
    ),
    Module(
        "Repeated input", "protocol", ("n", "T_int", "T_rec"), C.GROUP_VARIABLES["Repeated input"],
        mechanism="How many times the stimulation is repeated, how far apart the pulses are, and how long the circuit is "
                  "observed after the last pulse.",
        function="The schedule defines $\\varepsilon(t)$: $n$ pulses whose onsets are [[T_int]] apart after a fixed $24$ h lead-in. "
                 "$\\varepsilon(t)$ drives E1 and the cortical drive $$" + MT.RELATIONS["u"] + "$$ so every pulse also "
                 "carries a cue-related cortical-drive increase ($c_{\\mathrm{cue}} = 0.5$). [[T_rec]] only sets how long the run "
                 "continues after the last pulse; it enters no equation.",
        equations="$\\varepsilon(t)$ enters E1 and the release drive $r$ (hence E2 and the input drives [[I1]], [[I2]]). $n$ and "
                  "[[T_int]] change when $\\varepsilon = 1$; [[T_rec]] changes only the simulated horizon and the "
                  "recovery-time censoring limit.",
        expected="More pulses or shorter gaps give the slow variables ([[U]], [[W1]], [[W2]], [[Mr]], [[Cy]], [[S]], [[R]]) less "
                 "time to relax between pulses. [[T_rec]] changes no trajectory value before the run ends; it changes whether "
                 "recovery can be confirmed (recovery time is censored when it cannot).",
        interpretation="The number and spacing of repeated challenges in an abstract schedule, not a dosing regimen. "
                       + _FIREWALL,
        trace="Protocol input. $n$, [[T_int]] and [[T_rec]] reach `make_protocol`. $n$ and [[T_int]] change the pulse train; "
              "[[T_rec]] only extends the horizon (the shared part of the trajectory is unchanged, checked in the tests).",
    ),
    Module(
        "Astrocytic glutamate uptake", "parameters", ("V_G", "K_G"), C.GROUP_VARIABLES["Astrocytic glutamate uptake"],
        mechanism="Astrocytes clear extracellular glutamate with a saturable transporter-like uptake whose capacity [[U]] is "
                  "itself a slow variable.",
        function="Michaelis–Menten removal in E2: $$" + MT.EQUATIONS["E2"] + "$$ [[V_G]] is the maximal rate, [[K_G]] the glutamate "
                 "level at half-maximal uptake.",
        equations="E2 directly. [[G]] then enters the neuronal drives [[I1]] and [[I2]] ($\\zeta\\,(G - 1)$), the calcium drive in "
                  "E3, the adaptive-uptake term of E8, and the glutamate stress term of E11 "
                  "($\\sigma_G\\,[G - G_S]_+$).",
        expected="Lower [[V_G]] or higher [[K_G]] leaves more glutamate ([[G]] higher); the opposite lowers [[G]]. Because stress "
                 "is driven when [[G]] exceeds a threshold, this module can change whether the run recovers or settles into "
                 "the persistent state (see the glial preset G1 in Experiments).",
        interpretation="Lumped astrocytic glutamate-clearance capacity. Normalized to baseline, not a concentration. "
                       + _FIREWALL,
        trace="Connected. [[V_G]] and [[K_G]] are read by `equations.rhs` in E2; the change propagates to every other state.",
    ),
    Module(
        "Astrocytic calcium response", "observational", ("phi_Ca", "tau_Ca"),
        C.GROUP_VARIABLES["Astrocytic calcium response"],
        mechanism="Astrocytic calcium rises in response to dopamine and glutamate.",
        function="E3: $$" + MT.EQUATIONS["E3"] + "$$ [[phi_Ca]] scales the response; [[tau_Ca]] sets its speed.",
        equations="E3 only. The sole route out of [[Ca]] is the term $\\rho_A\\,\\mathrm{Ca}$ in E4 (nucleotide release), and "
                  "[[rho_A]] is the contested coupling switched OFF ($0$) in the frozen Reference and not adjustable in the app.",
        expected="Only the [[Ca]] trace changes. Every other variable, and every outcome (end state, stress, recovery time), "
                 "is numerically identical to the Reference.",
        interpretation="Calcium is simulated and shown, but at the frozen settings it is a read-out: it influences "
                       "nothing else in the model. This is a modelling choice about a contested mechanism, not a finding "
                       "that astrocytic calcium is biologically inert.",
        trace="Connected but terminal (observational). [[phi_Ca]]/[[tau_Ca]] are read by E3; nothing reads [[Ca]] while "
              "[[rho_A]] $= 0$. Verified by the live comparison: only [[Ca]] differs from the Reference.",
    ),
    Module(
        "Purinergic signaling", "parameters", ("a_N", "k_E", "k_Ad", "r7"), C.GROUP_VARIABLES["Purinergic signaling"],
        mechanism="Neuronal activity and stress release extracellular nucleotides (ATP/ADP-like), which are converted to "
                  "adenosine and cleared. Nucleotides are sensed by microglia through a sensitive (P2Y12-type) and a "
                  "high-threshold (P2X7-type) pathway; adenosine acts back on neurons through A1-type receptors.",
        function="E4 and E5: $$" + MT.display(MT.EQUATIONS["E4"], MT.EQUATIONS["E5"])[2:-2] + "$$ with $"
                 + MT.EQUATION_HELPERS["E4"]["J_ect"] + "$. P2X7-type activation: $$" + MT.full_relation("x7").replace(r",\qquad", r",\ \ ") + "$$",
        equations="E4, E5, the algebraic [[x7]] and [[y12]] (entering E6), and adenosine occupancy [[a1]] (reduces release $r$ in "
                  "E2 and inhibits [[N1]]/[[N2]]).",
        expected="[[a_N]] raises nucleotides; [[k_E]] moves nucleotide into adenosine; [[k_Ad]] lowers adenosine; [[r7]] sets how "
                 "much nucleotide is needed before [[x7]] (the drive to microglial reactivity) turns on. Changes reach "
                 "microglia, cytokines, stress and (through A1) neuronal activity.",
        interpretation="Lumped purinergic signaling. [[r7]] is a normalized ratio, NOT an affinity or concentration. "
                       + _FIREWALL,
        trace="Connected. All four parameters are read by E4/E5/algebra and the change propagates to every state.",
    ),
    Module(
        "Microglial state", "parameters", ("s_M", "k_X7", "k_Cy", "k_off"), C.GROUP_VARIABLES["Microglial state"],
        mechanism="Surveilling microglia sense nucleotides and can become reactive; reactive microglia produce cytokines, "
                  "which can feed back to increase reactivity and suppress astrocytic uptake.",
        function="E6 and E7: $$" + MT.display(MT.EQUATIONS["E6"], MT.EQUATIONS["E7"])[2:-2] + "$$ Sensing engagement "
                 "$\\mathrm{Mp} = s_M\\,y_{12}\\,(1 - \\nu\\,\\mathrm{Mr})$ scales ectonucleotidase conversion in E4/E5.",
        equations="E6, E7 and [[Mp]] (in E4/E5). Cytokines then enter E8 (uptake suppression [[k_UC]]) and E11 (cytokine stress "
                  "[[sigma_C]]). The cytokine-to-plasticity path ([[iota_C]]) is $0$ at the frozen settings.",
        expected="Higher [[k_X7]] or [[k_Cy]] raises reactivity [[Mr]] and cytokine [[Cy]]; higher [[k_off]] lowers them; [[s_M]] "
                 "changes sensing engagement and nucleotide conversion. The positive cytokine loop is part of what allows a "
                 "persistent state.",
        interpretation="Lumped microglial reactivity and a generic cytokine index; neither is a measured biomarker. "
                       + _FIREWALL,
        trace="Connected. All four parameters are read by E6/algebra and the change propagates to every state.",
    ),
    Module(
        "Synaptic plasticity", "parameters", ("eta1", "eta2", "kappa1", "lambda2"),
        C.GROUP_VARIABLES["Synaptic plasticity"],
        mechanism="Cortical synapses onto D1-type and D2-type neurons strengthen or weaken depending on activity and on "
                  "whether dopamine is elevated; they relax slowly back toward $1$.",
        function="E9 (and the same form for [[W2]] in E10): $$" + MT.EQUATIONS["E9"] + "$$ D1 potentiation drive "
                 "$P_1 = \\kappa_1\\,e_1\\,s_{\\mathrm{DA}}$; D2 depression drive $Q_2 = \\lambda_2\\,e_2\\,s_{\\mathrm{DA}}$. "
                 "[[P2]] is identically $0$ ([[psi2]] $= 0$, contested).",
        equations="E9, E10 and the drives [[P1]], [[Q1]], [[P2]], [[Q2]]. [[W1]] and [[W2]] feed back into [[I1]], [[I2]] "
                  "($W\\,r$), hence [[N1]], [[N2]], [[Nbar]], nucleotide release (E4) and activity stress (E11).",
        expected="[[W1]]/[[W2]] move faster or further after dopamine pulses, and the changed synaptic strengths feed back on "
                 "activity. In the runs checked (protocols A-secondary, A and B; each control $\\times 1.5$ and $\\div 1.5$) the "
                 "change in peak stress was small relative to the other modules; the live comparison shows the size for any "
                 "setting.",
        interpretation="A rate-based surrogate for dopamine-gated plasticity of two lumped pathways. " + _FIREWALL,
        trace="Connected. All four parameters are read by E9/E10/algebra; [[W1]]/[[W2]] feed back on activity, so other states "
              "change too (by small amounts in the frozen Reference).",
    ),
    Module(
        "Stress & repair reserve", "always_on", (), ("S", "R"),
        mechanism="Accumulated cellular stress builds when glutamate, activity or cytokines exceed thresholds and is "
                  "repaired in proportion to a repair reserve that is used up while stress is present.",
        function="E11 and E12: $$" + MT.display(MT.EQUATIONS["E11"], MT.EQUATIONS["E12"])[2:-2] + "$$",
        equations="E11, E12. [[S_hat]] also feeds nucleotide efflux (E4), reactivity (E6) and reserve use (E12).",
        expected="No control changes it directly. [[S]] and [[R]] respond to every other module; they are the model's main "
                 "outcome variables (peak stress, stress AUC, end state, recovery time).",
        interpretation="Abstract stress and reserve indices without physical units. " + _FIREWALL,
        trace="Always active in the engine (E11/E12). None of its parameters is adjustable in the app, so the selector "
              "entry is a view of the outcome variables only.",
    ),
)
BY_KEY: Dict[str, Module] = {m.key: m for m in MODULES}
assert tuple(BY_KEY) == tuple(C.GROUP_VARIABLES) + ("Stress & repair reserve",), "module list differs from the Explore selector"
assert {p for m in MODULES for p in m.params} == set(C.BY_PARAM), "every control must belong to exactly one module"


# ------------------------------------------------------------------------------------------ building the comparison
@dataclass(frozen=True)
class Change:
    param: str
    reference: float
    modified: float
    clamped: bool  # the requested value fell outside the slider range and was moved to its edge


def _reference_value(param: str, protocol: Dict[str, float]) -> float:
    return float(protocol[param]) if param in protocol else float(C.BY_PARAM[param].default)


def planned_changes(module: Module, protocol_key: str, direction: str, ratio: float,
                    only: Optional[Tuple[str, ...]] = None) -> List[Change]:
    """Each control of the module multiplied (direction='increase') or divided (='decrease') by `ratio`, kept inside the
    app's slider range (the registry sampling window). Integer controls are rounded. `only` restricts the change to a
    subset of the module's controls (default: all of them)."""
    if direction not in ("increase", "decrease"):
        raise ValueError("direction must be 'increase' or 'decrease'")
    if not ratio >= 1.0:
        raise ValueError("ratio must be >= 1")
    proto = dict(eb.protocol_by_key(protocol_key).values)
    out: List[Change] = []
    for p in (module.params if only is None else [q for q in module.params if q in only]):
        c = C.BY_PARAM[p]
        v0 = _reference_value(p, proto)
        v = v0 * ratio if direction == "increase" else v0 / ratio
        lo, hi = c.bounds
        vc = min(max(v, lo), hi)
        if c.is_int:
            vc = float(int(round(vc)))
        out.append(Change(p, v0, float(f"{vc:.6g}"), clamped=bool(vc != v and not c.is_int)))
    return out


def build_requests(module: Module, protocol_key: str, changes: List[Change]) -> Tuple[eb.RunRequest, eb.RunRequest]:
    """(Reference request, modified request) on the chosen documented protocol."""
    ref = eb.RunRequest.from_named(protocol_key)
    if module.status == "protocol":
        vals = dict(eb.protocol_by_key(protocol_key).values)
        for ch in changes:
            vals[ch.param] = int(ch.modified) if C.BY_PARAM[ch.param].is_int else float(ch.modified)
        return ref, eb.RunRequest(protocol=tuple(sorted(vals.items())), protocol_label="custom")
    ov = tuple(sorted((ch.param, float(ch.modified)) for ch in changes if ch.modified != ch.reference))
    return ref, eb.RunRequest.from_named(protocol_key, overrides=ov)


# ------------------------------------------------------------------------------------------ measuring the difference
COMPARED = tuple(STATE_NAMES) + ("N1", "N2")  # 12 states + the two firing rates (engine algebraic outputs)


def _same_grid(a, b) -> bool:
    ta, tb = a.series["t"], b.series["t"]
    return ta.shape == tb.shape and bool(np.array_equal(ta, tb))


def variable_differences(ref, mod, names: Tuple[str, ...] = COMPARED) -> List[dict]:
    """One row per variable: Reference/modified peak and final value, and max |modified − Reference| over time.
    The pointwise difference needs a shared time grid; protocol modules change the grid, so it is None there and the
    change is judged from peak and final values."""
    same = _same_grid(ref, mod)
    rows = []
    for n in names:
        r, m = np.asarray(ref.series[n], float), np.asarray(mod.series[n], float)
        scale = max(1.0, float(np.max(np.abs(r))))
        row = {"variable": n, "ref_peak": float(r.max()), "mod_peak": float(m.max()),
               "ref_final": float(r[-1]), "mod_final": float(m[-1]),
               "max_abs_diff": float(np.max(np.abs(m - r))) if same else None}
        if same:
            changed = row["max_abs_diff"] > NOISE_ABS * scale
        else:
            changed = (abs(row["mod_peak"] - row["ref_peak"]) > NOISE_ABS * scale
                       or abs(row["mod_final"] - row["ref_final"]) > NOISE_ABS * scale)
        row["changed"] = bool(changed)
        rows.append(row)
    return rows


OUTCOME_ROWS = (("end_state", "End state"), ("S_peak", "Peak accumulated stress ([[S_peak]])"),
                ("S_AUC", "Stress AUC ([[S_AUC]])"), ("G_peak", "Glutamate peak ([[G_peak]])"),
                ("peak_N1_max", "Peak D1-type activity ([[N1]])"), ("peak_N2_max", "Peak D2-type activity ([[N2]])"),
                ("W1_D_max", "Peak D1 synaptic strength ([[W1]])"), ("W2_D_max", "Peak D2 synaptic strength ([[W2]])"),
                ("rec_overall", "Recovery time (h)"))


def outcome_differences(ref, mod) -> List[dict]:
    """Engine outcomes of both runs and their numerical difference (None where an outcome is censored/not numeric)."""
    rows = []
    for k, name in OUTCOME_ROWS:
        if k == "end_state":
            a, b = ref.end_class.get("label", "?"), mod.end_class.get("label", "?")
            rows.append({"outcome": name, "Reference": a, "modified": b, "difference": None, "changed": a != b})
            continue
        a, b = ref.outcomes.get(k), mod.outcomes.get(k)
        d = None if a is None or b is None else b - a
        scale = max(1.0, abs(a)) if a is not None else 1.0
        changed = (a is None) != (b is None) or (d is not None and abs(d) > NOISE_ABS * scale)
        rows.append({"outcome": name, "Reference": a, "modified": b, "difference": d, "changed": bool(changed)})
    return rows


def verdict(module: Module, var_rows: List[dict], out_rows: List[dict]) -> Dict[str, object]:
    """Which variables changed, split into the module's own primary variables and everything downstream."""
    changed = [r["variable"] for r in var_rows if r["changed"]]
    primary = set(module.primary)
    return {"changed": changed, "primary_changed": [v for v in changed if v in primary],
            "downstream_changed": [v for v in changed if v not in primary],
            "outcomes_changed": [r["outcome"] for r in out_rows if r["changed"]]}


def label(name: str) -> str:
    """Variable name with its symbol typeset as KaTeX (markdown contexts)."""
    v = BY_NAME.get(name)
    return v.math_label if v is not None else (MT.inline(name) if MT.known(name) else name)


def param_names(module: Module) -> str:
    return ", ".join(PG.display(p) for p in module.params) or "none"

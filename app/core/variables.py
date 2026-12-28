"""Catalogue of every plotted quantity and of the visualization groups A-E.

Pure Python (no Streamlit, no Plotly). Each entry records exactly where the plotted numbers come from in the engine.
No value here is used in a calculation; this is description only. Scales are stated as normalizations, never as physical
units: the model states are dimensionless (see "Units" below).

Units
  Time is model time in hours (the engine's time unit). All other quantities are dimensionless model variables:
  * "x Reference baseline": the state is normalized so that its Reference no-input baseline equals 1 (calibration anchor);
    an altered condition's own baseline can differ from 1.
  * "fraction (0-1)": an occupancy, activation or bounded fraction.
  * "dimensionless index": an unbounded or loosely bounded model quantity with no physical unit.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Dict, Optional, Tuple

from . import engine_bridge as eb  # puts the engine on sys.path
from . import mathtext as MT

from neuroadapt_model.algebra import Algebraics  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

X_BASE = "x Reference baseline"
FRAC = "fraction (0-1)"
INDEX = "dimensionless index"


@dataclass(frozen=True)
class Var:
    name: str  # engine name (state name or Algebraics field)
    label: str
    family: str  # colour family (see app/ui/theme.py FAMILY_COLORS)
    scale: str  # normalization (never a physical unit)
    meaning: str

    @property
    def kind(self) -> str:
        return "state" if self.name in STATE_NAMES else "algebraic"
    # ---- notation (all from `app.core.mathtext`, so every page and plot uses the same symbols)
    @property
    def sym(self) -> str:
        """The variable's symbol as inline KaTeX."""
        return MT.inline(self.name)
    def _swap(self, sub) -> str:
        token = {"Nbar": "N-bar"}.get(self.name, self.name)
        out, n = re.subn(rf"(?<![\w-]){re.escape(token)}(?![\w-])", lambda m: sub, self.label, count=1)
        return out if n else f"{self.label} ({sub})"     # `n`, not `out != label`: an upright symbol (Mr, Ca ...) is its own name
    @property
    def math_label(self) -> str:
        """Label with the symbol typeset as KaTeX, e.g. 'Dopamine $D$'. For markdown, widget labels and pills."""
        return self._swap(MT.inline(self.name))
    @property
    def html_label(self) -> str:
        """Label with the symbol in Plotly rich text, e.g. 'Dopamine <i>D</i>'. For figure titles, axes and legends."""
        return self._swap(MT.html(self.name))
    @property
    def latex(self) -> Optional[str]:
        """The equation (state) or algebraic relation (algebraic) that defines this variable, as KaTeX. The single definition
        is `mathtext.EQUATIONS` / `RELATIONS`; it is verified numerically against the engine by tests/test_app_math.py."""
        return MT.equation_of(self.name)

    @property
    def source(self) -> str:
        if self.kind == "state":
            return (f"State {self.name} (equation {EQUATION_OF_STATE[self.name]}, `equations.py`), integrated by "
                    "`simulate.simulate` (Radau, relative tolerance $10^{-8}$); sampled from the dense solution with `Trajectory.state_at`.")
        return (f"Algebraic `{self.name}` from `algebra.algebraics(x, eps, mp, dv, N1_base, N2_base)`, evaluated by the bridge "
                "on each sampled state $x(t)$ and input $\\varepsilon(t)$.")


VARS: Tuple[Var, ...] = (
    # dopamine / neuronal
    Var("D", "Dopamine D", "dopamine", X_BASE, "Filtered extracellular dopamine elevation; equals $1$ at rest and approaches "
        "$1 + A$ during a pulse."),
    Var("s_DA", "Dopamine plasticity gate s_DA", "dopamine", FRAC, "Saturating function of dopamine above baseline that "
        "gates D1 potentiation and D2 depression."),
    Var("I1", "D1 pathway input drive I1", "d1", INDEX, "Net input to D1-type medium spiny neurons: synaptic drive "
        "facilitated by dopamine plus ambient glutamate."),
    Var("N1", "D1-type activity N1", "d1", FRAC, "Normalized firing rate of the D1-type population (sigmoid of its input); "
        "Reference baseline $0.2$."),
    Var("W1", "D1-type synaptic strength W1", "d1", X_BASE, "Relative strength of cortical synapses onto D1-type neurons; "
        "bounded between [[W_min]] and [[W_max]]."),
    Var("e1", "D1 plasticity eligibility e1", "d1", INDEX, "D1 activity above the condition's own baseline; plasticity "
        "can act only when this is positive."),
    Var("I2", "D2 pathway input drive I2", "d2", INDEX, "Net input to D2-type neurons: synaptic drive divided by the "
        "dopamine (D2) term, plus ambient glutamate."),
    Var("N2", "D2-type activity N2", "d2", FRAC, "Normalized firing rate of the D2-type population; Reference baseline $0.2$."),
    Var("W2", "D2-type synaptic strength W2", "d2", X_BASE, "Relative strength of cortical synapses onto D2-type neurons; "
        "bounded between [[W_min]] and [[W_max]]."),
    Var("e2", "D2 plasticity eligibility e2", "d2", INDEX, "D2 activity above the condition's own baseline."),
    Var("Nbar", "Population activity N-bar", "population", FRAC, "Mean of the two populations' normalized firing rates; "
        "drives activity-dependent nucleotide release and activity stress."),
    # astrocytic
    Var("G", "Extracellular glutamate G", "glutamate", X_BASE, "Ambient extracellular glutamate; released with cortical "
        "drive, removed mainly by astrocytic uptake."),
    Var("U", "Glutamate-uptake capacity U", "glutamate", X_BASE, "Relative astrocytic uptake capacity (scales [[V_G]]); "
        "suppressed by cytokines and exposure, upregulated by high glutamate; ceiling [[U_max]]."),
    Var("Ca", "Astrocytic calcium Ca (observational)", "calcium", INDEX, "Astrocytic calcium response to dopamine and "
        "glutamate; $0$ at rest and below [[phi_Ca]]. With [[rho_A]] $= 0$ (frozen default) it drives nothing else in the model."),
    # purinergic
    Var("Nu", "Extracellular nucleotide pool Nu", "nucleotide", X_BASE, "ATP/ADP-like nucleotide pool released with "
        "activity and stress and converted to adenosine."),
    Var("Ad", "Extracellular adenosine Ad", "adenosine", X_BASE, "Adenosine produced from nucleotide conversion and "
        "tonic release, cleared by uptake/metabolism."),
    Var("a1", "A1 receptor occupancy a1", "adenosine", FRAC, "Fraction of A1-type receptors occupied; suppresses "
        "presynaptic release and inhibits both populations."),
    Var("y12", "P2Y12-type signaling y12", "nucleotide", FRAC, "Occupancy of P2Y12-type microglial sensing by "
        "nucleotides (normalized half-activation [[K_12]], not a concentration)."),
    Var("x7", "P2X7-type activation x7", "nucleotide", FRAC, "Steep (Hill coefficient $2$) activation by high nucleotide "
        "levels; the threshold ratio [[r7]] is a normalized ratio and is NOT calibrated."),
    # microglia / inflammation
    Var("Mr", "Microglial reactivity Mr", "microglia", FRAC, "Reactive fraction of the microglial population, driven by "
        "P2X7-type activation, cytokine feedback and stress."),
    Var("Mp", "Microglial sensing engagement Mp", "microglia", INDEX, "P2Y12-type sensing/contact engagement of surveilling "
        "microglia; reduced as reactivity rises (antagonism [[nu]])."),
    Var("Cy", "Cytokine state Cy", "cytokine", INDEX, "Generic pro-inflammatory cytokine level produced by reactive "
        "microglia; near $0$ at the Reference baseline."),
    Var("c_hat", "Saturating cytokine signal c_hat", "cytokine", FRAC, "Saturating transform of [[Cy]] used in reactivity "
        "feedback, uptake suppression and the plasticity-gain term [[g_C]] (that last path is inactive at the frozen "
        "[[iota_C]] $= 0$)."),
    # stress / recovery
    Var("S", "Accumulated stress S", "stress", INDEX, "Abstract accumulated cellular stress: driven when glutamate, activity "
        "or cytokines exceed thresholds, repaired in proportion to the reserve [[R]]. $0$ at rest."),
    Var("S_hat", "Saturating stress S_hat", "stress", FRAC, "Saturating transform of [[S]] used in nucleotide efflux, "
        "reactivity and reserve use."),
    Var("R", "Repair reserve R", "reserve", FRAC, "Available repair capacity: refills toward $1$, used up while stress is "
        "present."),
)
BY_NAME: Dict[str, Var] = {v.name: v for v in VARS}


@dataclass(frozen=True)
class Group:
    key: str
    title: str
    variables: Tuple[str, ...]
    default: Tuple[str, ...]
    what: str
    why: str
    direction: str  # what an increase / decrease means within the model
    limits: str


GROUPS: Tuple[Group, ...] = (
    Group("A", "A · Neuronal activity", ("D", "N1", "N2", "Nbar", "I1", "I2", "W1", "W2", "s_DA", "e1", "e2"),
          ("D", "N1", "N2", "W1"),
          "Dopamine input, the D1- and D2-type striatal populations (input drive, normalized firing, plasticity "
          "eligibility), their mean, and the strength of their cortical synapses.",
          "The repeated dopamine-elevating input acts on the circuit through these populations; activity feeds "
          "nucleotide release and activity stress, and [[W1]]/[[W2]] carry the lasting effect of repeated input.",
          "Higher [[N1]]/[[N2]] = more active population in the model. $W > 1$ = potentiated, $W < 1$ = depressed relative to the "
          "Reference baseline. Under the frozen defaults dopamine raises D1 drive and divides D2 drive, so its net effect "
          "on stress is protective (a model result, not a biological conclusion).",
          "Firing rates are normalized sigmoid outputs, not spikes/s. D1 activity is near saturation during pulses. "
          "Two lumped populations stand in for whole cell classes."),
    Group("B", "B · Astrocytic activity", ("G", "U", "Ca"), ("G", "U", "Ca"),
          "Extracellular glutamate, astrocytic glutamate-uptake capacity and the astrocytic calcium response.",
          "Astrocytic uptake sets how quickly released glutamate is cleared; excess glutamate drives stress, and loss of "
          "uptake capacity ([[U]]) is one of the model's slow variables.",
          "Higher [[G]] = more ambient glutamate (stress above threshold [[G_S]]). Lower [[U]] = less clearance capacity, so "
          "glutamate peaks grow. [[Ca]] rises with dopamine and glutamate during pulses.",
          "Calcium is OBSERVATIONAL: with the contested astrocyte-to-nucleotide coupling off ([[rho_A]] $= 0$, frozen default) it "
          "has no downstream effect, so changing it changes nothing else. Glutamate is normalized to the Reference baseline, "
          "not a concentration."),
    Group("C", "C · Purinergic signaling", ("Nu", "Ad", "a1", "y12", "x7"), ("Nu", "Ad", "a1", "y12", "x7"),
          "The extracellular nucleotide pool, adenosine produced from it, A1 receptor occupancy, and the two microglial "
          "nucleotide-sensing pathways (P2Y12-type and P2X7-type).",
          "Purinergic signals link neuronal activity and stress to astrocytes, neurons (A1 suppression) and microglia "
          "(sensing and reactivity).",
          "Higher [[Nu]] = more nucleotide release (activity, stress). Higher [[a1]] = stronger A1-mediated suppression of release "
          "and firing. Rising [[x7]] = approach to the steep P2X7-type threshold, which drives microglial reactivity.",
          "Concentrations are normalized to the Reference baseline. The P2X7 threshold ratio [[r7]] is not calibrated, and "
          "P2Y12 half-activation is in baseline units, not molar."),
    Group("D", "D · Microglial and inflammatory activity", ("Mr", "Cy", "Mp", "c_hat"), ("Mr", "Cy", "Mp"),
          "Microglial reactivity, the cytokine state it produces, sensing engagement of surveilling microglia, and the "
          "saturating cytokine signal used in feedback.",
          "Microglial reactivity and cytokines close the positive-feedback loop (cytokine -> reactivity) that, together "
          "with stress, makes a persistent state possible in this model.",
          "Higher [[Mr]] = larger reactive fraction; higher [[Cy]] = more cytokine, which suppresses uptake and adds cytokine "
          "stress above [[C_S]]. Lower [[Mp]] = less sensing engagement as reactivity rises.",
          "[[Mr]] is a lumped reactive fraction and [[Cy]] a generic cytokine index; neither is a measured clinical biomarker. "
          "The A2A reactivity modulation ([[Gamma]]) is constant at $1$ under the frozen default [[gamma_A2A]] $= 0$ and is not shown."),
    Group("E", "E · Stress and recovery", ("S", "R", "S_hat"), ("S", "R"),
          "Accumulated stress, the repair reserve, and the recovery of every variable the engine requires to return to "
          "baseline ([[G]], [[S]], [[U]], [[W1]], [[W2]], [[Mr]], [[Cy]]).",
          "Stress integrates the glutamate, activity and cytokine excesses; recovery versus persistence of this system is "
          "the model's main outcome.",
          "Higher [[S]] = more accumulated stress; lower [[R]] = depleted repair capacity, so stress is cleared more slowly. A run "
          "'recovers' when every required variable stays inside its tolerance band for the confirmation interval.",
          "[[S]] and [[R]] are abstract indices without physical units. 'Persistent' means the model settles on a second stable "
          "state; it is a property of the exploratory equations, not a clinical outcome."),
)
BY_GROUP: Dict[str, Group] = {g.key: g for g in GROUPS}

#: All 12 states must appear in some group.
assert set(STATE_NAMES) <= {n for g in GROUPS for n in g.variables}, "a model state is missing from the groups"
assert all(n in BY_NAME for g in GROUPS for n in g.variables)
assert all(v.kind == "state" or (v.name in eb.ALGEBRAIC_OUTPUTS and v.name in Algebraics._fields) for v in VARS), \
    "algebraic not exported by the bridge"


def data_sources_markdown() -> str:
    """Documentation table generated from the catalogue (written to app/docs/visualization_data_sources.md).
    Mathematics is written as LaTeX (`$...$`), which GitHub and every markdown viewer with KaTeX/MathJax typesets."""
    L = ["# Data source of every plotted variable", "",
         "Generated from `app/core/variables.py` by `app/tools/make_viz_docs.py`. Every plotted value comes from the frozen "
         "engine through `app/core/engine_bridge.run`; nothing is synthetic. Time is model time in hours. All other "
         "quantities are dimensionless model variables (no physical units are implied).", "",
         r"Recovery chart (group E): deviation $\lvert x(t) - x_{\mathrm{base}}\rvert$ divided by the engine's per-variable scale "
         r"$s_x$, with the engine's tolerance band $\mathrm{tol}/s_x$ and recovery time, all taken from "
         "`outcomes.compute_outcomes(...)['recovery_primary']`.", ""]
    for g in GROUPS:
        L += [f"## {g.title}", "", "| variable | kind | scale | equation | data source |", "|---|---|---|---|---|"]
        for n in g.variables:
            v = BY_NAME[n]
            L.append(f"| {v.math_label} (`{v.name}`) | {v.kind} | {MT.unit(v.scale)} | ${v.latex}$ | {v.source} |")
        L.append("")
    return "\n".join(L)

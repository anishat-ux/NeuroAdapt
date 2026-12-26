"""Parameter registry: the single source of truth for every NeuroAdapt parameter.

Each entry records the symbol, description, unit, default, sampling range, hard
(validation) range, sampling scale, mechanism tier, value class, whether literature
could realistically constrain it, and a (initially blank) evidence-registry id.

Mechanism tiers
    E  established mechanism            L  literature-supported hypothesis
    H  hypothesis / contested           A  simplifying assumption
Value classes
    X  exploratory placeholder (NOT an empirical value)
    D  derived by Reference calibration (computed, not free)
    C  constrained by a validity condition
Every default below is class X unless marked D or C. NOTHING here is an empirically
measured value, and the tier describes the *mechanism*, not the numerical value.

Times are model hours; rates are per hour; concentrations/capacities are normalized to
the Reference no-input baseline (= 1).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

TIERS = ("E", "L", "H", "A")
VALUE_CLASSES = ("X", "D", "C")
SCALES = ("lin", "log", "fixed")


@dataclass(frozen=True)
class ParamSpec:
    """Specification of one parameter."""

    name: str  # ASCII key used in code and YAML
    symbol: str  # symbol as written in the specification
    section: str  # 'protocol' or 'model'
    group: str
    description: str
    unit: str
    default: Optional[float]
    sample_range: Tuple[float, float]  # default sampling window
    hard_range: Tuple[float, float]  # validation window (>= sample_range)
    scale: str = "lin"
    tier: str = "A"
    value_class: str = "X"
    lit_could_constrain: str = "N"  # Y / P / N
    is_int: bool = False
    constraint: str = ""
    evidence_id: str = ""  # linked evidence-registry id; blank = no evidence linked

    def __post_init__(self) -> None:
        assert self.tier in TIERS, self.name
        assert self.value_class in VALUE_CLASSES, self.name
        assert self.scale in SCALES, self.name
        assert self.lit_could_constrain in ("Y", "P", "N"), self.name
        assert self.section in ("protocol", "model"), self.name


def _p(*args, **kwargs) -> ParamSpec:
    return ParamSpec(*args, **kwargs)


# fmt: off
_SPECS = [
    # ---- protocol (inputs, not states) ------------------------------------------------
    _p("A", "A", "protocol", "protocol", "Dopamine challenge amplitude (multiple of baseline above baseline)", "x baseline", 2.0, (0, 5), (0, 5), "lin", "A", "X", "P"),
    _p("tau_p", "tau_p", "protocol", "protocol", "Pulse duration", "h", 0.5, (0.1, 4), (0.1, 4), "log"),
    _p("T_int", "T_int", "protocol", "protocol", "Interval between pulse onsets", "h", 24.0, (3, 72), (3, 72), "log", constraint="T_int >= tau_p + w"),
    _p("n", "n", "protocol", "protocol", "Number of pulses", "-", 5, (1, 14), (1, 14), "lin", is_int=True),
    _p("T_rec", "T_rec", "protocol", "protocol", "Recovery period after the last pulse", "h", 168.0, (48, 720), (48, 720), "log", constraint="T_rec > T_conf and T_rec >= 48"),
    _p("lead_in", "lead_in", "protocol", "protocol", "No-input lead-in before the first pulse", "h", 24.0, (24, 24), (1, 168), "fixed"),
    # ---- cortical input / dopamine filter / M_bias ------------------------------------
    _p("tau_D", "tau_D", "model", "input", "Effective dopamine-elevation filter time constant (E1)", "h", 0.1, (0.03, 0.5), (0.03, 0.5), "log", "A", "X", "P"),
    _p("c_cue", "c_cue", "model", "input", "Cue-related cortical-drive increase coincident with each pulse", "-", 0.5, (0, 2), (0, 2), "lin"),
    _p("M", "M_bias", "model", "input", "Abstract circuit-bias parameter (scales tonic drive and cue gain)", "-", 0.0, (-1, 1), (-1, 1), "lin", "H"),
    _p("mu_g", "mu_g", "model", "input", "Coupling of M_bias to tonic cortical drive", "-", 0.3, (0, 0.5), (0, 0.5), "lin", "H", constraint="mu_g <= 0.5 (keeps u >= 0.5)"),
    _p("mu_c", "mu_c", "model", "input", "Coupling of M_bias to cue gain", "-", 0.5, (0, 1), (0, 1), "lin", "H", constraint="mu_c <= 1"),
    # ---- glutamate and astrocyte ------------------------------------------------------
    _p("V_G", "V_G", "model", "glutamate/astrocyte", "Maximal astrocytic glutamate uptake (E2)", "1/h", 60.0, (20, 100), (20, 100), "lin", "E", "X", "P"),
    _p("K_G", "K_G", "model", "glutamate/astrocyte", "Uptake half-saturation (relative to baseline G)", "-", 0.5, (0.2, 2), (0.2, 2), "lin", "E", "X", "P"),
    _p("k_G", "k_G", "model", "glutamate/astrocyte", "Other (diffusional) glutamate loss", "1/h", 10.0, (2, 20), (2, 20), "log", "A", "X", "P"),
    _p("eps_pre", "eps_pre", "model", "glutamate/astrocyte", "A1-mediated presynaptic suppression of release", "-", 0.3, (0, 0.6), (0, 0.6), "lin", "E", "X", "P"),
    _p("tau_Ca", "tau_Ca", "model", "glutamate/astrocyte", "Astrocytic calcium time constant (E3)", "h", 0.05, (0.02, 0.5), (0.02, 0.5), "log", "L", "X", "P"),
    _p("phi_Ca", "phi_Ca", "model", "glutamate/astrocyte", "Astrocytic calcium response gain (Ca < phi_Ca)", "-", 1.0, (0, 2), (0, 2), "lin", "L"),
    _p("w_D", "w_D", "model", "glutamate/astrocyte", "Dopamine weight in calcium drive (glutamate weight = 1 - w_D)", "-", 0.5, (0, 1), (0, 1), "lin", "L"),
    _p("K_CaD", "K_CaD", "model", "glutamate/astrocyte", "Half-saturation of dopamine drive to calcium", "-", 1.0, (0.5, 3), (0.5, 3), "lin"),
    _p("K_CaG", "K_CaG", "model", "glutamate/astrocyte", "Half-saturation of glutamate drive to calcium", "-", 1.0, (0.5, 3), (0.5, 3), "lin"),
    _p("tau_U", "tau_U", "model", "glutamate/astrocyte", "Uptake-capacity recovery time constant (E8)", "h", 36.0, (6, 240), (6, 240), "log", "L", "X", "P"),
    _p("k_UC", "k_UC", "model", "glutamate/astrocyte", "Cytokine suppression of uptake capacity (above reference tone)", "1/h", 0.05, (0, 0.3), (0, 0.3), "lin", "L", "X", "P"),
    _p("k_UD", "k_UD", "model", "glutamate/astrocyte", "Exposure-associated suppression of uptake capacity", "1/h", 0.01, (0, 0.1), (0, 0.1), "lin", "H", "X", "P"),
    _p("K_UD", "K_UD", "model", "glutamate/astrocyte", "Half-saturation of dopamine effect on uptake", "-", 1.0, (0.2, 3), (0.2, 3), "lin", "H", "X", "P"),
    _p("k_UG", "k_UG", "model", "glutamate/astrocyte", "Adaptive uptake upregulation by high glutamate", "1/h", 0.01, (0, 0.05), (0, 0.05), "lin", "H", "X", "P"),
    _p("G_a", "G_a", "model", "glutamate/astrocyte", "Glutamate threshold for adaptive upregulation", "-", 2.0, (1.2, 4), (1.2, 4), "lin", "H", "X", "P"),
    _p("U_max", "U_max", "model", "glutamate/astrocyte", "Ceiling of uptake capacity", "-", 1.3, (1.0, 1.5), (1.0, 1.5), "lin", "A", "X", "P", constraint="U_max >= 1"),
    # ---- nucleotides, adenosine, receptors --------------------------------------------
    _p("a_N", "a_N", "model", "purinergic", "Activity-dependent nucleotide release weight (E4)", "1/h", 3.0, (0, 10), (0, 10), "lin", "L"),
    _p("rho_A", "rho_A", "model", "purinergic", "Astrocyte calcium -> nucleotide release coupling (CONTESTED); default OFF", "1/h", 0.0, (0, 10), (0, 10), "lin", "H", constraint="switch: on = 2"),
    _p("a_S", "a_S", "model", "purinergic", "Stress-linked nucleotide efflux", "1/h", 5.0, (0, 20), (0, 100), "log", "L", constraint="surge variant up to 100 (structural stress test)"),
    _p("k_T", "k_T", "model", "purinergic", "Nucleotide loss rate", "1/h", 6.0, (2, 20), (2, 20), "log", "A", "X", "P"),
    _p("k_E", "k_E", "model", "purinergic", "Ectonucleotidase conversion rate", "1/h", 6.0, (2, 20), (2, 20), "log", "A", "X", "P"),
    _p("eps_M", "eps_M", "model", "purinergic", "Microglial boost of ectonucleotidase conversion", "-", 2.0, (0, 5), (0, 5), "lin", "L"),
    _p("f_conv", "f_conv", "model", "purinergic", "Fraction of baseline adenosine production from nucleotide conversion", "-", 0.7, (0.2, 0.9), (0.2, 0.9), "lin", "A", constraint="xi <= 1"),
    _p("k_Ad", "k_Ad", "model", "purinergic", "Adenosine clearance (ENT uptake, adenosine kinase)", "1/h", 12.0, (2, 30), (2, 30), "log", "E", "X", "P"),
    _p("K_12", "K_12", "model", "purinergic", "P2Y12-type half-activation (units of baseline nucleotide level, NOT a concentration)", "-", 1.5, (0.3, 3), (0.3, 3), "log", "A", "X", "P"),
    _p("r7", "r7", "model", "purinergic", "P2X7/P2Y12 normalized threshold ratio K_7/K_12 (NOT calibrated)", "-", 300.0, (3, 3000), (3, 3000), "log", "E", "X", "P", constraint="structural set {3, 30, 300, 3000}"),
    _p("K_A1", "K_A1", "model", "purinergic", "A1 half-activation (normalized adenosine)", "-", 0.5, (0.2, 1.5), (0.2, 1.5), "log", "E", "X", "P"),
    _p("K_A2A", "K_A2A", "model", "purinergic", "A2A half-activation, D2-type MSNs (normalized adenosine)", "-", 3.0, (1.5, 10), (1.5, 10), "log", "E", "X", "P", constraint="K_A2A > K_A1"),
    _p("K_A2A_m", "K_A2A_m", "model", "purinergic", "A2A half-activation, microglia (defaults to K_A2A; shared-pool simplification)", "-", None, (1.5, 10), (1.5, 10), "log", "A", "X", "P", constraint="None => equals K_A2A"),
    # ---- neurons ----------------------------------------------------------------------
    _p("kappa_N", "kappa_N", "model", "neurons", "Firing-rate curve steepness", "-", 4.0, (2, 8), (2, 8), "lin"),
    _p("zeta", "zeta", "model", "neurons", "Weight of ambient glutamate in MSN drive", "-", 0.3, (0, 1), (0, 1), "lin"),
    _p("beta1", "beta1", "model", "neurons", "D1-type facilitation by dopamine", "-", 0.5, (0, 1.5), (0, 1.5), "lin", "L"),
    _p("beta2", "beta2", "model", "neurons", "D2-type inhibition by dopamine", "-", 1.0, (0, 3), (0, 3), "lin", "L"),
    _p("omega", "omega", "model", "neurons", "A2A-D2 antagonism in D2-type MSNs", "-", 0.5, (0, 1), (0, 1), "lin", "E", "X", "P"),
    _p("eps_A1", "eps_A1", "model", "neurons", "A1 postsynaptic inhibition", "-", 0.4, (0, 1), (0, 1), "lin", "E"),
    _p("eps_A2A", "eps_A2A", "model", "neurons", "A2A excitation of D2-type MSNs", "-", 0.3, (0, 1), (0, 1), "lin", "L"),
    _p("N_base_ref", "N10=N20", "model", "neurons", "Reference baseline firing rate (calibration anchor)", "-", 0.2, (0.2, 0.2), (0.2, 0.2), "fixed", "A", "D"),
    # ---- microglia and cytokines ------------------------------------------------------
    _p("s_M", "s_M", "model", "microglia", "Microglial sensing capacity", "-", 1.0, (0, 1.5), (0, 1.5), "lin", "E"),
    _p("nu", "nu", "model", "microglia", "Sensing-reactivity antagonism", "-", 0.5, (0, 1), (0, 1), "lin"),
    _p("k_X7", "k_X7", "model", "microglia", "P2X7-type drive to reactivity", "1/h", 0.5, (0, 2), (0, 2), "lin", "E"),
    _p("k_Cy", "k_Cy", "model", "microglia", "Cytokine feedback drive to reactivity", "1/h", 0.02, (0, 0.2), (0, 0.2), "lin", "A", "C"),
    _p("k_MS", "k_MS", "model", "microglia", "Stress drive to reactivity", "1/h", 0.3, (0, 1), (0, 1), "lin"),
    _p("k_off", "k_off", "model", "microglia", "Reactivity decay", "1/h", 0.1, (0.02, 0.5), (0.02, 0.5), "log", "A", "X", "P"),
    _p("gamma_A2A", "gamma_A2A", "model", "microglia", "Microglial A2A effect on reactivity (signed)", "-", 0.0, (-0.5, 1), (-0.5, 1), "lin", "H", constraint="Gamma > 0"),
    _p("q_M", "q_M", "model", "microglia", "Cytokine production per unit reactivity", "1/h", 1.0, (0, 3), (0, 3), "lin", "A", "X", "P"),
    _p("k_C", "k_C", "model", "microglia", "Cytokine clearance", "1/h", 0.5, (0.1, 2), (0.1, 2), "log", "A", "X", "P"),
    _p("K_c", "K_c", "model", "microglia", "Cytokine saturation constant", "-", 1.0, (0.2, 5), (0.2, 5), "log", "A", "X", "P"),
    # ---- plasticity -------------------------------------------------------------------
    _p("eta1", "eta1", "model", "plasticity", "D1-type plasticity rate", "1/h", 0.2, (0.02, 1), (0.02, 1), "log"),
    _p("eta2", "eta2", "model", "plasticity", "D2-type plasticity rate", "1/h", 0.2, (0.02, 1), (0.02, 1), "log"),
    _p("kappa1", "kappa1", "model", "plasticity", "D1 potentiation gain", "-", 1.0, (0, 3), (0, 3), "lin", "E"),
    _p("lambda1", "lambda1", "model", "plasticity", "D1 depression gain without dopamine", "-", 0.1, (0, 1), (0, 1), "lin", "E"),
    _p("lambda2", "lambda2", "model", "plasticity", "D2 depression gain with dopamine", "-", 0.5, (0, 1), (0, 1), "lin", "L"),
    _p("psi2", "psi2", "model", "plasticity", "D2 potentiation gain without dopamine (CONTESTED); default OFF", "-", 0.0, (0, 1), (0, 1), "lin", "H", constraint="switch: on = 0.1"),
    _p("K_P", "K_P", "model", "plasticity", "Dopamine-gate half-saturation", "-", 1.0, (0.2, 3), (0.2, 3), "lin"),
    _p("iota_C", "iota_C", "model", "plasticity", "Cytokine effect on plasticity gain (signed)", "-", 0.0, (-0.5, 1), (-0.5, 1), "lin", "H", constraint="g_C = 1 + iota_C*c_hat > 0"),
    _p("W_max", "W_max", "model", "plasticity", "Upper bound of synaptic strength", "-", 2.0, (1.5, 3), (1.5, 3), "lin", constraint="W_max >= 1"),
    _p("W_min", "W_min", "model", "plasticity", "Lower bound of synaptic strength", "-", 0.3, (0.2, 0.8), (0.2, 0.8), "lin", constraint="W_min <= 1"),
    _p("inv_tau_W1", "1/tau_W1", "model", "plasticity", "D1-type synaptic recovery rate (strictly > 0 in primary configuration)", "1/h", 0.02, (0.001, 0.1), (0.0, 0.1), "log", constraint="0 only in persistent-plasticity variant"),
    _p("inv_tau_W2", "1/tau_W2", "model", "plasticity", "D2-type synaptic recovery rate (strictly > 0 in primary configuration)", "1/h", 0.02, (0.001, 0.1), (0.0, 0.1), "log", constraint="0 only in persistent-plasticity variant"),
    # ---- stress and reserve -----------------------------------------------------------
    _p("sigma_G", "sigma_G", "model", "stress/reserve", "Glutamate-driven stress gain", "-", 0.5, (0, 2), (0, 2), "lin"),
    _p("sigma_N", "sigma_N", "model", "stress/reserve", "Activity-driven stress gain", "-", 0.3, (0, 2), (0, 2), "lin"),
    _p("sigma_C", "sigma_C", "model", "stress/reserve", "Cytokine-driven stress gain", "-", 0.5, (0, 2), (0, 2), "lin"),
    _p("G_S", "G_S", "model", "stress/reserve", "Glutamate stress threshold", "-", 2.0, (1.2, 4), (1.2, 4), "lin", "A", "C", constraint="G_S >= 1"),
    _p("N_S", "N_S", "model", "stress/reserve", "Activity stress threshold", "-", 0.6, (0.3, 0.9), (0.3, 0.9), "lin", "A", "C", constraint="N_S >= Nbar0"),
    _p("C_S", "C_S", "model", "stress/reserve", "Cytokine stress threshold", "-", 0.5, (0.1, 2), (0.1, 2), "lin", "A", "C", constraint="C_S >= Cy0"),
    _p("kappa0", "kappa0", "model", "stress/reserve", "Stress repair rate (scaled by reserve R)", "1/h", 0.1, (0.02, 0.5), (0.02, 0.5), "log"),
    _p("K_S", "K_S", "model", "stress/reserve", "Stress saturation constant", "-", 1.0, (0.2, 3), (0.2, 3), "lin"),
    _p("k_Rg", "k_Rg", "model", "stress/reserve", "Reserve refill rate", "1/h", 0.02, (0.005, 0.1), (0.005, 0.1), "log", constraint="k_Rg > 0"),
    _p("k_Ru", "k_Ru", "model", "stress/reserve", "Reserve use rate", "1/h", 0.1, (0, 0.5), (0, 0.5), "lin"),
]
# fmt: on

REGISTRY = {s.name: s for s in _SPECS}
assert len(REGISTRY) == len(_SPECS), "duplicate parameter names in registry"

PROTOCOL_NAMES = tuple(s.name for s in _SPECS if s.section == "protocol")
MODEL_NAMES = tuple(s.name for s in _SPECS if s.section == "model")

# Switch "on" values (exploratory). The default for both contested mechanisms is OFF (0).
SWITCH_ON_VALUES = {"rho_A": 2.0, "psi2": 0.1}

# Standard structural alternatives for the P2X7 normalized threshold ratio.
R7_STRUCTURAL = (3.0, 30.0, 300.0, 3000.0)


def specs() -> list:
    """Return all parameter specs in declaration order."""
    return list(_SPECS)


def defaults(section: Optional[str] = None) -> dict:
    """Default values keyed by parameter name (optionally restricted to a section)."""
    return {s.name: s.default for s in _SPECS if section in (None, s.section)}


CSV_COLUMNS = (
    "name", "symbol", "section", "group", "description", "unit", "default",
    "sample_min", "sample_max", "hard_min", "hard_max", "scale", "tier",
    "value_class", "lit_could_constrain", "constraint", "evidence_id",
)


def export_csv(path) -> None:
    """Write the registry as CSV (docs/parameter_registry.csv)."""
    import csv

    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_COLUMNS)
        for s in _SPECS:
            w.writerow([
                s.name, s.symbol, s.section, s.group, s.description, s.unit,
                "" if s.default is None else s.default,
                s.sample_range[0], s.sample_range[1], s.hard_range[0], s.hard_range[1],
                s.scale, s.tier, s.value_class, s.lit_could_constrain, s.constraint, s.evidence_id,
            ])

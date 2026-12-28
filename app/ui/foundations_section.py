"""Section E of the Model Architecture page: the mathematical foundations. Presentation only: every equation, relation, value and
setting comes from `app.core.foundations` (and through it from the engine and the registries). Subsections are expanders, collapsed
by default; Streamlit does not allow an expander inside an expander, so dense detail inside them uses tabs and selectors."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from app.core import architecture as AR
from app.core import equation_terms as ET
from app.core import foundations as F
from app.core import interactions as I
from app.core import mathtext as MT
from app.core import mechanisms as X
from app.ui import theme as T
from neuroadapt_model.registry import REGISTRY  # noqa: E402
from neuroadapt_model.state import EQUATION_OF_STATE, STATE_NAMES  # noqa: E402

STATE_OF = {e: s for s, e in EQUATION_OF_STATE.items()}
EFFECT_WORD = {"+": "adds", "-": "removes", "\u00b1": "adds or removes"}
NOT_VALIDATION = ("Numerical accuracy means the equations are solved accurately. It is not evidence that the equations describe biology "
                  "accurately: a precisely computed trajectory of an unvalidated model is still a property of the model.")
ASSUMPTIONS = (
    "**Well-mixed pools.** Every state is one number for the whole system: there is no space, compartment, cell or synapse.",
    "**Quasi-steady computed quantities.** Firing rates, occupancies and drives follow the current state instantaneously; only the 12 "
    "states have dynamics.",
    "**Normalization.** All quantities are dimensionless and scaled so that the Reference rests at its anchors; no physical units are implied.",
    "**Smoothed thresholds.** Every positive part $[x]_+$ is smoothed near $0$ (definition in *Algebraic relations*), so the equations are "
    "continuously differentiable; this is a numerical choice, not a biological property.",
    "**Calibrated, then fixed, constants.** The derived constants are solved once at the Reference and reused unchanged by every "
    "altered condition, so an altered condition can rest at a different baseline.",
    "**Generic input.** The protocol input is a rectangular pulse train imposed from outside; it is not a model of any substance or release process.",
    "**Fixed structure.** Four contested mechanisms are present in the equations but multiplied by switches that are $0$ in the Reference; "
    "the equation forms themselves (saturating terms, linear losses, Hill coefficient 2) are modelling choices.",
)
CANNOT = (
    "that the equations, their forms or their parameter values are biologically correct (every parameter value is an exploratory "
    "placeholder and the evidence registry records no established entry);",
    "that a term written in an equation corresponds to a real process of that size, sign or speed;",
    "that a feature of the solution, such as a persistent high-stress state, exists in biology because it exists in these equations;",
    "anything about processes the equations do not contain (see *What the model does not represent*).",
)
CAN = (
    "that the equations are internally consistent: the typeset equations, terms and relations equal the engine's code at many states "
    "(tests), the Reference rests exactly at its anchors, and the dependency structure is cross-checked numerically;",
    "that, for these equations and parameter values, the solver's results are reproducible to the recorded hashes and converged at the "
    "frozen tolerance.",
)


def sym(n: str) -> str:
    return "$\\varepsilon(t)$" if n == I.INPUT else MT.inline(n)


def place(p: str) -> str:
    return f"relation {MT.inline(p[4:])}" if p.startswith("rel:") else p


def _go_d(name: str) -> None:
    st.session_state["sec_d_var"] = name


# ------------------------------------------------------------------------------------------------ A. overview
def _overview() -> None:
    c = F.overview()
    T.md(f"NeuroAdapt is a system of **{c['equations']} ordinary differential equations** (E1\u2013E12) for **{c['states']} state "
         f"variables**, plus **{c['computed']} computed quantities** given by algebraic relations. Only the states have dynamics: the "
         "solver advances them in time, and each computed quantity is recomputed from the current states whenever the equations are "
         f"evaluated. The right-hand sides contain {c['terms']} named terms.")
    T.md("$$ \\frac{dx}{dt} = f\\big(x,\\ \\varepsilon(t);\\ p,\\ c\\big),\\qquad x = (D, G, \\mathrm{Ca}, \\mathrm{Nu}, \\mathrm{Ad}, "
         "\\mathrm{Mr}, \\mathrm{Cy}, U, W_1, W_2, S, R) $$")
    T.md("Here $x$ is the state, $\\varepsilon(t)$ the protocol input, $p$ the parameters and $c$ the derived constants. The computed "
         "quantities are intermediate steps inside $f$.")
    rows = [
        {"Kind": "State variable", "Count": c["states"], "Has dynamics": "yes (one equation each)", "Example": MT.inline("Nu")},
        {"Kind": "Computed quantity", "Count": c["computed"], "Has dynamics": "no (recomputed from the states)", "Example": MT.inline("x7")},
        {"Kind": "Parameter", "Count": c["parameters"], "Has dynamics": "no (fixed for a run)", "Example": MT.inline("V_G")},
        {"Kind": "Derived constant", "Count": c["derived_constants"], "Has dynamics": "no (set once by the Reference calibration)", "Example": MT.inline("s_G")},
        {"Kind": "External input", "Count": 1, "Has dynamics": "no (imposed by the protocol)", "Example": "$\\varepsilon(t)$"},
    ]
    T.table(pd.DataFrame(rows), fmt="{:.0f}")
    T.caption(f"Of the {c['parameters']} parameters, {c['model_parameters']} belong to the model and {c['protocol_parameters']} to the "
              f"stimulation protocol; {c['switches']} model parameters are switches that are $0$ in the Reference.")


# ------------------------------------------------------------------------------------------------ B. differential equations
def _equations() -> None:
    T.md("**All governing equations.** Each is copied from the mathematical registry, which is verified against the engine's code.")
    for i in range(1, 13):
        e = f"E{i}"
        T.md(f"**{e}** \u00b7 {AR.label_with_symbol(STATE_OF[e])}\n\n$$ {MT.full_equation(e)} $$")
    T.md("**Terms of one equation**")
    e = st.selectbox("Equation", [f"E{i}" for i in range(1, 13)], key="sec_e_eq",
                     format_func=lambda k: f"{k} \u00b7 {AR.plain_label(STATE_OF[k])}")
    s = STATE_OF[e]
    m = AR.BY_NUMBER[AR.MECH_OF_VARIABLE[s]]
    rows = []
    for t in ET.terms_of(e):
        if not t.active:
            st_ = f"disabled in the Reference ({MT.inline(t.switch)} $= 0$)"
        elif t.disabled_sources:
            st_ = "enabled; its dependence on " + ", ".join(sym(x) for x, _ in t.disabled_sources) + " is disabled"
        else:
            st_ = "enabled"
        srcs = ", ".join(sym(x) for x in t.sources if x != s) or "\u2014"
        rows.append({"Term": X.TERM_TITLES[t.id], "Contribution": f"${t.latex}$", "Effect": f"{EFFECT_WORD[t.effect]} {sym(s)}",
                     "Other states it reads": srcs, "In the Reference": st_})
    T.table(pd.DataFrame(rows))
    T.caption("Each row is one named term of the engine; the terms of an equation sum to its right-hand side (verified at many states). "
              "*Other states it reads* includes states that reach the term through computed quantities.")
    st.markdown(f"[Section B: {m.title}](#mech-{m.number}) \u00b7 [Section C: interactions](#section-c) \u00b7 "
                "[Section D: explore this state](#section-d)")
    st.button(f"Show {AR.plain_label(s)} in Section D", key=f"sec_e_go_{e}", on_click=_go_d, args=(s,))


# ------------------------------------------------------------------------------------------------ C. algebraic relations
def _relations() -> None:
    T.md("Computed quantities have **no state of their own**. Each is a closed-form function of the states, the input, parameters and "
         "derived constants, evaluated in the order listed (later ones use earlier ones).")
    T.md(f"**Positive part.** Every bracket $[x]_+$ means the smoothed positive part: $$ {MT.POSITIVE_PART} $$ with "
         f"$\\epsilon_s = {F.numerics()['eps_s']:g}$. It is exactly $0$ for $x \\le 0$, so a baseline sitting on a threshold produces no drift.")
    tabs = st.tabs([f"{m.number} \u00b7 {m.title}" for m in AR.MECHANISMS[:8] if m.algebraics])
    for tab, m in zip(tabs, [m for m in AR.MECHANISMS[:8] if m.algebraics]):
        with tab:
            for a in m.algebraics:
                states = [x for x in STATE_NAMES if x in AR._reach(a)]
                parts = []
                if states:
                    parts.append("the states " + ", ".join(sym(x) for x in states))
                if "eps" in AR._reach(a):
                    parts.append("the protocol input $\\varepsilon(t)$")
                T.md(f"**{AR.label_with_symbol(a)}**  \n$$ {MT.full_relation(a)} $$")
                T.caption("Depends on " + (" and ".join(parts) or "parameters only") + " (directly or through other computed quantities).")
    T.md("**Helper quantities written inside equations**")
    for e, d in MT.EQUATION_HELPERS.items():
        for name, tex in d.items():
            if e == "E5":
                continue
            T.md(f"$$ {tex} $$")
    T.caption("These are abbreviations used in E4/E5 and E8; the effective constants $K_7 = r_7\\,K_{12}$ and $K_{\\mathrm{A2A},m}$ are "
              "shown with the relations that use them.")


# ------------------------------------------------------------------------------------------------ D. parameters
def _parameters() -> None:
    c = F.overview()
    T.md(f"All **{c['parameters']} parameters** of the registry, grouped by the mechanism whose mathematics contains them. Values are the "
         "frozen Reference configuration. Model parameter values are exploratory placeholders, not measurements.")
    T.md("**Role** says how a parameter enters: " + "; ".join(f"*{v}*" for v in F.ROLE_LABEL.values()) + ".")
    groups = F.parameter_groups()
    tabs = st.tabs([f"{g['number']} \u00b7 {g['title']}" for g in groups])
    for tab, g in zip(tabs, groups):
        with tab:
            rows = []
            for p in g["params"]:
                r = F.parameter_row(p)
                where = ", ".join(place(x) for x in r["written_in"]) or ("calibration of " + ", ".join(MT.inline(x) for x in r["calibration"])
                                                                       if r["calibration"] else "\u2014")
                rows.append({"Parameter": f"{r['description']} {r['symbol']}", "Reference": F.reference_text(p), "Unit": r["unit"],
                             "Role": F.ROLE_LABEL[r["role"]] + (" (switch)" if r["switch"] else ""), "Where": where,
                             "Explore": "slider" if r["explore"]["adjustable"] else "fixed"})
            T.table(pd.DataFrame(rows))
    T.md("**Switches.** " + "; ".join(f"{MT.inline(p)}: {MT.render(MT.description(p), block=False)}, Reference value "
                                     f"${float(REGISTRY[p].default):g}$" for p in AR.SWITCH_PARAMETERS)
         + ". At $0$ the term or dependence each controls is present in the equations but contributes nothing; Explore keeps them at $0$. "
           "The abstract bias knob $M_{\\mathrm{bias}}$ is also $0$ in the Reference. See [Section B: switches](#mech-9).")
    T.md(f"**Special cases.** {MT.inline('K_A2A_m')} has no value of its own: it equals {MT.inline('K_A2A')}. "
         f"{MT.inline('inv_tau_W1')} and {MT.inline('inv_tau_W2')} are stored as rates and appear in E9 and E10 as "
         f"{MT.inline('tau_W1')} and {MT.inline('tau_W2')}. {MT.inline('f_conv')} and {MT.inline('N_base_ref')} enter only the "
         "calibration of the derived constants (subsection F).")


# ------------------------------------------------------------------------------------------------ E. initial conditions
def _initial() -> None:
    T.md("Every run starts from a **no-input baseline**. For the Reference it is the state below. Most values are anchors imposed by the "
         "model's normalization, not measurements; the two microglial values are solved so that E6 and E7 are at rest there.")
    rows = [{"State": AR.label_with_symbol(r["name"]),
             "Equation": r["equation"], "Initial value": f"${X.number_tex(r['value'])}$", "Scale": r["scale"], "How it is fixed": r["origin"]}
            for r in F.initial_rows()]
    T.table(pd.DataFrame(rows))
    b = AR.foundations()["baseline_activity"]
    T.md(f"$\\mathrm{{Mr}}_0$ is the root in $(0, 1)$ of $$ {MT.MR0_CONDITION} $$ with "
         f"$$ {MT.CALIBRATION_ANCHORS['Cy0']} $$ (E7 at rest), which the engine solves in closed form. The baseline firing rates are "
         f"$N_1 = {X.number_tex(b['N1'])}$ and $N_2 = {X.number_tex(b['N2'])}$ (the anchor {MT.inline('N_base_ref')}).")
    T.caption("A hypothetical altered condition starts from its own no-input baseline, solved by the engine with the Reference's derived "
              "constants; outcomes are measured relative to that baseline. Initial values are model anchors and are not supported as "
              "measurements by the evidence registry.")


# ------------------------------------------------------------------------------------------------ F. constants and input
def _constants_input() -> None:
    T.md("**Derived constants** are not parameters. They are solved once, at the Reference, so that the no-input system rests exactly at "
         "its anchors, and then held fixed for every run, including altered conditions.")
    rows = [{"Constant": r["symbol"], "Value": f"${X.number_tex(r['value'])}$", "What it anchors": r["role"],
             "Used in": ", ".join(place(x) for x in r["used_in"])} for r in F.derived_rows()]
    T.table(pd.DataFrame(rows))
    tab1, tab2 = st.tabs(["How they are calibrated", "The anchors used"])
    with tab1:
        for k, tex in MT.CALIBRATION.items():
            T.md(f"$$ {tex} $$")
    with tab2:
        T.md("Occupancies and drives evaluated at the anchors ($\\mathrm{Nu} = \\mathrm{Ad} = 1$, no input):")
        for k, tex in MT.CALIBRATION_ANCHORS.items():
            T.md(f"$$ {tex} $$")
    T.md("**Protocol input.** The only external input is the pulse indicator, a rectangular pulse train:")
    for k in ("eps", "t_k", "t_end"):
        T.md(f"$$ {MT.INPUT_FUNCTION[k]} $$")
    T.md(f"It enters E1 directly, with amplitude {MT.inline('A')}, and the cortical drive $$ {MT.RELATIONS['u']} $$ "
         "Because $\\varepsilon(t)$ jumps at each onset and offset, the solver integrates each piece separately (subsection G).")
    rows = [{"Protocol": f"{r['key']} ({r['role']})", "$n$": r["values"]["n"], "$A$": r["values"]["A"], MT.inline("tau_p") + " (h)": r["values"]["tau_p"],
             MT.inline("T_int") + " (h)": r["values"]["T_int"], "$T_{\\mathrm{rec}}$ (h)": r["values"]["T_rec"], "$t_{\\mathrm{lead}}$ (h)": r["lead_in"]}
            for r in F.protocol_rows()]
    T.table(pd.DataFrame(rows), fmt="{:g}")
    T.caption("The documented protocols. They are computational settings, not a dosing regimen; the registry records the input as an "
              "abstract knob with insufficient evidence (E21).")


# ------------------------------------------------------------------------------------------------ G. numerics
def _numerics() -> None:
    n = F.numerics()
    s, cv = n["solver"], n["convergence"]
    T.md(f"**Solver.** {s['method']} (an implicit Runge\u2013Kutta method of order 5), relative tolerance ${X.number_tex(s['rtol'])}$, "
         f"absolute tolerance ${X.number_tex(s['atol'])}$, with dense output. These are part of the frozen configuration.")
    T.md("**Piecewise integration.** The run is split into segments on which $\\varepsilon(t)$ is constant, with boundaries exactly at the "
         "pulse onsets and offsets, so the solver never steps across a jump. The state is continuous at a boundary; computed quantities "
         "that read $\\varepsilon(t)$ jump there. Outcomes are computed from the full solution, never from the plotted samples.")
    T.md(f"**Why an implicit method.** The convergence study reports a stiffness ratio of about {cv['stiffness_ratio']} at the baseline "
         "(mildly stiff), so implicit methods are the default.")
    T.md(f"**Convergence.** Against a {cv['reference_method']} solution at relative tolerance ${X.number_tex(cv['reference_rtol'])}$, the "
         f"frozen tolerance was acceptable in {cv['frozen_cases'][0]} of {cv['frozen_cases'][1]} test cases. Acceptance rule: {cv['acceptance_rule']} "
         f"The coarsest tolerance acceptable in every case was ${X.number_tex(cv['coarsest_rtol'])}$; the frozen setting is tighter.")
    T.md("**Constraints the engine enforces** before a run (a violation is reported, never silently corrected):\n\n"
         + "\n".join(f"- {F.CONSTRAINTS_TEX[code]}" for code, _ in n["constraints"]))
    rep = n["reproducibility"]
    rows = [{"Run": k.replace("_", " "), "Solver nodes": v["n_nodes"], "Repeat identical": "yes" if v["repeat_identical"] else "no",
             "Exact hash (first 12)": v["hash_exact"][:12], "Rounded hash (first 12)": v["hash_rounded"][:12]} for k, v in rep["runs"].items()]
    T.md("**Reproducibility.** Recorded hashes of the documented runs:")
    T.table(pd.DataFrame(rows), fmt="{:.0f}")
    ok = sum(n["frozen_files"].values())
    T.caption(f"Configuration hash {n['config_hash'][:16]}\u2026 ({'matches' if n['config_hash'] == n['frozen_config_hash'] else 'does NOT match'} "
              f"the frozen one); {ok} of {len(n['frozen_files'])} frozen engine checks pass. Engine version {n['engine_version']}.")
    T.info(NOT_VALIDATION)


# ------------------------------------------------------------------------------------------------ H. assumptions and limitations
def _assumptions() -> None:
    T.md("**Mathematical assumptions**\n\n" + "\n".join(f"- {a}" for a in ASSUMPTIONS))
    s = AR.registry_summary()
    T.md(f"**Evidence.** {AR.LEVEL_LABEL['established']}: **none**. The registry's {s['entries']} entries are proposed mechanisms "
         f"({len(s['levels']['proposed_mechanism'])}), exploratory hypotheses ({len(s['levels']['exploratory_hypothesis'])}) or model "
         f"assumptions ({len(s['levels']['model_assumption'])}); every citation is recalled and unverified, and every parameter value is exploratory.")
    T.md("**Mathematical consistency is shown:**\n\n" + "\n".join(f"- {x}" for x in CAN))
    T.md("**Biological validity is not.** The equations cannot establish:\n\n" + "\n".join(f"- {x}" for x in CANNOT))
    T.md("**Known omissions:** " + "; ".join(o.label for o in AR.OMISSIONS) + ". Details: [What the model does not represent](#not-represented).")
    T.caption(AR.MEDIATION_NOTE)


SUBSECTIONS = (
    ("A \u00b7 Model overview", _overview), ("B \u00b7 Differential equations", _equations), ("C \u00b7 Algebraic relations", _relations),
    ("D \u00b7 Parameters", _parameters), ("E \u00b7 Initial conditions", _initial), ("F \u00b7 Constants and input functions", _constants_input),
    ("G \u00b7 Numerical methods", _numerics), ("H \u00b7 Assumptions and limitations", _assumptions),
)


def render_section() -> None:
    st.markdown('<div id="section-e"></div>', unsafe_allow_html=True)
    T.section("E \u00b7 Mathematical foundations")
    T.md("The technical reference behind Sections A\u2013D: every equation, relation, parameter, constant, initial value and solver setting "
         "of the model, taken from the engine and its registries. Each subsection is collapsed; open the one you need.")
    for title, fn in SUBSECTIONS:
        with st.expander(title, expanded=False):
            fn()

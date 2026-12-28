"""Section C of the Model Architecture page: how the mechanisms depend on one another in the equations. Presentation only: every
dependence shown is a `LinkInfo` of `app.core.interactions`, i.e. a link of the verified dependency graph. Wording describes
mathematical dependence, never biological action."""
from __future__ import annotations
import html
import pandas as pd
import streamlit as st
from app.core import architecture as AR
from app.core import interactions as I
from app.core import mathtext as MT
from app.core import mechanisms as X
from app.ui import mechanism_sections as MS
from app.ui import theme as T

ROUTE_TEXT = {"direct": "direct", "mediated": "through computed quantities", "both": "direct and through computed quantities"}
LIMIT_CAN = (
    "which quantities are present in which equations (read from the equations; their existence is cross-checked against a numerical "
    "perturbation of the frozen engine);",
    "through which computed quantities each dependence passes according to the algebraic relations (read symbolically, not tested by "
    "holding those quantities fixed);",
    "which dependences are enabled in the Reference and which are disabled because a switch is $0$;",
    "the route by which the protocol input reaches each variable, counted in dependence steps.",
)
LIMIT_CANNOT = (
    "that the same interaction occurs in biology, or that its direction, sign or size is right: a dependence is in the graph because "
    "it is written in the equations, and the evidence registry classes the support for several of them as contested or exploratory;",
    "that one quantity determines another in tissue, or that a pathway followed through the graph is a pathway that operates in biology;",
    "the order or timing of events: a step counts dependences, not time, and the speed of any change is set by the time constants;",
    "that a missing dependence means a missing biological interaction (see *What the model does not represent*);",
    "that a closed loop in the equations, such as the one between microglial reactivity and the cytokine level, corresponds to a "
    "biological feedback loop;",
    "that a route through computed quantities is a numerically demonstrated chain of effects: routes are read from the algebraic "
    "relations, not from experiments on the engine that hold intermediate quantities fixed.",
)
SECTION_TEXTS = (LIMIT_CAN, LIMIT_CANNOT)


def sym(name: str) -> str:
    return "$\\varepsilon(t)$" if name == I.INPUT else MT.inline(name)


def dep(L: I.LinkInfo) -> str:
    return f"{sym(L.source)} \u2192 {sym(L.destination)}"


def status_text(L: I.LinkInfo) -> str:
    if not L.active:
        return "disabled (" + ", ".join(f"{MT.inline(p)} $= 0$" for p in L.switches) + ")"
    if L.partly_disabled:
        return "enabled; one responsible term is disabled (" + ", ".join(f"{MT.inline(p)} $= 0$" for p in L.switches) + ")"
    return "enabled"


def mediators_text(L: I.LinkInfo) -> str:
    return ", ".join(MT.inline(m) for m in L.mediators) or "\u2014"


def plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


# ------------------------------------------------------------------------------------------------ overview
def _stat_cards() -> None:
    c = I.overview_counts()
    cards = (
        (f"{c['state_links']}", f"dependences between the 12 state variables are present in the equations: {c['state_active']} enabled "
                                f"in the Reference, {c['state_disabled']} disabled by a switch"),
        (f"{c['input_links']}", "dependences on the protocol input, which is imposed from outside and is not a state variable"),
        (f"{c['via_neuronal']}", f"of the {c['total']} dependences run through the neuronal-activity mediator, which is not a state variable"),
        (f"{c['mediated_only'] + c['both']}", f"of the {c['total']} reach their equation at least partly through computed quantities "
                                              f"({c['mediated_only']} only that way, {c['both']} also directly); {c['direct_only']} are direct only"),
    )
    cols = st.columns(4)
    for col, (big, text) in zip(cols, cards):
        with col, st.container(border=True):
            T.md(f"### {big}")
            T.caption(text)


def matrix_html() -> str:
    head = "".join(f'<th title="{html.escape(AR.BY_NUMBER[t].title)}">{t}</th>' for t in I.TARGETS)
    rows = []
    for o in I.ORIGINS:
        title = "Protocol input (external)" if o == I.INPUT else AR.BY_NUMBER[o].title
        cells = []
        for t in I.TARGETS:
            ls = I.cell(o, t)
            status = I.cell_status(ls)
            n = len(ls)
            diag = " diag" if o == t else ""
            tip = "none" if not ls else f"{plural(n, 'dependence')} from {title} to {AR.BY_NUMBER[t].title}"
            cells.append(f'<td class="c {status}{diag}" title="{html.escape(tip)}">{n if n else ""}</td>')
        label = "Input" if o == I.INPUT else str(o)
        rows.append(f'<tr><th class="rowh" title="{html.escape(title)}">{label}</th>{"".join(cells)}</tr>')
    return (f'<div class="na-matrix-wrap"><table class="na-matrix"><thead><tr><th class="corner" aria-label="rows: where a dependence starts; columns: whose equation contains it"></th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def _overview() -> None:
    T.subsection("Overview")
    _stat_cards()
    legend = " \u00b7 ".join(f"**{t}** {AR.BY_NUMBER[t].title}" for t in I.STATE_MECHANISMS)
    T.md(f"**Which mechanisms depend on which.** Rows say where a dependence starts (the protocol input, or the mechanism that owns "
         f"the quantity); columns say whose equation contains it. Each number counts verified dependences. {legend}.")
    st.markdown(matrix_html(), unsafe_allow_html=True)
    T.caption("Every counted dependence is present in the equations. Shaded: all of them are enabled in the Reference. Outlined: some are "
              "disabled or partly disabled in the Reference. "
              "Dashed and grey: all are disabled. Blank: none. A cell on the diagonal counts dependences inside one mechanism. "
              "Mechanism 2 (neuronal activity) owns no state variable and section 9 (switches) is not a mechanism enabled in the Reference, so neither has a "
              "row or column: neuronal activity appears below as a mediator, and the switches as disabled connections.")


# ------------------------------------------------------------------------------------------------ one pair of mechanisms
def _pair_inspector() -> None:
    T.subsection("Connections between mechanisms")
    opts = {I.pair_key(o, t): (o, t, n) for o, t, n in I.pair_options()}
    labels = {k: f"{I.name_of_origin(o)} \u2192 {t} \u00b7 {AR.BY_NUMBER[t].title}  ({plural(n, 'dependence')})" for k, (o, t, n) in opts.items()}
    key = st.selectbox("Choose a pair of mechanisms", [None] + list(opts), format_func=lambda k: "None" if k is None else labels[k], key="sec_c_pair")
    if not key:
        T.caption("Choose a pair to see which dependences it contains, how each one is carried and which equation terms are responsible.")
        return
    o, t, n = opts[key]
    ls = I.cell(o, t)
    act = sum(L.active for L in ls)
    T.md(f"**{I.name_of_origin(o)} \u2192 {t} \u00b7 {AR.BY_NUMBER[t].title}:** {plural(n, 'dependence')} present in the equations "
         f"({act} enabled in the Reference, {n - act} disabled).")
    rows = [{"Dependence": dep(L), "Route": ROUTE_TEXT[L.route], "Computed quantities on the route": mediators_text(L),
             "Equation terms": f"{len(L.terms)}", "In the Reference": status_text(L)} for L in ls]
    T.table(pd.DataFrame(rows))
    T.caption("Routes are read from the algebraic relations; see the note on mediation under *Mediators and shared variables*.")
    if any(len(L.terms) > 1 for L in ls):
        T.caption("Where a dependence has more than one equation term, each term is a separate contribution in the equations; they are listed below.")
    with st.expander("Equation terms behind these dependences"):
        for L in ls:
            T.md(f"**{dep(L)}**")
            for tid in L.terms:
                term = AR.ET.TERMS[tid]
                off = "" if term.active else f" *(disabled: {MT.inline(term.switch)} $= 0$)*"
                T.md(f"- {term.equation} \u00b7 {X.TERM_TITLES[tid]}: ${term.latex}$ {off}")
    ev = {}
    for L in ls:
        for item in I.link_evidence(L):
            ev[item["row"]["id"]] = item
    if ev:
        T.md("**Registry entries about what is written here** (never upgraded; full entries are in Section B): "
             + "; ".join(f"{i} ({ev[i]['standing'].level_label.lower()})" for i in sorted(ev)) + ".")
    else:
        T.md("**No evidence-registry entry is attached** to the terms of these dependences: they are purely mathematical.")
    if any(not L.evidence_ids for L in ls) and ev:
        T.caption("Some dependences in this pair have no registry entry attached: " +
                  ", ".join(dep(L) for L in ls if not L.evidence_ids) + ".")
    _pair_links(key, o, t, ls)


def _pair_links(key: str, o, t: int, ls) -> None:
    wk = f"sec_c_link_{key}"
    st.pills("Show one of these dependences in the diagram (Section A)", [f"{L.source}>{L.destination}" for L in ls], key=wk, default=None,
             format_func=lambda k: dep(I.link(*k.split(">"))), on_change=MS._open_link, args=(wk,))
    parts = [f"[Section A \u2191](#section-a)"]
    if o != I.INPUT:
        parts.append(f"[Section B: {AR.BY_NUMBER[o].title}](#mech-{o})")
    parts.append(f"[Section B: {AR.BY_NUMBER[t].title}](#mech-{t})")
    st.markdown(" \u00b7 ".join(parts))


# ------------------------------------------------------------------------------------------------ mediators and shared variables
def _mediators() -> None:
    T.subsection("Mediators and shared variables")
    c = I.overview_counts()
    T.md("A dependence is **direct** when the source quantity is written in a responsible equation term, and **mediated** when it reaches "
         "the term only through computed quantities such as occupancies, drives and saturating functions. "
         f"Of the {c['total']} dependences, {c['direct_only']} are direct only, {c['both']} are both and {c['mediated_only']} are mediated only. "
         "A mediating quantity has no state of its own: it is recomputed from the 12 state variables each time the equations are evaluated. "
         "It is part of the model's arithmetic, not a separate entity; whether anything in biology corresponds to it is a separate question.")
    T.info("**How mediation was determined.** " + AR.MEDIATION_NOTE)
    nm = I.neuronal_mediator()
    srcs = ", ".join(sym(s) for s in nm["origins"])
    dsts = ", ".join(sym(s) for s in nm["targets"])
    T.md(f"**Neuronal activity as a mediator.** It is the most heavily used one: {len(nm['links'])} of the {c['total']} dependences run through it. "
         "It is not a state variable. It is the group of computed quantities "
         + ", ".join(AR.label_with_symbol(q) for q in nm["quantities"]) +
         f" (input drives, normalized firing rates, their mean and the plasticity eligibilities). In the equations, {srcs} reach {dsts} through it. "
         f"It belongs to mechanism 2 ([Section B](#mech-2)).")
    shared = I.shared_signals()
    if shared:
        T.md("**Signals that several mechanisms depend on:** " + "; ".join(
            f"{sym(r['name'])} (owned by {AR.BY_NUMBER[r['owner']].title}) is used by {plural(len(r['mechanisms']), 'other mechanism')}" for r in shared) + ".")
    conv = I.convergence_points()
    if conv:
        T.md("**Quantities that depend on several mechanisms:** " + "; ".join(
            f"{sym(r['name'])} ({plural(len(r['origins']), 'origin')})" for r in conv) + ".")
    with st.expander("All mediating quantities"):
        rows = [{"Quantity": r["label"], "Belongs to": f"{r['owner']} \u00b7 {AR.BY_NUMBER[r['owner']].title}",
                 "Dependences through it": r["links"], "Enabled in the Reference": r["active"],
                 "Part of neuronal activity": "yes" if r["neuronal"] else ""} for r in I.mediator_rows()]
        T.table(pd.DataFrame(rows), fmt="{:.0f}")
    with st.expander("Signals and convergence points in detail"):
        rows = [{"State variable": f"{AR.label_with_symbol(r['name'])}", "Owner": AR.BY_NUMBER[r["owner"]].title,
                 "Mechanisms that depend on it": ", ".join(AR.BY_NUMBER[m].title for m in r["mechanisms"])} for r in shared]
        T.table(pd.DataFrame(rows))
        rows = [{"State variable": f"{AR.label_with_symbol(r['name'])}", "Owner": AR.BY_NUMBER[r["owner"]].title,
                 "It depends on": ", ".join("protocol input" if o == I.INPUT else AR.BY_NUMBER[o].title for o in r["origins"])} for r in conv]
        T.table(pd.DataFrame(rows))


# ------------------------------------------------------------------------------------------------ active and disabled
def _active_disabled() -> None:
    T.subsection("Enabled and disabled connections")
    c = I.overview_counts()
    T.md("Three terms are used for the status of a dependence:\n\n" + "\n".join(f"- **{n}**: {t}" for n, t in AR.STATUS_DEFINITIONS))
    T.md(f"All {c['total']} dependences are present in the equations. At the frozen defaults, {c['state_active']} of the {c['state_links']} "
         f"dependences between state variables and all {c['input_links']} dependences on the protocol input are enabled. "
         f"{c['state_disabled']} are disabled because a switch parameter is $0$, and {c['partly_disabled']} further dependences are enabled "
         "but include one disabled term. The switches are described in Section B ([switches](#mech-9)); the ninth section is not a "
         "mechanism, because none of its terms is enabled in the Reference.")
    rows = []
    for r in I.switch_rows():
        p = r["param"]
        whole = ", ".join(dep(L) for L in r["links_disabled"]) or "\u2014"
        part = ", ".join(dep(L) for L in r["links_partly"]) or "\u2014"
        ev = "; ".join(f"{x['id']} ({s.level_label.lower()})" for x, s in zip(r["evidence"], r["standings"])) or "\u2014"
        rows.append({"Switch": f"{MT.inline(p)}: {MT.render(r['description'], block=False)}", "Reference value": f"${r['default']:g}$",
                     "Dependences disabled": whole, "Enabled, one term disabled": part, "Registry entries": ev})
    T.table(pd.DataFrame(rows))
    T.md("**Alternative configurations.** The equations contain these switches so that the dependences can be examined. The Explore page keeps all of "
         "them at $0$. A configuration that set one above $0$ (the engine's own tests do this to verify the dependences) would enable the "
         "listed terms, which are already present in the equations, and could change the simulated behaviour. That would be a different parameter set, not the Reference, "
         "and it would not show that the interaction occurs in biology: the registry records the evidence for what each switch controls as "
         "contested (E07, E14, E18, E19). The Reference is never changed by it.")


# ------------------------------------------------------------------------------------------------ protocol input
def _protocol_input() -> None:
    T.subsection("Protocol input")
    lay = I.reach_layers()
    T.md("The protocol input is **imposed on the model from outside**. It has two parts: the pulse indicator $\\varepsilon(t)$, which switches each "
         "pulse on or off, and the amplitude $A$. At each pulse it also raises the cortical drive $u$, a computed quantity. The model does not "
         "simulate where this input comes from. It is an abstract stimulation, not a state variable that the equations evolve (the registry "
         "records it as an abstract input with insufficient evidence, E21). Every other quantity is either a state variable, evolved by "
         "the equations, or a quantity computed from the states. The abstract bias knob $M_{\\mathrm{bias}}$ also changes the cortical drive; "
         "it is $0$ in the Reference.")
    rows = [{"Dependence": dep(L), "Route": ROUTE_TEXT[L.route], "Computed quantities on the route": mediators_text(L),
             "Equation terms": "; ".join(f"{AR.ET.TERMS[t].equation} \u00b7 {X.TERM_TITLES[t]}" for t in L.terms), "In the Reference": status_text(L)}
            for L in I.input_rows()]
    T.table(pd.DataFrame(rows))
    steps = I.reach_by_step()
    T.md(f"**How far it reaches.** At the frozen defaults the input reaches {len(lay)} of the 12 state variables through dependences that are "
         "enabled in the Reference. "
         + " ".join(f"Step {k}: " + ", ".join(sym(s) for s in ss) + "." for k, ss in steps)
         + " Step 1 holds the states whose equations depend on the input itself; each later step holds states that depend on a state of an earlier step. "
           "Steps count dependences, not time.")
    first = {m: min(lay[s] for s in AR.BY_NUMBER[m].states) for m in I.STATE_MECHANISMS}
    T.caption("First step at which each mechanism is reached: " + "; ".join(f"{AR.BY_NUMBER[m].title} {first[m]}" for m in I.STATE_MECHANISMS) + ".")


# ------------------------------------------------------------------------------------------------ interpretation
def _interpretation() -> None:
    T.subsection("What this graph can and cannot establish")
    T.md("**It can establish**, about the model:\n\n" + "\n".join(f"- {s}" for s in LIMIT_CAN))
    T.md("**It cannot establish:**\n\n" + "\n".join(f"- {s}" for s in LIMIT_CANNOT))
    s = AR.registry_summary()
    ev_ids = sorted({i for L in I.links() for i in L.evidence_ids})
    rows = {r["id"]: r for r in AR.EV.rows()}
    counts = {k: 0 for k in AR.LEVELS}
    for i in ev_ids:
        counts[AR.standing(rows[i]).level] += 1
    c = I.overview_counts()
    pairs = I.two_way_pairs()
    T.md(f"**Evidence.** {AR.LEVEL_LABEL['established']}: **none**. {c['with_evidence']} of the {c['total']} dependences have at least one registry entry "
         f"attached to what is written in them ({len(ev_ids)} distinct entries: proposed mechanism {counts['proposed_mechanism']}, exploratory hypothesis "
         f"{counts['exploratory_hypothesis']}, model assumption {counts['model_assumption']}); {c['without_evidence']} have none and are purely mathematical. "
         f"All {s['entries']} citations are recalled and unverified, and every parameter value is exploratory.")
    if pairs:
        T.md("**Closed loops in the equations.** These pairs of state variables each appear in the other's equation: "
             + ", ".join(f"{sym(a)} and {sym(b)}" for a, b in pairs)
             + ". Such a loop is a property of the equations that shapes the simulated behaviour; whether a comparable loop operates in biology is a separate empirical question.")


def _full_list() -> None:
    with st.expander(f"All {len(I.links())} dependences"):
        rows = [{"Dependence": dep(L), "From \u2192 to": f"{I.short_origin(L.origin)} \u2192 {L.target}", "Route": ROUTE_TEXT[L.route],
                 "Computed quantities on the route": mediators_text(L), "Terms": len(L.terms), "In the Reference": status_text(L)} for L in I.links()]
        T.table(pd.DataFrame(rows))


def render_section() -> None:
    st.markdown('<div id="section-c"></div>', unsafe_allow_html=True)
    T.section("C \u00b7 Interactions")
    T.md("Section A drew every dependence of the equations on a diagram, and Section B described each mechanism. This section shows how the "
         "mechanisms depend on one another **in the equations**. A count or an arrow here means that one quantity appears in another "
         "quantity's equation, directly or through computed intermediate quantities. It does not mean that the same interaction has been "
         "shown to occur in biology. Eight mechanisms take part; the ninth section of Section B (switches) is not a mechanism, because its terms "
         "are switched off in the Reference, so it appears here only as disabled connections.")
    _overview()
    _pair_inspector()
    _mediators()
    _active_disabled()
    _protocol_input()
    _interpretation()
    _full_list()

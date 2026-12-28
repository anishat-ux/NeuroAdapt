"""Section B of the Model Architecture page: the nine mechanism sections and their overview. Presentation only; every fact comes
from `app.core.mechanisms` / `app.core.architecture` (which read the equation, term, parameter and evidence registries)."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from app.core import architecture as AR
from app.core import mathtext as MT
from app.core import mechanisms as X
from app.ui import theme as T

STATUS_CLASS = {"active": "on", "observational": "obs", "disabled": "off"}
EFFECT_WORD = {"+": "adds to", "-": "removes from", "\u00b1": "adds or removes"}


def sym(name: str) -> str:
    return "$\\varepsilon(t)$" if name == AR.INPUT_NODE else MT.inline(name)


def badge(kind: str, label: str) -> str:
    return f'<span class="na-badge {STATUS_CLASS[kind]}">{label}</span>'


def link_text(src: str, dst: str, active: bool = True) -> str:
    return f"{sym(src)} \u2192 {sym(dst)}" + ("" if active else " (disabled)")


# ------------------------------------------------------------------------------------------------ cross-links into Section A
def _focus_group(group: str) -> None:
    st.session_state["arch_focus"] = group
    st.session_state["arch_conn"] = None


def _open_link(widget_key: str) -> None:
    pair = st.session_state.get(widget_key)
    if not pair:
        return
    src, dst = pair.split(">")
    conn = X.connection_for(src, dst)
    st.session_state["arch_conn"] = conn
    st.session_state[f"arch_link_{conn}"] = pair
    st.session_state["arch_focus"] = "all"


def _cross_links(m: AR.Mechanism) -> None:
    groups, links = X.MECH_GROUPS[m.key], X.mechanism_links(m.key)
    if groups:
        cols = st.columns(len(groups) + 1)
        for col, g in zip(cols, groups):
            col.button(f"Focus the diagram on: {X.GROUP_SHORT[g]}", key=f"mech_focus_{m.key}_{g}", on_click=_focus_group, args=(g,),
                       use_container_width=True)
    if links:
        st.pills("Show one of its connections in the diagram (Section A)", [f"{s}>{d}" for s, d in links], key=f"mech_link_{m.key}",
                 format_func=lambda k: link_text(*k.split(">"), AR.link(*k.split(">"))["active"]), default=None,
                 on_change=_open_link, args=(f"mech_link_{m.key}",))
    st.markdown("[\u2191 Go to the diagram (Section A)](#section-a)")


# ------------------------------------------------------------------------------------------------ overview
def render_overview() -> None:
    cards = X.overview()
    for row in range(0, 9, 3):
        cols = st.columns(3)
        for col, c in zip(cols, cards[row:row + 3]):
            with col, st.container(border=True):
                T.md(f"**{c['number']} \u00b7 {c['title']}**")
                st.markdown(badge(c["status"]["kind"], c["status"]["label"]), unsafe_allow_html=True)
                if c["number"] == 2:
                    var = "Mediator: $N_1,\\ N_2,\\ \\bar{N}$ (not a state variable)"
                elif c["number"] == 9:
                    var = "Switches: " + ", ".join(MT.inline(p) for p in AR.SWITCH_PARAMETERS) + " and $M_{\\mathrm{bias}}$"
                else:
                    var = "States: " + ", ".join(MT.inline(s) for s in c["states"])
                T.md(var)
                s = c["standing"]
                T.caption(f"{c['terms']} equation terms \u00b7 {c['parameters']} parameters \u00b7 {c['evidence']} registry entries "
                          f"(proposed {s['proposed_mechanism']}, exploratory {s['exploratory_hypothesis']}, "
                          f"assumption {s['model_assumption']}, established {s['established']})")
                st.markdown(f"[Details \u2193](#mech-{c['number']})")


# ------------------------------------------------------------------------------------------------ one mechanism
def _variables_table(m: AR.Mechanism) -> None:
    rows = []
    for v in m.variables:
        kind = "State variable" if v in AR.STATE_NAMES else ("Mediator (neuronal activity)" if v in AR.HUB_VARIABLES else "Derived quantity")
        rows.append({"Quantity": AR.label_with_symbol(v), "Kind": kind, "Reference value": AR.reference_value(v)})
    if rows:
        T.table(pd.DataFrame(rows), fmt="{:.4g}")


def _background(m: AR.Mechanism) -> None:
    T.subsection("Biological background")
    for s in X.BACKGROUND[m.key]:
        T.md(s)
    T.caption("General orientation only. What the literature reports, as recorded by this project, is under *Evidence and uncertainty*.")


def _represents(m: AR.Mechanism) -> None:
    T.subsection("What this model represents")
    st_ = X.reference_status(m)
    st.markdown(badge(st_["kind"], st_["label"]) + (f" {MT.render(st_['detail'])}" if st_["detail"] else ""), unsafe_allow_html=True)
    T.md(m.represents)
    if m.number == 2:
        T.md("Neuronal activity is **not a state variable**: it is computed from the current state each time the equations are evaluated, "
             "and it enters the equations of other mechanisms through the quantities below.")
    if m.number != 9:
        _variables_table(m)
        T.caption("Reference value = value at the no-input Reference baseline. All quantities are dimensionless and normalized; no physical units are implied.")
    mod = X.module_for(m.key)
    if mod:
        T.caption(f"A live Reference-versus-modified comparison of this process is on the Model Modules page ('{mod.key}').")


def _mathematics(m: AR.Mechanism) -> None:
    T.subsection("Mathematical implementation")
    if m.number == 9:
        _switch_mathematics()
        return
    if not m.equations:
        T.md("This mechanism has no differential equation of its own. Its quantities are algebraic relations of the state:")
    for e in X.equation_blocks(m.key):
        T.md(f"**Equation {e['id']}**, rate of change of {sym(AR.ET.STATE_OF_EQUATION[e['id']])}:\n\n$$ {e['latex']} $$")
    if m.relations:
        T.md("**Algebraic relations**" + (" (computed from the state, no dynamics of their own):" if m.number != 2 else ":"))
        for r in X.relation_blocks(m.key):
            T.md(f"$$ {r['latex']} $$")
    terms = X.term_rows(m.key)
    if terms:
        T.md("**Term by term** (each row is one named contribution of the engine):")
        rows = []
        for t in terms:
            if not t["active"]:
                status = f"disabled in the Reference ({MT.inline(t['switch'])} $= 0$)"
            elif t["disabled_sources"]:
                status = "enabled; its dependence on " + ", ".join(sym(s) for s, _ in t["disabled_sources"]) + " is disabled (" + \
                         ", ".join(f"{MT.inline(sw)} $= 0$" for _, sw in t["disabled_sources"]) + ")"
            else:
                status = "enabled"
            rows.append({"Term": t["title"], "Equation": t["equation"], "Contribution": f"${t['latex']}$",
                         "Effect": f"{EFFECT_WORD[t['effect']]} {sym(t['destination'])}", "In the Reference": status})
        T.table(pd.DataFrame(rows))


def _gate_quantity(switch: str) -> str:
    """The algebraic quantity through which a switch reaches the terms that read a source only through it (read from the relations)."""
    for a, tex in MT.RELATIONS.items():
        if switch in MT.symbols_in(tex.split("=", 1)[1]):
            return a
    return ""


def _switch_mathematics() -> None:
    T.md("**Active Reference behaviour: none of these acts.** Each switch below multiplies a term or a dependence that is present in the "
         "equations. In the frozen Reference every switch is $0$, so the term is identically zero (or the dependence is absent).")
    for c in AR.switch_cards():
        p = c["param"]
        T.md(f"**{MT.inline(p)}**: {AR.REGISTRY[p].description}. Reference value ${c['default']:g}$ ({c['kind']}).")
        if p == "M":
            T.md(f"It enters only the cortical drive: $$ {c['relation']} $$ At $M_{{\\mathrm{{bias}}}} = 0$ it has no effect on the Reference.")
            continue
        lines = []
        for tid in c["terms_off"]:
            t = AR.ET.TERMS[tid]
            lines.append(f"- The whole term **{X.term_title(t)}** ({t.equation}) is multiplied by it:\n\n  $${t.latex}$$")
        deps = {}
        for tid, src in c["dependencies_off"]:
            deps.setdefault(src, []).append(AR.ET.TERMS[tid])
        gate = _gate_quantity(p)
        for src, ts in deps.items():
            via = f" through {MT.inline(gate)}" if gate else ""
            lines.append(f"- {sym(src)} reaches " + ", ".join(f"**{X.term_title(t)}** ({t.equation})" for t in ts) + f"{via} only; at $0$ that dependence is absent.")
        T.md("**If it were turned on** (not the Reference):\n" + "\n".join(lines))


def _parameters(m: AR.Mechanism) -> None:
    T.subsection("Inputs and parameters")
    T.md("**Reference configuration.** The values below are the frozen defaults. Model parameters are exploratory placeholders, not "
         "measurements; protocol values (where listed) are the documented stimulation settings.")
    rows = []
    for r in X.parameter_rows(m.key):
        ex = r["explore"]
        explore = (f"slider ({ex['group']})" if ex["adjustable"] else ("fixed (contested switch, $0$)" if r["param"] in AR.SWITCH_PARAMETERS else "fixed"))
        rows.append({"Parameter": f"{r['name']} {r['symbol']}", "Reference": r["reference_text"],
                     "Where it enters": "; ".join(r["where"]) or "\u2014", "Raising it": r["increase"] or "\u2014",
                     "Lowering it": r["decrease"] or "\u2014", "Explore": explore})
    if rows:
        df = pd.DataFrame(rows)
        if (df["Raising it"] == "\u2014").all() and (df["Lowering it"] == "\u2014").all():       # no tabulated effect for any parameter here
            df = df.drop(columns=["Raising it", "Lowering it"])
            T.caption("None of these parameters has a tabulated raising/lowering effect or an Explore slider.")
        T.table(df)
    dc = X.derived_constants(m.key)
    if dc:
        T.md("**Constants set by the Reference calibration** (not parameters, not adjustable): "
             + ", ".join(f"${MT.latex_of(d['name'])} = {X.number_tex(d['value'])}$" for d in dc) + ".")
    n = X.indirect_parameter_count(m.key)
    if n and m.number != 9:
        T.caption(f"{n} further parameters reach this mechanism only through quantities of other mechanisms; they are listed with the mechanism that owns them.")
    T.md("**Alternative configurations.** In *Explore the Model* the adjustable parameters can be changed to build a hypothetical altered "
         "condition. That condition is a different set of numbers for the same equations, not a different biological state; the Reference "
         "itself never changes. The switches stay at $0$ in Explore.")
    gaps = X.evidence_gaps(m.key)
    if gaps:
        T.caption("No dedicated evidence-registry entry for: " + ", ".join(MT.inline(p) for p in gaps) + ". Their values are exploratory placeholders.")


def _connections(m: AR.Mechanism) -> None:
    T.subsection("Connections to other mechanisms")
    if m.number == 9:
        T.md("The links these switches would restore, and the Reference status of each:")
        for L in AR.graph()["links"]:
            if not L["active"] or L["inactive_terms"]:
                sw = ", ".join(f"{MT.inline(p)} $= 0$" for p in L["switches"])
                T.md(f"- {link_text(L['source'], L['destination'])}: {sw} " + ("(the whole link is disabled)" if not L["active"] else "(one term of an otherwise enabled link)"))
    elif m.number == 2:
        T.md("Neuronal activity takes part in the dependencies below as an intermediate step (the drive passes through the quantities above):")
        for L in m.passes_through:
            T.md(f"- {link_text(L['source'], L['destination'])}")
    else:
        g = X.connection_groups(m.key)
        for title, key in (("Upstream: what this mechanism depends on in the equations", "upstream"),
                           ("Downstream: what depends on this mechanism in the equations", "downstream")):
            T.md(f"**{title}.**")
            if not g[key]:
                T.md("None.")
            for item in g[key]:
                T.md(f"- {item['other']}: " + ", ".join(link_text(s, d, a) for s, d, a in item["links"]))
    _cross_links(m)


def _evidence(m: AR.Mechanism) -> None:
    T.subsection("Evidence and uncertainty")
    c = m.standing_counts
    T.md(f"**{AR.LEVEL_LABEL['established']}: none.** Registry entries for this mechanism: {len(m.evidence)} "
         f"(proposed mechanism {c['proposed_mechanism']}, exploratory hypothesis {c['exploratory_hypothesis']}, "
         f"model assumption {c['model_assumption']}). Every citation is recalled and unverified, and every parameter value is exploratory.")
    for item in X.evidence_rows(m.key):
        r, s = item["row"], item["standing"]
        clean = X.plain_registry_text
        T.md(f"**{r['id']}** \u2014 {clean(r['claim'])}.  \n*{s.label}.*")
        if r["what_it_cannot_justify"]:
            T.md(f"Cannot justify: {clean(r['what_it_cannot_justify'])}.")
        if r["key_challenge"]:
            T.md(f"Key challenge: {clean(r['key_challenge'])}")
        T.caption(f"Citation as recorded: {clean(r['citation'])}")
    if not m.evidence:
        T.md("No evidence-registry entry is attached to this mechanism.")


def _limitations(m: AR.Mechanism) -> None:
    T.subsection("Limitations")
    T.md("**What the model does not capture here.**")
    for s in X.ABSTRACTIONS[m.key]:
        T.md(f"- {s}")
    om = X.omissions_for(m.key)
    if om:
        T.md("**Related omissions** (listed in *What the model does not represent*): " + "; ".join(o.label for o in om) + ".")
    T.md("**What cannot be concluded.**")
    for s in X.CANNOT_CONCLUDE[m.key]:
        T.md(f"- {s}")
    T.caption("An equation here shows what the model contains. It does not show that the biology works this way.")


def render_mechanism(m: AR.Mechanism) -> None:
    st.markdown(f'<div id="mech-{m.number}"></div>', unsafe_allow_html=True)
    st_ = X.reference_status(m)
    with st.expander(f"{m.number} \u00b7 {m.title}  \u2014  {st_['label']}", expanded=False):
        _background(m)
        _represents(m)
        _mathematics(m)
        _parameters(m)
        _connections(m)
        _evidence(m)
        _limitations(m)


def render_section() -> None:
    T.section("B \u00b7 Mechanisms")
    T.md("The model is described in nine sections: eight mechanisms and the switches that are off in the Reference. Each section separates general **background** from what the model **implements**, shows the "
         "equations term by term, and states the evidence and the limits. " + MT.render(X.BACKGROUND_CAPTION))
    T.md("**Overview.** Open a card's details below, or go straight to the section.")
    render_overview()
    for m in AR.MECHANISMS:
        render_mechanism(m)

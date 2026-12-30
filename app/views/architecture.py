"""Model Architecture & Mechanisms: section A, the biological system (cell-level diagram of the verified dependency graph)."""
import streamlit as st
from app.core import architecture as AR
from app.core import mathtext as MT
from app.core import param_guide as PG
from app.ui import arch_diagram as AD
from app.ui import explorer_section as ES
from app.ui import foundations_section as FS
from app.ui import interaction_sections as IS
from app.ui import mechanism_sections as MS
from app.ui import param_ui as PU
from app.ui import theme as T

NODE_HTML = {"pn": "", "st": "$D$", "dv": "$\\tilde{d}$", "md": "$N_1$", "ex": "$\\varepsilon(t)$"}


def sym(name: str) -> str:
    return "$\\varepsilon(t)$" if name == AR.INPUT_NODE else MT.inline(name)


def name_of(name: str) -> str:
    return AR.diagram_label(name)


def _legend() -> None:
    """Colour-independent legend: each kind of element has its own outline (solid, dotted, double, dashed)."""
    line = lambda cls: f'<svg viewBox="0 0 40 12"><path class="{cls}" d="M2 6 L32 6"/><path d="M27 2 L36 6 L27 10z" style="fill:var(--na-text);stroke:none"/></svg>'  # noqa: E731
    items = [
        ("Biological group: cells or extracellular signals", '<span class="sw pn"></span>'),
        ("Model state variable (integrated over time)", '<span class="sw st"></span>'),
        ("Derived quantity (computed from the states)", '<span class="sw dv"></span>'),
        ("Intermediate mediator (not a state variable)", '<span class="sw md"></span>'),
        ("External protocol input", '<span class="sw ex"></span>'),
        ("Enabled in the Reference (solid)", line("on")),
        ("Disabled in the Reference (dashed, with its switch)", line("off")),
    ]
    body = "".join(f'<div class="it">{icon}<span>{text}</span></div>' for text, icon in items)
    st.markdown(f'<div class="na-lg">{body}</div>', unsafe_allow_html=True)
    T.caption("Every arrow is **present in the equations**. " + " ".join(f"*{name}*: {text}" for name, text in AR.STATUS_DEFINITIONS[1:]))


def _evidence_strip() -> None:
    s = AR.registry_summary()
    lv = s["levels"]
    st.markdown(
        MT.render(f"**Evidence standing of the model's {s['entries']} registered relationships.** "
                  f"{AR.LEVEL_LABEL['established']}: **none** ({len(lv['established'])}). "
                  f"{AR.LEVEL_LABEL['proposed_mechanism']}: {len(lv['proposed_mechanism'])}. "
                  f"{AR.LEVEL_LABEL['exploratory_hypothesis']}: {len(lv['exploratory_hypothesis'])}. "
                  f"{AR.LEVEL_LABEL['model_assumption']}: {len(lv['model_assumption'])}. "
                  f"All {s['entries']} citations are recalled and unverified, and all {s['values_exploratory']} parameter values are exploratory."),
        unsafe_allow_html=True)


def _disabled_summary() -> None:
    T.subsection("Connections disabled in the Reference")
    T.caption("These dependences are present in the equations but are switched off by a parameter that is $0$ in the frozen Reference, so "
              "they contribute nothing to the Reference simulation.")
    rows = []
    for L in AR.graph()["links"]:
        if L["active"]:
            continue
        sw = ", ".join(f"{MT.inline(p)} $= {float(AR.REGISTRY[p].default):g}$ ({MT.description(p)})" for p in L["switches"])
        rows.append(f"- {sym(L['source'])} \u2192 {sym(L['destination'])} ({name_of(L['source'])} \u2192 {name_of(L['destination'])}): {sw}")
    T.md("\n".join(rows))


def _all_connections() -> None:
    with st.expander("All connections shown in the diagram"):
        for o in AR.connection_options():
            status = "" if o["active"] else " (disabled in the Reference)"
            T.md(f"**{o['label']}**{status if o['kind'] == 'local' else ''}: " + ", ".join(_link_label(p) for p in o["links"]))


def _link_label(pair) -> str:
    return f"{sym(pair[0])} \u2192 {sym(pair[1])}"


def _inspect_link(src: str, dst: str) -> None:
    d = AR.link_detail(src, dst)
    L = d["link"]
    T.subsection(f"{name_of(src)} {sym(src)} \u2192 {name_of(dst)} {sym(dst)}")
    if d["active"]:
        T.md("**Status: present in the equations and enabled in the Reference.** " + (f"{len(d['inactive_terms'])} of its {len(L['terms'])} terms are disabled in the Reference; see below."
                                                        if d["inactive_terms"] else ""))
    else:
        sw = ", ".join(f"{MT.inline(p)} $= {float(AR.REGISTRY[p].default):g}$" for p in d["switches"])
        T.warning("**Present in the equations, disabled in the Reference** (" + sw + "). This dependence contributes nothing to the "
                  "Reference simulation. " + " ".join(d["reasons"]))
    route = []
    if d["direct"] or not d["via_hub"]:
        route.append("directly")
    if d["via_hub"]:
        route.append("through neuronal activity (a mediator computed from the state, not a state variable)")
    T.md(f"**How the dependence is carried.** {' and also '.join(route).capitalize()}."
         + (" Intermediate quantities on the path: " + ", ".join(AR.label_with_symbol(m) for m in d["mediators"]) + "." if d["mediators"] else ""))
    T.caption(AR.MEDIATION_NOTE)
    T.md(f"**Responsible equation terms ({len(d['terms'])}).**")
    for t in d["terms"]:
        off = "" if t.active else f" *(disabled in the Reference: {MT.inline(t.switch)} $= 0$)*"
        T.md(f"**{t.equation}**, rate of change of {sym(t.destination)}: {t.role}{off}\n\n$$ {t.latex} $$")
    ps = d["parameters"]
    T.md("**Parameters involved.** " + ", ".join(PG.display(p) if p in PG.GUIDE else f"{REG_DESC(p)} ({MT.inline(p)})" for p in ps))
    ns = AR.numerical_status(src, dst)
    T.caption({"active": "Numerical check: perturbing the source in the frozen engine changes this derivative at the Reference defaults "
                         "(the existence of the dependence is checked; its route is not).",
               "disabled": "Numerical check: perturbing the source changes nothing at the Reference defaults; the dependence appears only "
                           "when its switch is turned on.",
               "input": "The protocol input is not a state, so this link is not part of the state-to-state Jacobian check; its terms "
                        "contain the input directly or through an intermediate quantity."}[ns])
    with st.expander("Evidence-registry entries behind these terms"):
        rows = {r["id"]: r for t in d["terms"] for r in t.evidence}
        for r in rows.values():
            T.md(f"**{r['id']}** \u2014 {r['claim']}  \n{AR.standing(r).label}")
        if not rows:
            T.md("No evidence-registry entry is attached to these terms: they are purely mathematical.")


def REG_DESC(p: str) -> str:
    return MT.description(p)


def _inspector() -> tuple:
    opts = AR.connection_options()
    by_key = {o["key"]: o for o in opts}
    c1, c2 = st.columns([3, 2])
    with c1:
        conn = st.selectbox("Inspect a connection", [None] + list(by_key), format_func=lambda k: "None (show everything)" if k is None else by_key[k]["label"],
                            key="arch_conn")
    sel_link = None
    if conn:
        pairs = by_key[conn]["links"]
        with c2:
            pick = st.pills("Link within this connection", [f"{a}>{b}" for a, b in pairs], key=f"arch_link_{conn}",
                            format_func=lambda k: _link_label(k.split(">")), default=None)
        if pick:
            sel_link = tuple(pick.split(">"))
        elif len(pairs) == 1:
            sel_link = tuple(pairs[0])
    return conn, by_key, sel_link


def _seed_from_url() -> None:   # also `?cpair=input>7` for Section C
    """`?focus=astro&conn=astro>purinergic>off&link=Ca>Nu` opens the page with that selection (shareable, and used by the QA tools)."""
    qp, valid = st.query_params, {o["key"] for o in AR.connection_options()}
    if qp.get("dvar"):
        st.session_state.setdefault("sec_d_var", qp["dvar"])
    if qp.get("cpair"):
        st.session_state.setdefault("sec_c_pair", qp["cpair"])
    if qp.get("focus") in AR.GROUP_BY_KEY:
        st.session_state.setdefault("arch_focus", qp["focus"])
    if qp.get("conn") in valid:
        st.session_state.setdefault("arch_conn", qp["conn"])
        if qp.get("link"):
            st.session_state.setdefault(f"arch_link_{qp['conn']}", qp["link"])


def main() -> None:
    _seed_from_url()
    st.title("Model Architecture & Mechanisms")
    T.caption("How the NeuroAdapt equations are organised and what depends on what. This page describes a simplified mathematical model, "
              "not biological reality.")
    with st.expander("Display names and equation symbols"):
        T.caption("Labels on this page use the app's display names; every equation and formula keeps the original symbols, "
                  "and a note under each displayed equation links the two.")
        PU.display_name_reference(identifiers=False)
    st.markdown('<div id="section-a"></div>', unsafe_allow_html=True)
    T.section("A \u00b7 The biological system")
    T.md("The diagram groups the model's 12 state variables by the biological structure they stand for and draws **only** the "
         "dependencies that are present in the equations: every arrow is a verified link of the equation-term registry, and its "
         "existence is cross-checked against a numerical perturbation of the frozen engine. An arrow means *this quantity appears in that quantity's "
         "equation*; it does not mean that the biology has been shown to work this way.")
    _evidence_strip()
    focus_opts = ["all"] + [g.key for g in AR.DIAGRAM_GROUPS]
    f = st.pills("Focus on one group", focus_opts, default="all", key="arch_focus",
                 format_func=lambda k: "All groups" if k == "all" else AR.GROUP_BY_KEY[k].title)
    focus = f or "all"
    conn, by_key, sel_link = _inspector()
    st.markdown(AD.render(focus=focus, selected=sel_link, selected_segment=conn if conn and not sel_link and by_key[conn]["kind"] == "segment" else None),
                unsafe_allow_html=True)
    _legend()
    T.caption("The cell drawings are schematic illustrations of the groups. They carry no structural information: the model has no "
              "morphology, branches or spines.")
    _disabled_summary()
    _all_connections()
    with st.container():     # one fixed element: the inspector's size changes with the selection without shifting what follows
        if sel_link:
            _inspect_link(*sel_link)
        elif conn:
            T.subsection(by_key[conn]["label"])
            T.md("This connection carries " + str(len(by_key[conn]["links"])) + " verified links. Choose one above to see its equation terms.\n\n"
                 + "\n".join(f"- {_link_label(p)}: {name_of(p[0])} \u2192 {name_of(p[1])}" for p in by_key[conn]["links"]))
        else:
            T.caption("Choose a connection above to see which equation terms carry it, which parameters it involves and, for a disabled "
                      "connection, which switch is responsible.")
    st.markdown('<div id="not-represented"></div>', unsafe_allow_html=True)
    T.section("What the model does not represent")
    T.md("NeuroAdapt is a small, simplified mathematical model. The processes below are **absent from the equations**. That does not "
         "make them biologically unimportant: it only means this simulation cannot say anything about them, and results should not "
         "be read as if they had been ruled out.")
    for row in range(0, len(AR.OMISSIONS), 3):          # rows of three so the cards line up
        cols = st.columns(3)
        for col, o in zip(cols, AR.OMISSIONS[row:row + 3]):
            with col, st.container(border=True):
                T.md(f"**{o.label}**")
                T.caption("Documented omission" if o.kind == "documented_omission" else "Absent by construction")
                T.md(o.text)
                T.caption(f"Source: {o.source}")
    MS.render_section()
    IS.render_section()
    ES.render_section()
    FS.render_section()


def render(as_page: bool = True) -> None:
    """Render the architecture/mechanisms content. `as_page` is accepted for API symmetry with the
    other concept sections; the internal title is always shown since it labels this large section."""
    main()


if __name__ == "__main__":   # run directly as a (hidden) st.Page; concepts.py imports render() instead
    render(as_page=True)

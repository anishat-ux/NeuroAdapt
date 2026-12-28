"""Section D of the Model Architecture page: explore one state variable or computed quantity. Presentation only: every fact comes
from `app.core.explorer` (which reads the variable cards, terms, parameter guide, slider catalogue, modules and evidence registry).
The Reference is always shown as the Reference; any parameter change happens either in the live comparison (two engine runs, the
Reference and one modified setting) or on the Explore page, which runs only when the user asks."""
from __future__ import annotations
import pandas as pd
import streamlit as st
from app.core import architecture as AR
from app.core import engine_bridge as eb
from app.core import explorer as EXP
from app.core import interactions as I
from app.core import mathtext as MT
from app.core import modules as MOD
from app.core import param_guide as PG
from app.ui import interaction_sections as IS
from app.ui import mechanism_sections as MS
from app.ui import module_comparison as MC
from app.ui import theme as T
from app.ui.plots import group_figure
from app.ui.state import run_cached

KEY = "sec_d_var"
REFERENCE_PROTOCOL = "A-secondary"
INTRO = ("Pick any of the 12 state variables or 26 computed quantities to see, in one place, what it is in the model, how it is "
         "defined, what it depends on and what depends on it, which parameters are written in its mathematics, the evidence and the "
         "limits. **Reference values** are the frozen configuration and never change here. **Changing a parameter** happens in one of two "
         "clearly separate places: the live comparison at the bottom (two engine runs, the Reference and one modified setting) or the "
         "Explore page. Either one shows how this model's equations respond. Neither shows that the same change would have the same "
         "effect in biology.")
EFFECT_CAPTION = ("*Raising / lowering* describes the direct effect on the model's equations (from the parameter guide, read from the sign "
                  "of the term). It is a statement about this model, not a biological effect, and the overall simulated outcome can "
                  "differ because other variables respond too.")


def sym(name: str) -> str:
    return "$\\varepsilon(t)$" if name == I.INPUT else MT.inline(name)


def _label(name: str) -> str:
    return f"{AR.BY_NUMBER[AR.MECH_OF_VARIABLE[name]].number} \u00b7 {AR.plain_label(name)}" + ("" if name in AR.STATE_NAMES else " (computed)")


def _to_explore(param: str, value: float) -> None:
    st.session_state[EXP.HANDOFF_KEY] = {"param": param, "value": float(value)}


# ------------------------------------------------------------------------------------------------ parts of the card
def _header(c: dict) -> None:
    T.subsection(AR.label_with_symbol(c["name"]))
    badge = "on" if c["kind"] == "state" else "obs"
    st.markdown(f'<span class="na-badge {badge}">{c["kind_label"]}</span>', unsafe_allow_html=True)
    rows = [{"Belongs to": f"[{c['mechanism']} \u00b7 {c['mechanism_title']}](#mech-{c['mechanism']})",
             "Reference value": f"${MS.X.number_tex(c['reference_value'])}$", "Scale": c["unit"]}]
    T.table(pd.DataFrame(rows))
    T.caption("Reference value = value at the no-input Reference baseline. All quantities are dimensionless and normalized; no physical "
              "units are implied.")
    if c["meaning"]:
        T.md(f"**In the model.** {c['meaning']}")


def _definition(c: dict) -> None:
    T.md("**Definition**")
    if c["kind"] == "state":
        T.md(f"Equation {c['equation_id']}, rate of change of {c['symbol']}:\n\n$${MT.full_equation(c['equation_id'])}$$")
        rows = []
        for t in c["term_rows"]:
            if not t["active"]:
                st_ = f"disabled in the Reference ({MT.inline(t['switch'])} $= 0$)"
            elif t["disabled_sources"]:
                st_ = "enabled; its dependence on " + ", ".join(sym(s) for s, _ in t["disabled_sources"]) + " is disabled"
            else:
                st_ = "enabled"
            rows.append({"Term": t["title"], "Contribution": f"${t['latex']}$", "In the Reference": st_})
        T.table(pd.DataFrame(rows))
    else:
        T.md(f"$${MT.full_relation(c['name'])}$$")
        inp = c["inputs"]
        parts = []
        for k, title in (("states", "state variables"), ("computed", "other computed quantities"), ("input", "the protocol input"),
                         ("parameters", "parameters"), ("constants", "constants set by the Reference calibration")):
            if inp[k]:
                parts.append(f"{title}: " + ", ".join(sym(s) if s != "eps" else "$\\varepsilon(t)$" for s in inp[k]))
        T.md("It is computed from " + "; ".join(parts) + ". It has no state of its own: it is recomputed whenever the equations are evaluated.")


def _dependencies(c: dict) -> None:
    T.md("**Dependencies in the equations**")
    if c["kind"] == "state":
        for title, side, other in (("Depends on", "incoming", "source"), ("Is used by", "outgoing", "destination")):
            ls = [I.link(L["source"], L["destination"]) for L in c[side]]
            if side == "incoming":
                ls += [L for L in I.input_rows() if L.destination == c["name"]]
            if not ls:
                T.md(f"*{title}:* none.")
                continue
            T.md(f"*{title}* ({len(ls)}): " + "; ".join(f"{IS.dep(L)} \u2014 {IS.status_text(L)}" for L in ls) + ".")
        links = [f"{L['source']}>{L['destination']}" for L in c["incoming"] + c["outgoing"]] + \
                [f"{L.source}>{L.destination}" for L in I.input_rows() if L.destination == c["name"]]
        if links:
            wk = f"sec_d_link_{c['name']}"
            st.pills("Show one of these dependences in the diagram (Section A)", links, key=wk, default=None,
                     format_func=lambda k: IS.dep(I.link(*k.split(">"))), on_change=MS._open_link, args=(wk,))
    else:
        reads = c["read_by_terms"]
        rel = c["read_by_relations"]
        T.md("*Is read by:* " + ("; ".join(f"{r['equation']} \u00b7 {r['title']} (equation of {sym(r['destination'])})" for r in reads) or "no equation term directly")
             + (("; and the relations of " + ", ".join(sym(x) for x in rel)) if rel else "") + ".")
        through = [L for L in I.links() if c["name"] in L.mediators]
        if through:
            T.md(f"*Dependences that run through it* ({len(through)}): " + ", ".join(IS.dep(L) for L in through) + ".")
        T.caption(AR.MEDIATION_NOTE)
    st.markdown("[Section A \u2191](#section-a) \u00b7 [Section C: interactions](#section-c) \u00b7 "
                f"[Section B: {c['mechanism_title']}](#mech-{c['mechanism']})")


def _parameters(c: dict) -> None:
    rows = c["parameter_rows"]
    T.md("**Parameters written in this mathematics**")
    if not rows:
        T.md("None: this quantity contains no adjustable or fixed parameter directly.")
        return
    T.md("Values are the frozen Reference configuration. Model parameter values are exploratory placeholders, not measurements.")
    table = []
    for r in rows:
        ex = r["explore"]
        table.append({"Parameter": f"{r['name']} {r['symbol']}",
                      "Reference": "not set: it takes the value of " + MT.inline("K_A2A") if r["reference"] is None else f"${r['reference']:g}$ {r['unit']}",
                      "Raising it (in the equations)": r["increase"] or "\u2014", "Lowering it (in the equations)": r["decrease"] or "\u2014",
                      "Explore": ("slider" if ex["adjustable"] else "fixed") + ("" if ex["adjustable"] else (" (switch at $0$)" if r["param"] in AR.SWITCH_PARAMETERS else ""))})
    T.table(pd.DataFrame(table))
    T.caption(EFFECT_CAPTION)
    adjustable = [r for r in rows if r["slider"]]
    if not adjustable:
        T.caption("None of these parameters has an Explore slider: they stay at their Reference values everywhere in the app.")
        return
    with st.container(border=True):
        T.md("**Try a value in Explore** (a separate page; the Reference is not changed)")
        c1, c2 = st.columns([2, 3])
        names = {r["param"]: r["name"] for r in adjustable}          # plain names: a dropdown cannot typeset math
        p = c1.selectbox("Parameter", list(names), key=f"sec_d_param_{c['name']}", format_func=names.get)
        T.caption(f"Selected: {PG.display(p)}")
        spec = EXP.slider_spec(p)
        vk = f"sec_d_value_{c['name']}_{p}"
        if st.session_state.get(vk) not in spec["options"]:
            st.session_state[vk] = spec["reference"]
        v = c2.select_slider("Value to try", options=spec["options"], key=vk, format_func=lambda x: f"{x:.4g}")
        note = ("This is a model parameter, so Explore will switch to a **hypothetical altered condition** and show it next to the "
                "Reference." if spec["needs_altered"] else "This is a protocol input (the stimulation schedule); Explore applies it to the "
                "stimulation for both the Reference and any altered condition.")
        T.caption(note + " Nothing is simulated until you press **Run simulation** there. A result describes this model's response, not a "
                  "biological effect.")
        if v == spec["reference"]:
            T.caption("This is the Reference value. Move the slider to a different value to open Explore with it.")
        elif st.button("Open Explore with this value", key=f"sec_d_go_{c['name']}", type="primary", on_click=_to_explore, args=(p, v)):
            st.switch_page("views/explore.py")


def _evidence(c: dict) -> None:
    T.md("**Evidence and uncertainty**")
    rows = c["evidence"]
    T.md(f"{AR.LEVEL_LABEL['established']}: **none**. "
         + (f"Registry entries about this quantity's equation or parameters: {len(rows)} ("
            + "; ".join(f"{r['id']} {s.level_label.lower()}" for r, s in zip(rows, c["standings"])) + ")."
            if rows else "No evidence-registry entry is attached to this quantity's equation or parameters: it is a purely mathematical element.")
         + " Every citation is recalled and unverified, and every parameter value is exploratory.")
    if rows:
        with st.expander("Registry entries in full"):
            for r, s in zip(rows, c["standings"]):
                T.md(f"**{r['id']}** \u2014 {MS.X.plain_registry_text(r['claim'])}.  \n*{s.label}.*")
                if r["what_it_cannot_justify"]:
                    T.md(f"Cannot justify: {MS.X.plain_registry_text(r['what_it_cannot_justify'])}.")


def _limitations(c: dict) -> None:
    T.md("**Limitations**")
    lim = [s.replace("(see the switches below)", "(see [Section B: switches](#mech-9))") for s in c["limitations"]]   # 'below' is Section B's layout
    T.md("\n".join(f"- {s}" for s in lim) + "\n" + "\n".join(f"- *Cannot be concluded:* {s[0].lower() + s[1:]}" for s in c["cannot_conclude"]))
    T.caption(f"From Section B, mechanism {c['mechanism']} ({c['mechanism_title']}).")


def _reference_trajectory(c: dict) -> None:
    T.md(f"**Reference trajectory** (protocol {REFERENCE_PROTOCOL}, frozen defaults)")
    if not c["plottable"]:
        T.caption("This computed quantity is not exported over time by the engine bridge, so it has no trajectory here. Its value at the "
                  "Reference baseline is shown above; the quantities it is computed from can be plotted.")
        return
    ref = run_cached(eb.RunRequest.from_named(REFERENCE_PROTOCOL))
    if not ref.ok:
        T.error("The Reference run failed: " + "; ".join(ref.errors))
        return
    fig, issues = group_figure(ref, [c["name"]], reference=None, height_per=230,
                               title=f"Reference ({REFERENCE_PROTOCOL}): {AR.plain_label(c['name'])}")
    for m in issues:
        T.warning(m)
    st.plotly_chart(fig, width="stretch", theme=None, key=f"sec_d_ref_{c['name']}")
    T.caption("One engine run of the frozen Reference. Amber bands are the stimulation pulses. The curve is the model's output, not a measurement.")


def _comparison(c: dict) -> None:
    T.subsection("Reference vs modified comparison")
    T.md("The live comparison runs the engine twice on the same documented protocol: the **Reference** with every frozen default, and a "
         "**modified setting** in which only the selected controls of one module are scaled. It is the same comparison as on the Model "
         "Modules page (one shared implementation).")
    keys = EXP.comparable_modules()
    default = EXP.default_module(c["name"])
    kk = f"sec_d_module_{c['name']}"
    if kk not in st.session_state:
        st.session_state[kk] = default
    mk = st.selectbox("Module whose controls are scaled", keys, key=kk,
                      format_func=lambda k: k + (" (this quantity's own mechanism)" if k == default else ""))
    MC.render(MOD.BY_KEY[mk], prefix=f"arch_cmp_{c['name']}_")


# ------------------------------------------------------------------------------------------------ section
def render_section() -> None:
    st.markdown('<div id="section-d"></div>', unsafe_allow_html=True)
    T.section("D \u00b7 Explore a mechanism")
    T.md(INTRO)
    opts = EXP.options()
    names = [n for n, _ in opts]
    if st.session_state.get(KEY) not in names:
        st.session_state[KEY] = "Nu"
    name = st.selectbox("Quantity", names, key=KEY, format_func=_label)
    c = EXP.card(name)
    with st.container(border=True):
        _header(c)
        _definition(c)
        _dependencies(c)
        _parameters(c)
        _evidence(c)
        _limitations(c)
        _reference_trajectory(c)
    _comparison(c)

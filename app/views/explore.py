"""Explore Mode (Stage 4 Task 2).

Every control writes to a protocol input or a model parameter of a run request; nothing here changes labels or graphics
only. Model parameters are adjustable only in a hypothetical altered condition; in Reference mode they are shown at their
frozen defaults and disabled. Simulation happens in the engine bridge; this page only collects inputs and displays results.
"""
import json

import numpy as np
import pandas as pd
import streamlit as st

from app.core import controls as C
from app.core import engine_bridge as eb
from app.core import param_guide as PG
from app.core import playback as PB
from app.core import wording as W
from app.core import mathtext as MT
from app.ui import param_ui as PU
from app.ui import theme as T
from app.ui.plots import timeseries
from app.ui.circuit_view import circuit_view
from app.ui.state import circuit_payload_cached, run_cached

SS = st.session_state
MODULES = dict(C.GROUP_VARIABLES)
MODULES["Stress & repair reserve"] = ("S", "R")


# ------------------------------------------------------------------------------ state helpers (callbacks)
def _key(p: str) -> str:
    return f"ctl_{p}"


def _load_protocol():
    key = SS["ex_proto"]
    if key != "custom":
        for k, v in eb.protocol_by_key(key).values.items():
            SS[_key(k)] = float(v)


def _reset_model():
    for c in C.CONTROLS:
        if c.kind == "model":
            SS[_key(c.param)] = c.default
    SS["ctl_M"] = 0.0


def _apply_preset(preset: str):
    _reset_model()
    for k, v in C.preset_values(preset).items():
        SS[_key(k)] = v


def _init():
    if SS.get("ex_init"):
        return
    SS["ex_proto"] = "A-secondary"
    SS["ex_altered"] = False
    _load_protocol()
    _reset_model()
    SS["pb_i"], SS["pb_playing"] = None, False
    SS["ex_init"] = True


#: Keyed widgets whose values Explore must keep. Streamlit deletes a keyed widget's value from session state in any run where
#: the page that owns it is not rendered (e.g. while the user is on another page), so after coming back every slider would
#: start from its first option. A plain-dict shadow copy (`ex_saved`) is not a widget key, so it survives, and `_restore`
#: puts the values back before the widgets are created. Only values are copied; defaults and protocols are untouched.
_PERSISTED = ("ex_proto", "ctl_M", "ex_show_circuit", "ex_module", "pb_i") + tuple(_key(c.param) for c in C.CONTROLS)
def _restore():
    saved = SS.get("ex_saved", {})
    for k in _PERSISTED:
        if k not in SS and k in saved:
            SS[k] = saved[k]
def _save():
    saved = SS.setdefault("ex_saved", {})
    for k in _PERSISTED:
        if k in SS:
            saved[k] = SS[k]
def _play():
    SS["pb_playing"] = True
    SS["pb_i"] = PB.start_index(SS.get("pb_i") or 0, SS.get("pb_n", 1))


def _pause():
    SS["pb_playing"] = False


def _reset_playback():
    SS["pb_playing"] = False
    SS["pb_i"] = 0


def _apply_handoff():
    """A one-shot request from the Model Architecture page (Section D) to show one slider at a chosen value. It only sets that
    slider (and, for a model parameter, selects the hypothetical altered condition); nothing runs until Run simulation is pressed,
    and the Reference is never changed. The request is validated against the slider's own options before it is applied."""
    h = SS.pop("ex_handoff", None)
    if not h:
        return
    from app.core import explorer as EXP
    try:
        ok = EXP.explore_handoff(h["param"], h["value"])
    except (KeyError, ValueError):
        return
    if "ex_req" not in SS:
        # first visit: pin the "last run" to the inputs as they were BEFORE the handoff, so the handed-off value is not simulated
        # until the user presses Run simulation (Explore otherwise runs its initial inputs automatically)
        pv = {c.param: SS[_key(c.param)] for c in C.CONTROLS if c.kind == "protocol"}
        mv = {c.param: SS[_key(c.param)] for c in C.CONTROLS if c.kind == "model"}
        SS["ex_req"] = C.request_from_values(pv, mv, SS.get("ctl_M", 0.0), SS.get("ex_altered", False),
                                             protocol_label=C.matching_protocol(pv))
    SS[ok["key"]] = ok["value"]
    if ok["altered"]:
        SS["ex_altered"] = True
    SS["ex_handoff_note"] = ok


_restore()  # before _init(): a returning user keeps their inputs; only a first visit loads the defaults
_init()
_apply_handoff()

def _intro() -> None:
    """Plain-language introduction to NeuroAdapt with progressive disclosure (expanders for depth).
    Variable and parameter facts come from the verified `variables` and `param_guide` sources."""
    from app.core import variables as V
    T.md("**NeuroAdapt in one minute.** It is an interactive mathematical model of a tiny reward-related brain circuit. "
         "You give the circuit a repeated, dopamine-raising nudge and watch what happens: does it settle back to normal, "
         "or get stuck in a high-stress state? Everything is computed from a fixed set of equations — it is a learning "
         "tool, not a validated model of a real brain.")
    T.md("Below is a short guided tour. When you are ready to actually run and compare the five profiles, use the "
         "**EXPERIMENT** menu (start with **Five Brain Profiles**). The sandbox further down this page is for quick "
         "single-setting *what-ifs* against the Reference.")

    with st.expander("A · What NeuroAdapt is"):
        T.md("A set of 12 linked equations describing how three kinds of brain cells talk to each other over time. "
             "You change inputs and settings; the model computes how the signals rise, fall and recover. It uses "
             "exploratory placeholder numbers, not calibrated biological measurements.")
    with st.expander("B · What the simulation represents"):
        T.md("A small **reward-circuit module**: dopamine arrives, neurons respond, astrocytes clean up the chemical "
             "messenger glutamate, and microglia (immune cells) react to stress. The model follows the *directions* and "
             "*relationships* reported in the literature, assembled into one closed loop — not a specific drug, dose or "
             "patient.")
    with st.expander("C · Why neuron–glia communication matters"):
        T.md("Neurons do not work alone. **Astrocytes** keep glutamate from building up to harmful levels, and "
             "**microglia** sense trouble and can turn inflammatory. How well these support cells cooperate with neurons "
             "affects whether a circuit recovers from repeated stress — which is exactly what this model explores.")
    with st.expander("D · Why a reward / striatal-type circuit is modeled"):
        T.md("The modeled neurons are two populations of the kind found in reward-related striatal circuits (a "
             "dopamine-sensitive **D1-type** and **D2-type**). Reward circuits are dopamine-driven and are a natural "
             "place to ask how repeated dopamine-raising input is handled. The model is a simplified stand-in, not an "
             "anatomical map of any one brain region.")
    with st.expander("E · How neurons and astrocytes interact here"):
        T.md("Cortical input and dopamine drive neuronal activity. Activity releases **glutamate**; astrocytes remove it "
             "using an uptake capacity. If removal cannot keep up, glutamate — and then accumulated **stress** — rises. "
             "A **repair reserve** works to bring stress back down. Microglia add an immune layer on top.")
    with st.expander("F · The 12 things the model tracks (state variables)"):
        T.caption("Each is a normalized/dimensionless quantity over time — a fraction, a multiple of its resting level, "
                  "or an abstract index. Plain-language meanings from the model's own variable definitions:")
        order = ["D", "N1", "N2", "W1", "W2", "G", "U", "Ca", "Nu", "Ad", "Mr", "Cy", "S", "R"]
        seen = []
        for nm in order:
            v = V.BY_NAME.get(nm)
            if v is None or nm in seen:
                continue
            seen.append(nm)
            T.md(f"- **{v.math_label}** — {v.meaning}")
        T.caption("Astrocytic calcium (Ca) is *observational*: in the frozen configuration nothing downstream reads it.")
    with st.expander("G · The 17 settings you can change (parameters)"):
        T.caption("Grouped by the process they affect. Open any parameter for its plain name, symbol, unit, range, what "
                  "raising or lowering it does, and where it enters the equations — all from the verified parameter "
                  "guide. No physical concentration units are implied.")
        for cat, guides in PG.by_category().items():
            model_gs = [g for g in guides if g.kind == "model"]
            if not model_gs:
                continue
            T.subsection(cat)
            for g in model_gs:
                with st.expander(f"{g.name}  ·  {g.sym}"):
                    PU.explanation(g.param)
        if "M" in PG.GUIDE:
            T.subsection("Other")
            with st.expander(f"{PG.GUIDE['M'].name}  ·  {PG.GUIDE['M'].sym}"):
                PU.explanation("M")
                T.caption("M_bias is an abstract circuit-bias knob, not a directly measured biological feature. It is "
                          "adjustable only in Custom Brain and on Configure & Run Experiments.")
    with st.expander("H · How to read the graphs"):
        T.md("- **X-axis:** model time in hours (not real time).\n"
             "- **Y-axis:** a normalized value or dimensionless index — not a concentration.\n"
             "- **Grey dashed line:** the Reference. **Solid line:** your altered condition.\n"
             "- A trace that rises and stays high did not recover; returning to its resting line means it recovered.\n"
             "- Compare conditions by where the solid line separates from the grey dashed line.")
    with st.expander("I · The Reference and the four disorder-inspired profiles"):
        T.md("The **Reference** is the model's fixed mathematical baseline — not a validated healthy human brain. The "
             "four **disorder-inspired** profiles (BD, MDD, Schizophrenia, ADHD) are hypothetical. They currently hold "
             "**exactly the Reference values**, because no disorder-specific number is scientifically justified yet "
             "(0 of 68 parameter/profile evidence cells reach the A/B bar; A=0 | B=0 | C=1 | D=6 | E=61). Identical "
             "outputs are expected and do **not** mean the disorders are biologically equivalent. Run and compare them "
             "from **EXPERIMENT → Five Brain Profiles**.")
    with st.expander("J · Scientific limitations"):
        T.md("- Exploratory model with placeholder values; not biologically or clinically validated, and not a "
             "diagnostic tool.\n"
             "- A **'persistent'** end state is a *mathematical* second stable state, not a clinical episode.\n"
             "- Variables are normalized/dimensionless; time is model hours; calcium is observational.\n"
             "- A signal rising or falling is a statement about this model's equations, not a demonstrated biological "
             "fact. Full detail: **Neuroscience & Model Concepts**.")


# ------------------------------------------------------------------------------ header
st.title("Explore the Model")
T.caption(f"{W.MODEL_STATUS} {W.REFERENCE}")
T.md("A plain-language introduction to NeuroAdapt, followed by a hands-on sandbox for single-setting *what-if* "
     "experiments against the Reference.")
T.info("Ready to run the five named profiles — Reference, BD-, MDD-, Schizophrenia- and ADHD-inspired? Open "
       "**EXPERIMENT → Five Brain Profiles** to select each profile, run and save it, and compare all five. This page "
       "is for learning and quick single-parameter what-ifs.")
_intro()
T.section("Hands-on sandbox")
T.md("Set the stimulation and, optionally, a hypothetical altered condition in the sidebar, press **Run simulation**, "
     "then read the summary and graphs below. To see what each group of parameters does inside the equations, open "
     "**Neuroscience & Model Concepts**.")
_note = SS.pop("ex_handoff_note", None)
if _note:
    T.info(f"Opened from **Neuroscience & Model Concepts \u00b7 Model architecture**: {PG.display(_note['param'])} is set to "
           f"${_note['value']:g}$" + (" in a hypothetical altered condition" if _note["altered"] else "") +
           ". Nothing has been simulated yet: press **Run simulation** in the sidebar. The Reference is unchanged and is shown "
           "alongside for comparison.")

# ------------------------------------------------------------------------------ sidebar: inputs
with st.sidebar:
    T.section("1 · Condition")
    altered = st.radio("Condition", ["Reference (frozen defaults)", "Hypothetical altered condition"],
                       index=1 if SS["ex_altered"] else 0, label_visibility="collapsed") != "Reference (frozen defaults)"
    SS["ex_altered"] = altered
    if altered:
        T.caption(W.M_BIAS + " Glial presets are hypothetical parameter perturbations, not established bipolar-disorder "
                   "profiles.")
        cols = st.columns(len(C.GLIAL_PRESETS))
        for col, pre in zip(cols, C.GLIAL_PRESETS):
            col.button(pre, on_click=_apply_preset, args=(pre,), help=C.preset_label(pre), width="stretch")
        T.caption("  \n".join(PG.preset_display(pre) + f" — default direction: {C.preset_label(pre).split(', default direction ')[1].strip(chr(39))}"
                              for pre in C.GLIAL_PRESETS))
        st.button("Reset model parameters to Reference", on_click=_reset_model, width="stretch")
    else:
        T.info("Reference mode: the model-parameter sliders in section 4 are intentionally disabled and show their frozen "
                "defaults. Select **Hypothetical altered condition** above to enable them and to populate the altered "
                "circuit panel.")

    T.section("2 · Protocol preset")
    st.selectbox("Start from", ["A-secondary", "A", "B", "custom"], key="ex_proto", on_change=_load_protocol,
                 format_func=lambda k: k if k == "custom" else f"{k} ({eb.protocol_by_key(k).role})")

    with st.form("explore_inputs"):
        T.section("3 · Stimulation (the experimental input)")
        T.caption("These describe the repeated dopamine-elevating stimulation and are always adjustable.")
        proto_vals = {}
        for group in ("Dopamine-related input", "Repeated input"):
            for c in (c for c in C.CONTROLS if c.group == group):
                proto_vals[c.param] = st.select_slider(PU.slider_label(c.param), options=c.options(), key=_key(c.param),
                                                       format_func=lambda v: f"{v:.4g}", help=PU.tooltip(c.param))
                PU.under_slider(c.param)
                if c.note:
                    T.note(c.note)

        T.section("4 · Model parameters (altered condition only)")
        T.caption("Grouped by the biological process each affects. Each slider shows its scientific name with the "
                   "symbol in parentheses; open a group to see what each parameter represents and what changing it does. "
                   "Adjustable only in a hypothetical altered condition.")
        M = st.select_slider(PU.slider_label("M"), options=C.M_OPTIONS, key="ctl_M",
                             disabled=not altered, format_func=lambda v: f"{v:+.2f}", help=PU.tooltip("M"))
        PU.under_slider("M")
        T.caption("Of the model's 17 adjustable parameters, 16 are the process-grouped sliders below; "
                  "[[M_bias]] (above) is an abstract circuit-bias parameter, not a directly measured biological feature, "
                  "and is shown on its own. It can also be set and saved in a Custom Brain profile.")
        # organize model controls by biological category (param_guide), keeping engine wiring unchanged
        model_vals = {}
        model_params = [c.param for c in C.CONTROLS if c.kind == "model"]
        for cat, guides in PG.by_category().items():
            items = [g.param for g in guides if g.param in model_params]
            if not items:
                continue
            with st.expander(cat, expanded=altered):
                for pm in items:
                    c = C.BY_PARAM[pm]
                    model_vals[pm] = st.select_slider(
                        PU.slider_label(pm), options=c.options(), key=_key(pm), disabled=not altered,
                        format_func=lambda v: f"{v:.4g}", help=PU.tooltip(pm))
                    PU.under_slider(pm)
                    if c.note:
                        T.note(c.note)
        submitted = st.form_submit_button("Run simulation", type="primary", width="stretch")
_save()

# ------------------------------------------------------------------------------ run
label = C.matching_protocol(proto_vals)
req = C.request_from_values(proto_vals, model_vals, M, altered, protocol_label=label)
if submitted or "ex_req" not in SS:
    SS["ex_req"] = req
    SS["pb_i"], SS["pb_playing"] = None, False
req = SS["ex_req"]
if req != C.request_from_values(proto_vals, model_vals, M, altered, protocol_label=label):
    T.info("Inputs changed. Press **Run simulation** to compute them; the results below are from the last run.")

ref = run_cached(req.reference())
alt = None if req.is_reference else run_cached(req)
if not ref.ok:
    T.error("The Reference run failed for this protocol: " + "; ".join(ref.errors))
    st.stop()
if alt is not None and not alt.ok:
    T.error("The hypothetical altered condition could not be simulated: " + "; ".join(alt.errors))
    alt = None
shown = alt or ref
for wmsg in (alt.warnings if alt else []):
    T.warning(wmsg)
if req.protocol_label == "B":
    T.info(W.PROTOCOL_B)

# ------------------------------------------------------------------------------ outcome summary
T.section("Run summary")
T.md(
    f'<span class="na-badge na-ref">Reference — grey dashed</span>'
    + (f'<span class="na-badge na-alt">{MT.condition_label(alt.record)} — solid colour</span>' if alt else ""),
    unsafe_allow_html=True)


def _fmt(v, f="{:.4g}"):
    return "censored" if v is None else f.format(v)


rows = [("End state", lambda r: r.end_class.get("label", "?")), ("Peak stress [[S_peak]]", lambda r: _fmt(r.outcomes["S_peak"])),
        ("Stress AUC", lambda r: _fmt(r.outcomes["S_AUC"])), ("Recovery time (h)", lambda r: _fmt(r.outcomes["rec_overall"], "{:.1f}")),
        ("Glutamate peak", lambda r: _fmt(r.outcomes["G_peak"]))]
T.caption("[[S_peak]] = peak accumulated stress; Stress AUC = area under the stress curve; Glutamate peak = highest extracellular "
           "glutamate (x Reference baseline). All are dimensionless model quantities.")
cols = st.columns(len(rows))
for col, (name, fn) in zip(cols, rows):
    col.metric(MT.render(name), fn(alt) if alt else fn(ref), delta=(f"Reference: {fn(ref)}" if alt else None), delta_color="off", delta_arrow="off")
p = dict(req.protocol)
T.caption(f"Protocol {req.protocol_label}: {p['n']} pulses (n) of dopamine stimulation intensity A = {p['A']:g}, each lasting "
           f"{p['tau_p']:g} h ([[tau_p]]), onsets {p['T_int']:g} h apart ([[T_int]]), then a {p['T_rec']:g} h post-stimulation recovery "
           f"period ([[T_rec]]). Recovery is censored after [[T_rec]] $- 24$ h (confirmation interval). "
           "End state = what the no-input system does from the final state.")

# ------------------------------------------------------------------------------ playback + plots
T.section("Trajectories")
t = shown.series["t"]
SS["pb_n"] = len(t)
if SS.get("pb_i") is None:
    SS["pb_i"] = len(t) - 1
c1, c2, c3, c4 = st.columns([1, 1, 1, 5])
c1.button("▶ Play" if (SS["pb_i"] or 0) < len(t) - 1 else "▶ Replay", on_click=_play, disabled=SS["pb_playing"],
          width="stretch")
c2.button("⏸ Pause", on_click=_pause, disabled=not SS["pb_playing"], width="stretch")
c3.button("⟲ Reset", on_click=_reset_playback, width="stretch")
with c4:
    T.note("Playback moves a time cursor over the already computed trajectory; pausing does not "
           "stop or alter the solver. Playback slows during pulses because they are sampled more finely.")
T.subsection("Simulation timeline")
T.caption("Move the time cursor to see the circuit and the graphs at one moment of model time.")
show_circuit = st.toggle("Show circuit schematic (driven by the same cursor)", value=True, key="ex_show_circuit")
@st.fragment(run_every=PB.TICK_S if SS["pb_playing"] else None)
def playback_view():
    n = len(t)
    if SS["pb_playing"]:
        SS["pb_i"], more = PB.advance(SS["pb_i"], n, PB.frame_step(n))
        if not more:
            SS["pb_playing"] = False
            st.rerun(scope="app")
    i = st.select_slider("Model time", options=list(range(n)), key="pb_i", format_func=lambda k: f"{t[k]:.2f} h",
                         disabled=SS["pb_playing"])
    on = bool(shown.series["eps"][i])
    T.md(f'<span class="na-badge">$t$ = {t[i]:.2f} h</span>'
                f'<span class="na-badge" style="color:{T.PULSE_TEXT if on else T.MUTED}">input pulse {"ON" if on else "off"}</span>',
                unsafe_allow_html=True)
    if show_circuit:
        circuit_view(circuit_payload_cached(req), i, SS["pb_playing"], int(PB.TICK_S * 1000), key="ex_circuit")
    T.subsection("Graphs")
    module = st.segmented_control("Variables shown (display only)", list(MODULES), default="Stress & repair reserve",
                                  key="ex_module", required=True,
                                  help="Chooses which variables are plotted below. It does not change the simulation. "
                                       "To see what a module does to the model, open Model Modules.")
    T.caption("Display only: this selector changes which variables are plotted, not the computation. The parameters of "
               "each process are the sliders in the sidebar; Model Modules shows what each group changes.")
    left, right = st.columns([3, 1])
    names = MODULES[module]
    ttl = f"{module} over time" + (" — Reference (grey dashed) vs altered (solid)" if alt else " — Reference")
    left.plotly_chart(timeseries(shown, names, reference=ref if alt else None, cursor=float(t[i]),
                                 height_per=210 if len(names) < 3 else 175, title=ttl),
                      width="stretch", key="ex_plot", theme=None)
    readout = {"variable": [], "Reference": []}
    if alt:
        readout["altered"] = []
    for nm in names + tuple(x for x in ("S", "N1", "N2") if x not in names):
        readout["variable"].append(T.label(nm))
        readout["Reference"].append(float(ref.series[nm][i]))
        if alt:
            readout["altered"].append(float(alt.series[nm][i]))
    right.subheader("State at cursor")
    with right:
        T.table(pd.DataFrame(readout), fmt="{:.4g}")
    if module == "Astrocytic calcium response":
        T.caption(C.CA_NOTE)
    if module == "Dopamine-related input":
        T.caption(C.DOPAMINE_NOTE)
    _save()  # the selector and time cursor live in this fragment, which can rerun without the rest of the page
playback_view()
# ------------------------------------------------------------------------------ parameter status + record
T.section("Parameters and reproducibility")
with st.expander("Fixed model parameters vs adjustable inputs"):
    ov = dict(req.overrides) | ({"M": req.M} if req.M else {})
    df = pd.DataFrame(C.fixed_parameters(ov))
    df["changed"] = df["value in this run"] != df["Reference value"]
    only = st.toggle("Show only adjustable / changed parameters", value=True)
    if only:
        df = df[(df["status"] != "fixed (frozen default)") | df["changed"]]
    df = df.assign(symbol=df["symbol"].map(MT.inline), unit=df["unit"].map(MT.unit))  # typeset symbols and units
    T.table(df, max_height="28rem")
    T.caption("Protocol inputs ($n$, $A$, [[T_int]], [[tau_p]], [[T_rec]]) are experimental inputs and are always adjustable. "
               "Fixed parameters, calibration anchors, derived constants and the contested switches ([[rho_A]], [[psi2]]) are "
               "never changed by the app.")
with st.expander("What does each setting mean? (plain-language guide)"):
    T.caption("Every adjustable setting, with its symbol, unit, range, what it represents, the effect of changing it, the "
               "model equation it enters, and its evidence status. Full details are also in Tutorial & Guide.")
    gcur = dict(req.overrides) | ({"M": req.M} if req.M else {})
    for cat, guides in PG.by_category().items():
        shown_here = [g for g in guides if g.param in PG.GUIDE]
        if not shown_here:
            continue
        T.subsection(cat)
        for g in shown_here:
            with st.container(border=True):
                PU.explanation(g.param, current=gcur.get(g.param, g.default))
with st.expander("Advanced information (reproducibility record, JSON)"):
    T.code_block(json.dumps({"reference": ref.record, "altered": alt.record if alt else None}, indent=2))

"""Saved Experiments & Comparison: experimental profiles, experiment runs and the saved-experiment store.

Profiles (`app.core.profiles`): select a profile, adjust its sliders, reset, and save only on explicit request.
Runs (`app.core.experiment_store`): each run snapshots the profile and protocol, goes through the frozen engine via
`engine_bridge.run`, and is saved as its own read-only directory under `results/experiments/`; reruns never overwrite.
"""
import pandas as pd
import streamlit as st
from app.core import controls as C
from app.core import engine_bridge as eb
from app.core import experiment_store as ES
from app.core import mathtext as MT
from app.core import profiles as PR
from app.core import wording as W
from app.ui import param_ui as PU
from app.ui import results_views as RV
from app.ui import theme as T

SS = st.session_state
COMPARE_PAGE = "views/compare_experiments.py"   # EXPERIMENT nav page that hosts the five-condition comparison


def _goto_compare() -> None:
    """Route to the Compare Experiments page. Falls back to the in-page view jump if direct
    navigation is unavailable (e.g. the file is run as a single page outside the grouped nav)."""
    try:
        st.switch_page(COMPARE_PAGE)
    except Exception:
        SS["se_view_pending"] = "compare"
        st.rerun()


NOT_PARAMETERIZED = ("The four disorder-inspired profiles have **not yet been parameterized**: every value equals the Reference "
                     "under the NAB-1 scientific baseline. Evidence-informed candidate directions are recorded with each profile but "
                     "are not applied: 0 of 68 parameter/profile evidence cells qualify for A or B (A=0 | B=0 | C=1 | D=6 | E=61). "
                     "If their outputs are identical to the Reference, that does not establish biological equivalence.")


# ------------------------------------------------------------------------------ profile access
def _options() -> dict:
    opts = {k: PR.load_primary(k).name for k in PR.PRIMARY_KEYS}
    opts[PR.CUSTOM_BRAIN_KEY] = "Custom Brain (new, starts from the Reference)"
    opts.update({f"custom:{p.key}": f"{p.name} (saved custom)" for p in PR.list_custom()})
    return opts


def _profile(sel: str) -> PR.Profile:
    if sel in PR.PRIMARY_KEYS:
        return PR.load_primary(sel)
    if sel == PR.CUSTOM_BRAIN_KEY:
        return PR.custom_brain()
    return PR.load_custom(sel.split(":", 1)[1])


def _wkey(sel: str, param: str) -> str:
    """Widget key: one set of slider states PER PROFILE, so editing one profile can never change another."""
    return f"se_w::{sel}::{param}"


def _load_into_widgets(sel: str, p: PR.Profile, force: bool = False) -> None:
    for k, v in p.values.items():
        if force or _wkey(sel, k) not in SS:
            SS[_wkey(sel, k)] = v
    if force or _wkey(sel, "M") not in SS:
        SS[_wkey(sel, "M")] = p.M_bias


_META_FIELDS = ("value_basis", "confidence", "justification", "sources", "limitations")


def _mkey(sel: str, param: str, f: str) -> str:
    return f"se_meta::{sel}::{param}::{f}"


def _working(sel: str, p: PR.Profile) -> PR.Profile:
    """The on-screen working copy: slider values plus the researcher's basis records for each changed value.
    Raises ProfileError if a record is inconsistent (e.g. an evidence-based basis without a source)."""
    vals = {k: float(SS[_wkey(sel, k)]) for k in PR.MODEL_PARAMS}
    w = p.with_values(vals, float(SS[_wkey(sel, "M")]) if p.allows_m_bias else 0.0)
    for c in w.parameter_settings:
        k = c["parameter"]
        if _mkey(sel, k, "value_basis") not in SS:
            continue
        fields = {f: SS[_mkey(sel, k, f)] for f in _META_FIELDS if _mkey(sel, k, f) in SS}
        for f in ("sources", "limitations"):
            if f in fields:
                fields[f] = [x.strip() for x in str(fields[f]).split(";") if x.strip()]
        w = w.with_setting_metadata(k, **fields)
    return w


def _working_or_error(sel: str, p: PR.Profile):
    try:
        return _working(sel, p), None
    except PR.ProfileError as e:
        return None, str(e)


def _options_for(param: str, value: float) -> list:
    opts = C.M_OPTIONS if param == "M" else C.BY_PARAM[param].options()
    return sorted(set(opts) | {float(value)})      # a saved value is always selectable, even off the slider grid


# ------------------------------------------------------------------------------ actions (callbacks run before the rerun)
def _reset(sel: str) -> None:
    _load_into_widgets(sel, _profile(sel), force=True)
    for k in [k for k in SS if str(k).startswith(f"se_meta::{sel}::")]:
        del SS[k]
    SS["se_msg"] = ("info", "Sliders reset to the saved values of this profile.")


def _save_primary(sel: str) -> None:
    try:
        PR.save_primary(_working(sel, _profile(sel)), confirm_overwrite=bool(SS.get(f"se_confirm::{sel}")))
        SS[f"se_confirm::{sel}"] = False
        SS["se_msg"] = ("success", "Saved preset updated. The previous version was kept in `profiles/primary/history/`.")
    except PR.ProfileError as e:
        SS["se_msg"] = ("error", str(e))


def _save_custom(sel: str) -> None:
    name = (SS.get("se_custom_name") or "").strip()
    try:
        new = PR.save_custom(_working(sel, _profile(sel)), name)
        SS["se_profile"] = f"custom:{new.key}"
        SS["se_custom_name"] = ""
        SS["se_msg"] = ("success", f"Saved as custom profile “{new.name}”.")
    except PR.ProfileError as e:
        SS["se_msg"] = ("error", str(e))


def _settings_table(p: PR.Profile) -> pd.DataFrame:
    return pd.DataFrame([{"Parameter": PU.slider_label(c["parameter"]), "Value": f"{c['value']:.4g}",
                          "Reference": f"{c['reference_value']:.4g}", "Proposed direction": c.get("proposed_direction") or "none",
                          "Value basis": c["value_basis"].replace("_", " "), "Confidence": c["confidence"],
                          "Justification": c["justification"], "Sources": "; ".join(c["sources"]) or "none"}
                         for c in p.parameter_settings])


# ------------------------------------------------------------------------------ page
VIEWS = {"runs": "Profiles & runs", "compare": "Compare all five experiments", "results": "Single experiment results",
         "explore": "Compare selected experiments"}


def _header(title: str, subtitle: str | None = None, show_not_parameterized: bool = True) -> None:
    st.title(title)
    T.caption(subtitle if subtitle is not None else f"{W.MODEL_STATUS} {W.REFERENCE}")
    if show_not_parameterized:
        T.warning(NOT_PARAMETERIZED)


def profiles_and_runs() -> None:
    T.section("1 · Profile")
    opts = _options()
    if SS.get("se_profile") not in opts:
        SS["se_profile"] = PR.REFERENCE_KEY
    sel = st.selectbox("Profile", list(opts), format_func=opts.get, key="se_profile")   # plain names: a dropdown cannot typeset math
    saved = _profile(sel)
    _load_into_widgets(sel, saved)
    msg = SS.pop("se_msg", None)
    if msg:
        getattr(T, msg[0])(msg[1])

    with st.container(border=True):
        kind = {"reference": "Reference · locked", "primary": "Primary profile · hypothetical",
                "custom": "Custom Brain · exploratory"}[saved.kind]
        T.md(f"**{saved.name}** &nbsp; <span class=\"na-badge\">{kind}</span>", unsafe_allow_html=True)
        T.md(saved.description)
        T.md(f"**Evidence status.** {saved.evidence_status}")
        if saved.kind == "primary":
            T.md(f"**Parameterization:** {saved.parameterization_status}. {saved.status_note}")
        if saved.parameter_settings:
            T.md("**Applied parameter values (saved)**")
            T.table(_settings_table(saved))
        if saved.candidate_directions:
            T.md("**Evidence-informed candidate directions (recorded, not applied)**")
            T.table(pd.DataFrame([{"Parameter": PU.slider_label(c["parameter"]), "Direction": c["direction"], "Applied": "no",
                                   "Magnitude": "not specified by any source", "Review's evidence rating": c["evidence_strength_in_review"],
                                   "Kind of evidence": c["evidence_kind"]} for c in saved.candidate_directions]))
            with st.expander("Limitations and sources of these candidate directions"):
                for c in saved.candidate_directions:
                    T.md("\n".join(f"- {x}" for x in c["limitations"]))
                    T.caption("Sources named by the review: " + "; ".join(c["sources_cited_by_review"])
                              + f". Status: {c['citation_status']}. Document: `{c['source_document']}`.")
        elif saved.kind == "primary":
            T.caption("No candidate parameter direction is supported by the supplied review for this profile.")

    T.section("2 · Stimulation protocol (locked for the primary comparison)")
    proto = eb.protocol_by_key(PR.PRIMARY_PROTOCOL)
    T.md(f"**{proto.key}** ({proto.role}): {PU.protocol_sentence(proto.values)}.")
    T.caption("All five primary experiments use exactly this stimulation. Profiles hold model parameters only; changing the protocol "
              "is reserved for separately labelled exploratory experiments.")

    T.section("3 · Model parameters")
    locked = saved.is_reference
    if locked:
        T.info("The Reference is locked: its sliders show the frozen defaults from `configs/reference.yaml` and cannot be changed. "
               "To explore other values, choose **Custom Brain** or a disorder-inspired profile.")
    for cat, params in PR.CATEGORIES:
        with st.expander(cat, expanded=not locked):
            for pm in params:
                st.select_slider(PU.slider_label(pm), options=_options_for(pm, SS[_wkey(sel, pm)]), key=_wkey(sel, pm),
                                 disabled=locked, format_func=lambda v: f"{v:.4g}", help=PU.tooltip(pm))
                PU.under_slider(pm)
                if C.BY_PARAM[pm].note:
                    T.note(C.BY_PARAM[pm].note)
            PU.group_hint(cat)
    with st.expander(PR.OTHER_CATEGORY, expanded=saved.allows_m_bias):
        st.select_slider(PU.slider_label("M"), options=_options_for("M", SS[_wkey(sel, "M")]), key=_wkey(sel, "M"),
                         disabled=not saved.allows_m_bias, format_func=lambda v: f"{v:+.2f}", help=PU.tooltip("M"))
        PU.under_slider("M")
        T.caption(("Adjustable here because this is a Custom Brain profile. " if saved.allows_m_bias else
                   "[[M_bias]] $= 0$ in all five primary profiles; it is adjustable in Custom Brain only. ")
                  + "It is an abstract circuit-bias parameter and is not associated with any psychiatric diagnosis.")

    T.section("4 · Changes")
    work, work_err = _working_or_error(sel, saved)
    if work is None:                                   # inconsistent basis record: show the problem, keep the slider values
        work = saved.with_values({k: float(SS[_wkey(sel, k)]) for k in PR.MODEL_PARAMS},
                                 float(SS[_wkey(sel, "M")]) if saved.allows_m_bias else 0.0)
    modified = work.to_dict() != saved.to_dict()
    if modified:
        T.warning("**Modified:** these slider values differ from the saved profile and are not saved.")
    else:
        T.success("Matches the saved values of this profile.")
    diff = work.changed_vs_reference()
    if diff:
        T.table(pd.DataFrame([{"Parameter": PU.slider_label(k), "Reference": f"{a:.4g}", "This profile": f"{b:.4g}"}
                              for k, (a, b) in diff.items()]))
    else:
        T.caption("No parameter differs from the Reference.")
    if work.parameter_settings and not locked:
        with st.expander("Basis of each changed value (recorded with the profile)", expanded=modified):
            T.caption("Every changed value starts as an **exploratory modeling assumption**. A literature-supported direction does not "
                      "make a numerical value evidence-based: choose *directly measured* or *literature derived* only with a stated "
                      "justification, at least one source and an assessed confidence. Sources and limitations: separate with ';'.")
            for c in work.parameter_settings:
                k = c["parameter"]
                for f in _META_FIELDS:
                    if _mkey(sel, k, f) not in SS:
                        v = c[f]
                        SS[_mkey(sel, k, f)] = "; ".join(v) if isinstance(v, (list, tuple)) else v
                T.md(f"**{PU.slider_label(k)}**: {c['reference_value']:.4g} → {c['value']:.4g} ({c['actual_direction']})"
                     + (f"; proposed direction in the profile's evidence record: {c['proposed_direction']}" if c.get("proposed_direction") else ""))
                if c.get("finding"):
                    T.caption("Related finding (from the candidate direction): " + c["finding"])
                m1, m2 = st.columns(2)
                m1.selectbox("Value basis", list(PR.VALUE_BASIS), key=_mkey(sel, k, "value_basis"),
                             format_func=lambda b: b.replace("_", " "), help="; ".join(f"{b.replace('_', ' ')}: {d}" for b, d in PR.VALUE_BASIS.items()))
                m2.selectbox("Confidence", list(PR.CONFIDENCE), key=_mkey(sel, k, "confidence"))
                st.text_input("Justification", key=_mkey(sel, k, "justification"))
                st.text_input("Sources (';'-separated)", key=_mkey(sel, k, "sources"))
                st.text_input("Limitations (';'-separated)", key=_mkey(sel, k, "limitations"))
    if work_err:
        T.error("Cannot save these values yet: " + work_err)

    c1, c2 = st.columns(2)
    c1.button("Reset to saved values", on_click=_reset, args=(sel,), disabled=locked or not modified, width="stretch")
    if saved.kind == "primary":
        with c2:
            st.checkbox("Overwrite the saved preset with these values", key=f"se_confirm::{sel}", disabled=not modified)
            st.button("Save changes to this preset", on_click=_save_primary, args=(sel,), width="stretch",
                      disabled=not (modified and SS.get(f"se_confirm::{sel}")) or bool(work_err))
    elif saved.kind == "custom" and sel != PR.CUSTOM_BRAIN_KEY:
        c2.caption("Saved custom profiles are not overwritten from here; save the modified values under a new name.")
    with st.container(border=True):
        T.md("**Save as a new Custom Brain profile**")
        T.caption("Stores the current slider values under your own name in `profiles/custom/`. A custom profile is an exploratory "
                  "configuration and must not be named after a psychiatric diagnosis.")
        n1, n2 = st.columns([3, 1])
        n1.text_input("Name", key="se_custom_name", placeholder="e.g. low uptake capacity test")
        n2.button("Save as new", on_click=_save_custom, args=(sel,), width="stretch",
                  disabled=not (SS.get("se_custom_name") or "").strip() or bool(work_err))



    # ------------------------------------------------------------------------------ 5 · run
    T.section("5 · Run an experiment")
    T.caption("A run takes a complete snapshot of the parameter values and the protocol at the moment it starts, runs the frozen "
              "engine, and saves the result as a new experiment. Changing a slider afterwards never changes a saved experiment, "
              "and running again creates another experiment instead of replacing the earlier one.")
    mode = st.radio("Protocol for this run", ["primary", "exploratory"], horizontal=True, key="se_run_mode",
                    format_func=lambda m: f"Primary protocol: {PR.PRIMARY_PROTOCOL} (locked)" if m == "primary"
                    else "Another documented protocol (exploratory experiment)")
    run_proto = PR.PRIMARY_PROTOCOL
    if mode == "exploratory":
        run_proto = st.selectbox("Exploratory protocol", [p.key for p in eb.named_protocols() if p.key != PR.PRIMARY_PROTOCOL],
                                 format_func=lambda k: f"{k} ({eb.protocol_by_key(k).role})", key="se_run_proto")
        T.caption(f"{PU.protocol_sentence(eb.protocol_by_key(run_proto).values)}.")
    group, why = ES.comparison_group(work, run_proto, modified)
    (T.success if group == "primary" else T.info)(f"This run will be saved as a **{group}** experiment: {why}.")
    r1, r2 = st.columns(2)
    run_one = r1.button("Run this profile and save", type="primary", width="stretch", disabled=bool(work_err), key="se_run_one")
    run_all = r2.button(f"Run all five primary profiles ({PR.PRIMARY_PROTOCOL})", width="stretch", key="se_run_all")
    r2.caption("Uses the SAVED values of the five primary profiles, not unsaved slider changes on this page.")
    if run_one:
        with st.spinner("Running the model and saving the experiment..."):
            e = ES.run_experiment(work, run_proto, unsaved_modifications=modified)
        SS["se_run_msg"] = (("success" if e.ok else "error"),
                            f"Saved experiment `{e.id}` ({e.meta['status']})." + ("" if e.ok else " Errors: " + "; ".join(e.meta["errors"])))
        st.rerun()
    if run_all:
        with st.spinner("Running the five primary profiles one after another..."):
            batch = ES.run_all_primary()
        SS["se_run_msg"] = ("success", f"Saved {len(batch)} primary experiments (batch `{batch[0].meta['batch_id']}`). "
                            "Opening the five-condition comparison.")
        _goto_compare()
    # the run-confirmation message is shown by the top-level dispatch (below) so it stays visible even when a Run-all
    # jumps to the comparison view.
    # ------------------------------------------------------------------------------ 6 · saved experiments
    T.section("6 · Saved experiments")
    rows, problems = ES.list_experiments()
    for pmsg in problems:
        T.warning("Could not read a saved experiment: " + pmsg)
    if not rows:
        T.caption("No experiments saved yet. They are stored in `results/experiments/` and remain after the app restarts.")
    else:
        T.caption(f"{len(rows)} saved experiment(s) in `results/experiments/`, newest first. They remain after the app restarts. "
                  "Recovery is shown as a time only when the run recovered; censored and unperturbed runs are labelled, never 0.")
        T.table(pd.DataFrame([{"Experiment": r["id"], "Profile": r["profile"], "Group": r["group"], "Protocol": r["protocol"],
                               "Started (UTC)": r["started_utc"][:19].replace("T", " "), "Status": r["status"],
                               "End state": r["end_state"], "Overall recovery": r["recovery"],
                               "Values changed vs Reference": r["changed_vs_reference"]} for r in rows]), max_height="26rem")
        if st.button("Compare all five experiments", type="primary", width="stretch", key="se_goto_compare"):
            _goto_compare()
        T.caption("Opens the five-condition comparison (Reference and the four disorder-inspired profiles) on the "
                  "**Compare Experiments** page.")
        with st.container(border=True):
            T.md("**Export**")
            ids = [r["id"] for r in rows]
            pick = st.multiselect("Experiments to export", ids, default=ids[: min(5, len(ids))], key="se_export_ids")
            if st.button("Prepare export (ZIP)", disabled=not pick, key="se_export_prepare"):
                SS["se_export_zip"] = ES.export_zip(pick)
            if SS.get("se_export_zip"):
                st.download_button("Download experiments (ZIP)", SS["se_export_zip"], file_name="neuroadapt_experiments.zip",
                                   mime="application/zip", key="se_export_dl")
                T.caption("Contains each experiment's stored files unchanged (parameter and protocol snapshot, metadata, outcomes, "
                          "all time series) and a summary CSV.")


def render_workspace() -> None:
    """Full workspace with the four-sub-view switcher, for the hidden standalone page. The visible
    EXPERIMENT pages call `render(view, ...)` instead to present one sub-view each."""
    _header("Saved Experiments & Comparison")
    if "se_view_pending" in SS:
        SS["se_view"] = SS.pop("se_view_pending")
    if SS.get("se_view") not in VIEWS:
        SS["se_view"] = "runs"
    view = st.radio("View", list(VIEWS), format_func=VIEWS.get, horizontal=True, key="se_view",
                    label_visibility="collapsed")
    _dispatch(view)


def _dispatch(view: str) -> None:
    _run_msg = SS.pop("se_run_msg", None)           # shown on whichever view is active (survives a Run-all view jump)
    if _run_msg:
        getattr(T, _run_msg[0])(_run_msg[1])
    if view == "runs":
        profiles_and_runs()
    else:
        _rows, _problems = ES.list_experiments()
        for _p in _problems:
            T.error("A saved experiment could not be read and is not listed: " + _p)
        {"results": RV.individual_view, "compare": RV.primary_comparison_view,
         "explore": RV.exploratory_comparison_view}[view](_rows)


def render(view: str, *, title: str, subtitle: str | None = None,
           show_not_parameterized: bool = True) -> None:
    """Render one sub-view of the saved-experiment workspace as its own navigation page.

    `view` is one of VIEWS ('runs', 'compare', 'results', 'explore'). Each EXPERIMENT nav page
    calls this with a fixed view, so the four sub-views become distinct, directly-linkable pages
    while sharing the one experiment store and engine. The in-page 'Run all five' jump still works
    via `se_view_pending`.
    """
    _header(title, subtitle, show_not_parameterized)
    if "se_view_pending" in SS:                     # Run-all asked to jump to the comparison: honour it on this render
        view = SS.pop("se_view_pending")
    _dispatch(view)


if __name__ == "__main__":   # hidden standalone page: show the full workspace
    render_workspace()

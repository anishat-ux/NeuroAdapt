"""EXPERIMENT nav page: Compare Experiments.

Hosts both the five-condition comparison (Reference + the four disorder-inspired profiles) and the
free-form subset comparison, as two sub-views of the shared saved-experiment workspace. Comparisons
are built from saved records only; current slider values are never substituted and nothing is re-run.
"""
import streamlit as st

from app.views import saved_experiments as SE
from app.ui import theme as T

SE._header(
    "Compare Experiments",
    "Overlay saved experiments on the same graphs and compare their metrics. Choose the five-condition "
    "comparison, or select any subset of saved experiments.",
    show_not_parameterized=True,
)
# consume a pending "Run all five" jump BEFORE the radio is created, so arriving here lands on the five-condition view
if SE.SS.pop("se_view_pending", None) == "compare":
    st.session_state["cmp_mode"] = "Compare all five experiments"
# show (and clear) the run confirmation set by "Run all five" / "Run this profile and save" before navigating here
_run_msg = SE.SS.pop("se_run_msg", None)
if _run_msg:
    getattr(T, _run_msg[0])(_run_msg[1])
mode = st.radio(
    "Comparison",
    ["Compare all five experiments", "Compare selected experiments"],
    horizontal=True, label_visibility="collapsed", key="cmp_mode",
)
_rows, _problems = SE.ES.list_experiments()
for _p in _problems:
    T.error("A saved experiment could not be read and is not listed: " + _p)
if mode == "Compare all five experiments":
    SE.RV.primary_comparison_view(_rows)
else:
    SE.RV.exploratory_comparison_view(_rows)

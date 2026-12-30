"""LEARN & UNDERSTAND nav page: Neuroscience & Model Concepts.

Consolidates the former "Model Modules", "Model Architecture" and "About the Model" pages into one
educational reference, organised as tabs. No model code, equation, value or output is created here;
each tab calls the existing, verified render helpers. The underlying Python model modules and engine
are unchanged — only the user-facing navigation was consolidated.
"""
import streamlit as st

from app.ui import theme as T
from app.views import modules as MOD
from app.views import architecture as ARCH
from app.views import model_notes as NOTES

st.title("Neuroscience & Model Concepts")
T.caption("The biology and mathematics behind NeuroAdapt: what each module does, how the equations are wired, and what "
          "the model does and does not claim. Everything here is explanatory; you run experiments from the EXPERIMENT menu.")

tab_modules, tab_arch, tab_about = st.tabs(
    ["Modules (mechanisms)", "Model architecture", "Claims & limitations"]
)
with tab_modules:
    MOD.render(as_page=False)
with tab_arch:
    ARCH.render(as_page=False)
with tab_about:
    NOTES.render(as_page=False)

"""NeuroAdapt interactive application: entry point.

    cd neuroadapt && .venv/bin/streamlit run app/streamlit_app.py

Navigation only; each page lives in `app/views/`. The engine in `src/neuroadapt_model/` is the single source of truth.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # .../neuroadapt, so `import app.*` works under `streamlit run`
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from app.ui.theme import apply_css  # noqa: E402

st.set_page_config(page_title="NeuroAdapt (exploratory model)", layout="wide")
apply_css()

VIEWS = Path(__file__).parent / "views"
pages = [
    st.Page(VIEWS / "home.py", title="Overview & engine check", default=True),
    st.Page(VIEWS / "explore.py", title="Explore Mode"),
    st.Page(VIEWS / "visualize.py", title="Scientific visualizations"),
    st.Page(VIEWS / "experiment.py", title="Experiment Mode"),
    st.Page(VIEWS / "model_notes.py", title="Model status & limitations"),
]
st.navigation(pages).run()

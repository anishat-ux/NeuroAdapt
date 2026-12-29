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

from app.ui.theme import apply_css, init_theme, theme_toggle  # noqa: E402

st.set_page_config(page_title="NeuroAdapt (exploratory model)", layout="wide")
init_theme()   # session-state theme (default Dark; ?theme=light opens in Light)
apply_css()    # the single stylesheet for the active mode

VIEWS = Path(__file__).parent / "views"
pages = [
    st.Page(VIEWS / "home.py", title="Home", default=True),
    st.Page(VIEWS / "tutorial.py", title="Tutorial & Guide"),
    st.Page(VIEWS / "explore.py", title="Explore the Model"),
    st.Page(VIEWS / "modules.py", title="Model Modules"),
    st.Page(VIEWS / "architecture.py", title="Model Architecture"),
    st.Page(VIEWS / "experiment.py", title="Experiments"),
    st.Page(VIEWS / "visualize.py", title="Results & Visualizations"),
    st.Page(VIEWS / "saved_experiments.py", title="Saved Experiments & Comparison"),
    st.Page(VIEWS / "model_notes.py", title="About the Model"),
]
nav = st.navigation(pages)
with st.sidebar:
    theme_toggle()  # same place on every page, directly under the page list
nav.run()

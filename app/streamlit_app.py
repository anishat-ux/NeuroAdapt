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

# Two grouped navigation menus (Streamlit >= 1.36 supports a {section: [pages]} mapping; position="top"
# renders them as top dropdowns). EXPERIMENT is the practical workflow; LEARN & UNDERSTAND is educational.
pages = {
    "Experiment": [
        st.Page(VIEWS / "home.py", title="Experiment Dashboard", default=True),
        st.Page(VIEWS / "experiment.py", title="Configure & Run Experiments"),
        st.Page(VIEWS / "five_brain_profiles.py", title="Five Brain Profiles"),
        st.Page(VIEWS / "saved_results.py", title="Saved Results"),
        st.Page(VIEWS / "compare_experiments.py", title="Compare Experiments"),
        # Hidden: the shared workspace the three EXPERIMENT pages render via `saved_experiments.render`.
        # Excluded from the menu but kept switch_page-reachable (internal links, the Run-all jump, tests).
        st.Page(VIEWS / "saved_experiments.py", title="Saved experiment workspace", visibility="hidden"),
    ],
    "Learn & Understand": [
        st.Page(VIEWS / "explore.py", title="Explore the Model"),
        st.Page(VIEWS / "tutorial.py", title="Tutorial"),
        st.Page(VIEWS / "user_guide.py", title="User Guide"),
        st.Page(VIEWS / "concepts.py", title="Neuroscience & Model Concepts"),
        # Hidden: these three now render as TABS inside "Neuroscience & Model Concepts" (and
        # Results & Visualizations is reachable from Saved Results). They stay out of the menu but
        # remain switch_page-reachable for internal links and the existing scientific tests.
        st.Page(VIEWS / "modules.py", title="Model Modules (section)", visibility="hidden"),
        st.Page(VIEWS / "architecture.py", title="Model Architecture (section)", visibility="hidden"),
        st.Page(VIEWS / "model_notes.py", title="About the Model (section)", visibility="hidden"),
        st.Page(VIEWS / "visualize.py", title="Results & Visualizations", visibility="hidden"),
    ],
}
nav = st.navigation(pages, position="top")
with st.sidebar:
    theme_toggle()  # same place on every page
nav.run()

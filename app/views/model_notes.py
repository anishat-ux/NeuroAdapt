"""Scientific status and limitations (fixed text from app/core/wording.py)."""
import streamlit as st

from app.core import engine_bridge as eb
from app.core import wording as W
from app.ui import param_ui as PU
from app.ui import theme as T

st.title("About the Model")
st.caption("What NeuroAdapt does and does not claim, how its results should be read, and the documented stimulation protocols.")
for head, text in (("Model status", W.MODEL_STATUS), ("Reference condition", W.REFERENCE),
                   ("Hypothetical circuit-bias parameter (M_bias)", W.M_BIAS), ("Dopamine", W.DOPAMINE), ("Sensitivity analysis", W.SENSITIVITY),
                   ("Animation", W.ANIMATION)):
    T.section(head)
    st.write(text)
T.section("Protocol hierarchy")
st.caption("Experiment_A_secondary is shown as 'A-secondary'. The protocol values are frozen.")
st.markdown("\n".join(f"- **{p.key}** ({p.role}): {PU.protocol_sentence(p.values)}. {p.note}" for p in eb.named_protocols()))
st.caption("Equations and default parameters are frozen. All 27 evidence-registry entries are `recalled_unverified`.")

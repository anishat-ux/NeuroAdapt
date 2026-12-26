"""Scientific status and limitations (fixed text from app/core/wording.py)."""
import streamlit as st

from app.core import engine_bridge as eb
from app.core import wording as W

st.title("Model status & limitations")
for head, text in (("Model status", W.MODEL_STATUS), ("Reference condition", W.REFERENCE),
                   ("M_bias", W.M_BIAS), ("Dopamine", W.DOPAMINE), ("Sensitivity analysis", W.SENSITIVITY),
                   ("Animation", W.ANIMATION)):
    st.subheader(head)
    st.write(text)
st.subheader("Protocol hierarchy")
for p in eb.named_protocols():
    st.markdown(f"- **{p.key}** ({p.role}): {p.values}. {p.note}")
st.caption("Equations and default parameters are frozen. All 27 evidence-registry entries are `recalled_unverified`.")

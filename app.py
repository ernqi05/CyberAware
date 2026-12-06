"""CyberAware — Streamlit host for the approved monochrome interface."""
from pathlib import Path
import re
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="CyberAware", page_icon="◈", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
.stApp{background:#0b0b0b;color:#f4f4f4}header[data-testid="stHeader"]{display:none}.block-container{padding:0!important;max-width:none!important}div[data-testid="stVerticalBlock"]{gap:0!important}iframe{display:block;border:0!important;width:100%!important}#MainMenu,footer[data-testid="stFooter"]{visibility:hidden} .stAppDeployButton{display:none}
</style>""", unsafe_allow_html=True)

from inference import explain, Q

ui = components.declare_component("cyberaware_monochrome", path=str(ROOT / "frontend"))
if "ca_packet" not in st.session_state:
    st.session_state.ca_packet = None
if "ca_seen" not in st.session_state:
    st.session_state.ca_seen = None

# Only return a result to the current session. Do not cache inputs or predictions.
# The frontend acknowledges receipt and replaces the component input with an ID-only message.
event = ui(result=st.session_state.ca_packet, key="cyberaware", default=None)
if isinstance(event, dict):
    action, ident = event.get("action"), event.get("id")
    if isinstance(ident, str) and re.fullmatch(r"[a-zA-Z0-9-]{1,80}", ident):
        if action == "predict" and ident != st.session_state.ca_seen:
            st.session_state.ca_seen = ident
            try:
                raw = event.get("responses")
                if not isinstance(raw, dict) or set(raw) != set(Q):
                    raise ValueError("Incomplete response payload")
                if any(v is not None and not isinstance(v, str) for v in raw.values()):
                    raise ValueError("Invalid response type")
                result = explain(raw)
                if result.get("model_score") is None:
                    raise ValueError("No usable answers")
                # No binary label or threshold verdict displayed to the user.
                result = {k: result[k] for k in ("model_score", "missing_count", "attributions_log_odds")}
                st.session_state.ca_packet = {"id": ident, "result": result}
            except Exception:
                # Never echo the submitted data or exception details to the browser.
                st.session_state.ca_packet = {"id": ident, "error": True}
            st.rerun()
        elif action in {"ack", "clear"} and st.session_state.ca_packet is not None:
            if action == "clear" or st.session_state.ca_packet.get("id") == ident:
                st.session_state.ca_packet = None
                st.rerun()

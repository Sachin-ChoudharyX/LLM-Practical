import streamlit as st
from pathlib import Path
from uuid import uuid4
from modules.module1 import render_module1
from modules.module2 import render_module2
from modules.module3 import render_module3
from modules.module4 import render_module4
from modules.module5 import render_module5

# CONFIGURATION
st.set_page_config(
    page_title="AI Learning Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

# LOAD CSS
css_path = BASE_DIR / "style.css"
if css_path.exists():
    with open(css_path, encoding="utf-8") as file:
        st.markdown(f"<style>{file.read()}</style>",unsafe_allow_html=True)

# SESSION STATE
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid4())

defaults = {
    "module": "PDF Assistant",
    "module1_thread_id": st.session_state.session_id,
    "module1_messages": [],

    "module2_thread_id": st.session_state.session_id,
    "pdf_messages": [],
    "pdf_uploaded": False,
    "pdf_filename": None,
    "history_loaded": False,
    "pdf_retrieved_documents": [],

    "module3_thread_id": st.session_state.session_id,
    "module3_messages": [],

    "module4_thread_id": None,
    "module4_messages": [],
    "module4_pending_answer": None,
    "module4_status": None,
    "module4_category": None,
    "module4_revision_count": 0,
    
    "module5_result": None,
    "module5_agents": [],
    "module5_task": "",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# SIDEBAR
with st.sidebar:
    st.markdown("""
        <div style="padding:15px 5px 25px 5px;">
            <h2 style="color:white !important;">
                🎓 AI Learning
            </h2>
            <p style="color:#9caec8;">
                Your intelligent learning companion
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### WORKSPACE")
    modules = [
        "General Learning",
        "PDF Assistant",
        "AI Agent",
        "Human-in-the-Loop",
        "Multi-Agent Coding"
    ]
    selected_module = st.radio(
        "Navigation",
        modules,
        label_visibility="collapsed",
        index=modules.index(st.session_state.module)
    )
    st.session_state.module = selected_module
    st.divider()
    st.caption("AI Learning Assistant v1.0")

# HEADER
st.markdown("""
    <h1 style="margin-bottom:5px;">
        AI Learning Assistant
    </h1>
    <p style="color:#64748b; font-size:16px;">
        Learn, explore and understand concepts with AI.
    </p>
""", unsafe_allow_html=True)

st.divider()

# MODULE NAVIGATION
if selected_module == "General Learning":
    render_module1()
elif selected_module == "PDF Assistant":
    render_module2()
elif selected_module == "AI Agent":
    render_module3()
elif selected_module == "Human-in-the-Loop":
    render_module4()
elif selected_module == "Multi-Agent Coding":
    render_module5()
import streamlit as st
from config import (MODULE4_START_URL,MODULE4_REVIEW_URL,MODULE4_HISTORY_URL)
from common import api_request

def init_module4():
    defaults = {
        "module4_thread_id": None,
        "module4_messages": [],
        "module4_pending_answer": None,
        "module4_status": None,
        "module4_category": None,
        "module4_revision_count": 0,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def load_chat(thread_id):
    data = api_request(
        "GET",
        f"{MODULE4_HISTORY_URL}/{thread_id}",
        timeout=20
    )
    if data is None:
        return False
    st.session_state.module4_thread_id = data["thread_id"]
    st.session_state.module4_messages = data["messages"]
    st.session_state.module4_pending_answer = data["pending_answer"]
    st.session_state.module4_status = data["status"]
    st.session_state.module4_category = data["category"]
    st.session_state.module4_revision_count = data["revision_count"]
    return True

def new_chat():
    st.session_state.module4_thread_id = None
    st.session_state.module4_messages = []
    st.session_state.module4_pending_answer = None
    st.session_state.module4_status = None
    st.session_state.module4_category = None
    st.session_state.module4_revision_count = 0

def render_history():
    with st.sidebar:
        st.divider()
        st.markdown("### 💬 Conversation History")
        if st.button("➕ New Conversation",use_container_width=True,key="module4_new_chat"):
            new_chat()
            st.rerun()
            
        data = api_request(
            "GET",
            MODULE4_HISTORY_URL,
            timeout=20
        )
        if data is None:
            return

        chats = data.get("history", [])
        if not chats:
            st.caption("No previous conversations.")
            return
        
        for chat in chats:
            title = chat.get("title") or "New Conversation"
            if chat.get("status") == "waiting_for_approval":
                title = "⏳ " + title
            if st.button(title[:35],key=f"module4_chat_{chat['thread_id']}",use_container_width=True):
                if load_chat(chat["thread_id"]):
                    st.rerun()

def display_messages():
    for message in st.session_state.module4_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def review_answer():
    pending = st.session_state.module4_pending_answer
    if not pending:
        return
    st.divider()
    st.markdown("### 📋 Answer Review")
    with st.chat_message("assistant"):
        st.markdown(pending)
    st.warning("Your approval is required before this answer is completed.")
    feedback = st.text_area(
        "💬 What should be improved?",
        placeholder="Explain what needs to be corrected...",
        key=f"module4_feedback_{st.session_state.module4_thread_id}"
    )
    col1, col2 = st.columns(2)
    approve = col1.button("✅ Approve Answer",type="primary",use_container_width=True)
    reject = col2.button("🔄 Reject & Revise",use_container_width=True)
    if approve or reject:
        if reject and not feedback.strip():
            st.warning("Please provide feedback.")
            return
        with st.spinner("Processing your review..."):
            data = api_request(
                "POST",
                MODULE4_REVIEW_URL,
                json={
                    "thread_id": st.session_state.module4_thread_id,
                    "approved": approve,
                    "feedback": "" if approve else feedback
                },
                timeout=120
            )
        if data is not None:
            if load_chat(st.session_state.module4_thread_id):
                st.rerun()

def display_status():
    if (st.session_state.module4_status == "completed" and st.session_state.module4_messages):
        st.success("✅ Answer approved successfully!")
        col1, col2 = st.columns(2)
        col1.metric("Category",st.session_state.module4_category or "General")
        col2.metric("Revisions",st.session_state.module4_revision_count)

def chat_input():
    if st.session_state.module4_pending_answer is not None:
        return
    question = st.chat_input("Ask your question...")
    if not question:
        return
    with st.spinner("🤖 Generating AI answer..."):
        data = api_request(
            "POST",
            MODULE4_START_URL,
            json={
                "question": question,
                "thread_id": st.session_state.module4_thread_id
            },
            timeout=120
        )
    if data is not None:
        if load_chat(data["thread_id"]):
            st.rerun()

def render_module4():
    init_module4()
    st.subheader("🤖 Human-in-the-Loop")
    st.write("Generate AI answers, review them, and approve or request revisions.")
    render_history()
    if not st.session_state.module4_messages:
        st.info("👋 Welcome! Ask a question to start your conversation.")

    display_messages()
    review_answer()
    display_status()
    chat_input()
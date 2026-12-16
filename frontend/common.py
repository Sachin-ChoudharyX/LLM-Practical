import streamlit as st
import requests

def session_api_request(method, endpoint, session_id_key="session_id", session_id=None, **kwargs):
    headers = dict(kwargs.pop("headers", {}))
    headers["X-Session-ID"] = session_id or getattr(st.session_state, session_id_key)
    return api_request(method, endpoint, headers=headers, **kwargs)

def render_conversation_history(module, endpoint, new_chat, load_chat):
    with st.sidebar:
        st.divider()
        st.markdown("### 💬 Conversation History")
        if st.button("➕ New Conversation", use_container_width=True, key=f"{module}_new_chat"):
            new_chat()
            st.rerun()
        data = api_request("GET", endpoint, timeout=20)
        if data is None:
            return
        chats = data.get("history", [])
        if not chats:
            st.caption("No previous conversations.")
            return
        for chat in chats:
            title = chat.get("title") or "New Conversation"
            if st.button(title[:35], key=f"{module}_chat_{chat['thread_id']}", use_container_width=True):
                if load_chat(chat["thread_id"]):
                    st.rerun()

def api_request(method, endpoint, **kwargs):
    try:
        timeout = kwargs.pop("timeout", 180)
        response = requests.request(method, endpoint, timeout=timeout, **kwargs)
        response.raise_for_status()
        return response.json()
    
    except requests.RequestException as error:
        if error.response is not None:
            try:
                body = error.response.json()
            except ValueError:
                body = None
            detail = body.get("detail") if isinstance(body, dict) else None
            st.error(detail if isinstance(detail, str) else error.response.text)
        else:
            st.error(f"Backend connection failed: {error}")
        return None

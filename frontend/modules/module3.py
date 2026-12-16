import streamlit as st
from functools import partial
from uuid import uuid4
from config import MODULE3_URL, MODULE3_TOOLS_URL, MODULE3_HISTORY_URL, MODULE3_CONVERSATIONS_URL
from common import session_api_request, render_conversation_history

api_request = partial(session_api_request, session_id_key="module3_thread_id")

def new_chat():
    st.session_state.module3_thread_id = str(uuid4())
    st.session_state.module3_messages = []

def load_chat(thread_id):
    data = api_request("GET", MODULE3_HISTORY_URL, session_id=thread_id, timeout=20)
    if data is None:
        return False
    st.session_state.module3_thread_id = thread_id
    st.session_state.module3_messages = data["history"]
    return True

# LOAD AVAILABLE TOOLS
def load_available_tools():
    data = api_request("GET",MODULE3_TOOLS_URL,timeout=20)
    if data is None:
        return []
    return data.get("tools", [])

# MODULE 3 - AI AGENT
def render_module3():
    st.subheader("🤖 AI Agent")
    st.write(
        "Give your AI agent tasks and let it use its "
        "available tools to complete them."
    )
    render_conversation_history("module3", MODULE3_CONVERSATIONS_URL, new_chat, load_chat)
    # AVAILABLE TOOLS
    st.markdown("### 🛠️ Available Tools")
    tools = load_available_tools()
    if tools:
        st.caption(f"{len(tools)} registered tools")
        columns = st.columns(2)
        for index, tool in enumerate(tools):
            with columns[index % 2]:
                with st.container(border=True):
                    st.markdown(f"**🔧 {tool['name']}**")
                    st.caption(tool.get("description","No description available."))
                    st.success("Available")
    else:
        st.info("No tools found. Check your agent configuration.")
    st.divider()
    # CHAT HISTORY
    st.markdown("### 💬 Agent Conversation")
    for message in st.session_state.module3_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("tools"):
                with st.expander("🛠️ Tool Execution Details"):
                    for tool in message["tools"]:
                        st.markdown(f"**{tool['tool']}**")
                        st.write(tool["result"])
    # CHAT INPUT
    question = st.chat_input("Give your AI agent a task...")
    if question:
        st.session_state.module3_messages.append({
            "role": "user",
            "content": question
        })
        with st.spinner("🤖 AI agent is working..."):
            data = api_request(
                "POST",
                MODULE3_URL,
                json={"question": question}
            )
        if data is not None:
            answer = data.get("response","No response received.")
            executed_tools = data.get("tool_execution",[])
            st.session_state.module3_messages.append({
                "role": "assistant",
                "content": answer,
                "tools": executed_tools
            })
            st.rerun()

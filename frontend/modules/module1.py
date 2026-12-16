import streamlit as st
import json
from functools import partial
from uuid import uuid4
from config import MODULE1_URL, MODULE1_HISTORY_URL, MODULE1_CONVERSATIONS_URL
from common import session_api_request, render_conversation_history

api_request = partial(session_api_request, session_id_key="module1_thread_id")

def format_learning_response(data):
    if "response" in data:
        return data["response"]
    answer = f"""
### Topic

{data.get('topic', 'Answer')}

### Explanation

{data.get('explanation', '')}
"""
    example = data.get("example", "")
    if example and example.strip():
        answer += f"""
### Example

```
{example}
```
"""
    return answer

def new_chat():
    st.session_state.module1_thread_id = str(uuid4())
    st.session_state.module1_messages = []

def load_chat(thread_id):
    data = api_request("GET", MODULE1_HISTORY_URL, session_id=thread_id, timeout=20)
    if data is None:
        return False
    messages = []
    for message in data["history"]:
        if message["role"] == "human":
            messages.append({"role": "user", "content": message["content"]})
        elif message["role"] == "ai":
            try:
                response = json.loads(message["content"])
                if not isinstance(response, dict):
                    raise ValueError("Invalid response")
            except (TypeError, ValueError):
                st.error("Unable to read the saved conversation.")
                return False
            messages.append({"role": "assistant", "content": format_learning_response(response)})
    st.session_state.module1_thread_id = thread_id
    st.session_state.module1_messages = messages
    return True

def render_module1():
    st.subheader("💬 General Learning")
    st.write("Ask questions and learn concepts with practical examples.")
    render_conversation_history("module1", MODULE1_CONVERSATIONS_URL, new_chat, load_chat)
    if not st.session_state.module1_messages:
        st.info("👋 Welcome! Ask me anything.")
    # DISPLAY CHAT HISTORY
    for message in st.session_state.module1_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    # CHAT INPUT
    question = st.chat_input("Ask a question...")
    if question:
        st.session_state.module1_messages.append({
            "role": "user",
            "content": question
        })
        with st.spinner("Thinking..."):
            data = api_request(
                "POST",
                MODULE1_URL,
                json={"question": question}
            )
        if data is not None:
            answer = format_learning_response(data)
            st.session_state.module1_messages.append({
                "role": "assistant",
                "content": answer
            })
            st.rerun()

import streamlit as st
from config import MODULE1_URL
from common import api_request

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

def render_module1():
    st.subheader("💬 General Learning")
    st.write("Ask questions and learn concepts with practical examples.")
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

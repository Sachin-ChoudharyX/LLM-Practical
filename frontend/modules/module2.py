import streamlit as st
import json
from functools import partial
from uuid import uuid4
from config import (MODULE2_UPLOAD_URL,MODULE2_CHAT_URL,MODULE2_HISTORY_URL,MODULE2_CONVERSATIONS_URL)
from common import session_api_request, render_conversation_history

api_request = partial(session_api_request, session_id_key="module2_thread_id")

# FORMAT PDF RESPONSE
def format_pdf_response(data):
    source = data.get("source", "AI")
    source_html = (
        '<span class="status-pdf">📄 PDF SOURCE</span>'
        if source.upper() == "PDF"
        else '<span class="status-ai">✨ AI GENERATED</span>'
    )
    answer = f"""
{source_html}
### {data.get('topic', 'Answer')}
{data.get('explanation', '')}
**Practical Example**
```python
{data.get('example', '')}
```
"""
    # PDF PAGE AND SECTION REFERENCES
    references = data.get("references", [])
    if source.upper() == "PDF":
        answer += "\n### 📍 Where was this information found?\n"
        if references:
            for ref in references:
                page = ref.get("page", "Unknown")
                section = ref.get("section","Section heading not identified")
                answer += (f"\n- **Page {page}** — {section}\n")
        else:
            answer += (
                "\nPage and section references "
                "could not be identified."
            )
    return answer

def new_chat():
    st.session_state.module2_thread_id = str(uuid4())
    st.session_state.pdf_messages = []
    st.session_state.pdf_uploaded = False
    st.session_state.pdf_filename = None
    st.session_state.history_loaded = False
    st.session_state.pdf_retrieved_documents = []

# LOAD PDF HISTORY
def load_chat(thread_id):
    data = api_request("GET", MODULE2_HISTORY_URL, session_id=thread_id, timeout=20)
    if data is None:
        return False
    messages = []
    for message in data.get("history", []):
        role = (
            "user"
            if message["role"] == "human"
            else "assistant"
        )
        content = message["content"]
        if role == "assistant":
            try:
                parsed = json.loads(content)
                if isinstance(parsed, dict):
                    content = format_pdf_response(parsed)
            except (ValueError, TypeError):
                pass
            
        messages.append({
            "role": role,
            "content": content
        })
    st.session_state.module2_thread_id = thread_id
    st.session_state.pdf_messages = messages
    st.session_state.pdf_filename = data.get("filename")
    st.session_state.pdf_uploaded = bool(st.session_state.pdf_filename)
    st.session_state.pdf_retrieved_documents = []
    st.session_state.history_loaded = True
    return True

def load_pdf_history():
    if not st.session_state.history_loaded:
        load_chat(st.session_state.module2_thread_id)

# PDF ASSISTANT
def render_module2():
    st.subheader("📚 PDF Question Answering")
    st.write(
        "Upload your study material and ask questions "
        "based on its content."
    )
    render_conversation_history("module2", MODULE2_CONVERSATIONS_URL, new_chat, load_chat)
    # PDF UPLOAD
    with st.expander("📁 Upload a PDF", expanded=False):
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            key=f"pdf_uploader_{st.session_state.module2_thread_id}"
        )
        if uploaded_file:
            st.write(f"Selected: **{uploaded_file.name}**")
            if st.button("Upload PDF",use_container_width=True):
                with st.spinner("Processing PDF and creating embeddings..."):
                    data = api_request(
                        "POST",
                        MODULE2_UPLOAD_URL,
                        files={"file": (uploaded_file.name,uploaded_file.getvalue(),"application/pdf")},
                        timeout=600
                    )
                if data is not None:
                    st.session_state.pdf_uploaded = True
                    st.session_state.pdf_filename = uploaded_file.name
                    st.session_state.pdf_messages = []
                    st.session_state.pdf_retrieved_documents = []
                    st.session_state.history_loaded = True
                    st.success(data.get("message","PDF uploaded successfully."))
                    st.rerun()

    # CHECK PDF STATUS
    if not st.session_state.pdf_uploaded:
        st.info("📁 Upload a PDF to start your conversation.")
        return
    if st.session_state.pdf_filename:
        st.success(f"📄 Active document: {st.session_state.pdf_filename}")
    else:
        st.success("📄 Saved PDF database is ready")
    # LOAD HISTORY
    load_pdf_history()
    # DISPLAY CHAT HISTORY
    for message in st.session_state.pdf_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"],unsafe_allow_html=True)
    # CHAT INPUT
    question = st.chat_input("Ask anything about your PDF...")
    if question:
        st.session_state.pdf_messages.append({
            "role": "user",
            "content": question
        })
        with st.spinner("Searching PDF and generating answer..."):
            data = api_request(
                "POST",
                MODULE2_CHAT_URL,
                json={"question": question}
            )
        if data is not None:
            answer = format_pdf_response(data)
            # SAVE AI RESPONSE
            st.session_state.pdf_messages.append({"role": "assistant","content": answer})
            # SAVE RETRIEVED DOCUMENTS
            st.session_state.pdf_retrieved_documents = data.get("retrieved_documents",[])
            st.rerun()

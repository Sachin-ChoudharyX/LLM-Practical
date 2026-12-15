from fastapi import FastAPI, HTTPException, UploadFile, File
from dotenv import load_dotenv
from groq import AuthenticationError, PermissionDeniedError
from pydantic import BaseModel
from pathlib import Path
from langchain_core.chat_history import InMemoryChatMessageHistory
from contextlib import asynccontextmanager
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from uuid import uuid4
from datetime import datetime
import sqlite3
import json
import sys
import tempfile
import os

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
load_dotenv(BASE_DIR / ".env")
if not os.getenv("GROQ_API_KEY", "").strip():
    raise RuntimeError(
        "GROQ_API_KEY is missing or empty. Set it in the environment or .env file, "
        "then restart the backend."
    )

from Module1.main import chain as learning_chain, history as learning_history
from Module2.main import build_pdf_retriever, chain as rag_chain,hybrid_search,get_document_references
from Module3.main import agent
from Module4.main import build_workflow
from Module5.main import coordinator

# DATABASE
DB_PATH = BASE_DIR / "Module4" / "langgraph_checkpoints.sqlite"

# MODULE 4 - HISTORY DATABASE
def init_history_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS module4_chats (
                thread_id TEXT PRIMARY KEY,
                title TEXT,
                messages TEXT DEFAULT '[]',
                pending_question TEXT,
                pending_answer TEXT,
                category TEXT,
                status TEXT,
                revision_count INTEGER DEFAULT 0,
                created_at TEXT,
                updated_at TEXT
            )
        """)

def get_chat(thread_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM module4_chats WHERE thread_id = ?", (thread_id,)
        ).fetchone()
        if not row:
            return None

        data = dict(row)
        data["messages"] = json.loads(data["messages"])
        return data

def get_all_chats():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT thread_id, title, status, created_at, updated_at
            FROM module4_chats
            ORDER BY updated_at DESC
        """).fetchall()
        return [dict(row) for row in rows]

def save_chat(thread_id,title,messages,pending_question,pending_answer,category,status,revision_count,):
    now = datetime.now().isoformat(timespec="seconds")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO module4_chats (
                thread_id, title, messages,
                pending_question, pending_answer,
                category, status, revision_count,
                created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(thread_id) DO UPDATE SET
                messages = excluded.messages,
                pending_question = excluded.pending_question,
                pending_answer = excluded.pending_answer,
                category = excluded.category,
                status = excluded.status,
                revision_count = excluded.revision_count,
                updated_at = excluded.updated_at
            """,
            (thread_id,title,json.dumps(messages),pending_question,pending_answer,category,status,
                revision_count,now,now,),
        )

# FASTAPI LIFESPAN
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_history_db()
    with SqliteSaver.from_conn_string(str(DB_PATH)) as checkpointer:
        app.state.module4_graph = build_workflow(checkpointer)
        yield

# INITIALIZE FASTAPI
app = FastAPI(title="AI Learning Assistant API", version="1.0.0", lifespan=lifespan)

def api_error(error):
    if isinstance(error, AuthenticationError):
        return HTTPException(
            status_code=503,
            detail="Groq authentication failed. Check GROQ_API_KEY in the environment or .env file, then restart the backend.",
        )
    if isinstance(error, PermissionDeniedError):
        return HTTPException(
            status_code=503,
            detail="Groq denied access. Check the API key permissions and model access.",
        )
    return HTTPException(status_code=500, detail=str(error))

# MODULE 2 MEMORY
pdf_retriever = None
pdf_history = InMemoryChatMessageHistory()

class QuestionRequest(BaseModel):
    question: str

# MODULE 4 REQUESTS
class Module4Request(BaseModel):
    question: str
    thread_id: str | None = None
    history: list = []

class ReviewRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: str = ""
    
# MODULE 5 TASK 
class Module5Request(BaseModel):
    task: str
# HOME
@app.get("/")
def home():
    return {"message": "AI Learning Assistant Backend Running"}

# MODULE 1 - CHAT WITH MEMORY
@app.post("/module1/chat")
def module1_chat(request: QuestionRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    try:
        response = learning_chain.invoke(
            {"history": learning_history.messages, "question": question}
        )
        learning_history.add_user_message(question)
        learning_history.add_ai_message(response.model_dump_json())
        return {
            "topic": response.topic,
            "explanation": response.explanation,
            "example": response.example,
        }
    except Exception as e:
        raise api_error(e) from e

# MODULE 2 - UPLOAD PDF
@app.post("/module2/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global pdf_retriever
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file")

    temp_path = None
    try:
        content = await file.read()
        if not content:
            raise HTTPException(400, "Uploaded PDF is empty")
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        # HYBRID RETRIEVER
        new_retriever = build_pdf_retriever(temp_path)
        pdf_retriever = new_retriever
        # RESET OLD CHAT HISTORY
        pdf_history.clear()
        return {"message": "PDF uploaded successfully!", "filename": file.filename}
    except HTTPException:
        raise
    except Exception as e:
        raise api_error(e) from e
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

# MODULE 2 - PDF CHAT 
@app.post("/module2/chat")
def module2_chat(request: QuestionRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty")
    if pdf_retriever is None:
        raise HTTPException(400, "Please upload a PDF first")
    try:
        # HYBRID SEARCH
        retrieved_docs = hybrid_search(
            query=question,
            vector_retriever=pdf_retriever["vector"],
            keyword_retriever=pdf_retriever["keyword"],
            k=5
        )
        # COMBINE RETRIEVED CONTEXT
        context = "\n\n".join(doc.page_content for doc in retrieved_docs)
        # GENERATE ANSWER
        response = rag_chain.invoke(
            {"context": context, "history": pdf_history.messages, "question": question}
        )
        # EXTRACT PAGE AND SECTION REFERENCES
        references = []
        if response.source.strip().upper() == "PDF":
            references = get_document_references(retrieved_docs[:1])

        # RESPONSE
        assistant_response = {
            "source": response.source,
            "topic": response.topic,
            "explanation": response.explanation,
            "example": response.example,
            "references": references
        }
        # SAVE CHAT HISTORY 
        pdf_history.add_user_message(question)
        pdf_history.add_ai_message(
            json.dumps(assistant_response)
        )
        return {
            "source": response.source,
            "topic": response.topic,
            "explanation": response.explanation,
            "example": response.example,
            "references": references,
            "retrieved_documents": [
                {"content": doc.page_content, "metadata": doc.metadata}
                for doc in retrieved_docs
            ],
        }
    except Exception as e:
        raise api_error(e) from e

# MODULE 2 - GET CHAT HISTORY
@app.get("/module2/history")
def get_pdf_history():
    return {
        "history": [
            {"role": message.type, "content": message.content}
            for message in pdf_history.messages
        ]
    }

# MODULE 3 - GET AVAILABLE AGENT TOOLS
@app.get("/module3/tools")
def module3_tools():
    try:
        graph = agent.get_graph()
        # Find the LangGraph ToolNode
        tool_node = graph.nodes.get("tools")
        if tool_node is None:
            return {"tools": []}

        node = tool_node.data
        # Get registered tools
        tools_by_name = getattr(node, "tools_by_name", {})
        available_tools = []
        for name, tool in tools_by_name.items():
            available_tools.append({
                "name": name,
                "description": getattr(tool,"description","No description available.")
            })
        return {"tools": available_tools}
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Unable to retrieve agent tools: {str(e)}")

@app.post("/module3/chat")
def module3_chat(request: QuestionRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty")
    try:
        result = agent.invoke({"messages": [{"role": "user", "content": question}]})
        tool_results = []
        for message in result["messages"]:
            if getattr(message, "type", "") == "tool":
                tool_results.append({"tool": message.name, "result": message.content})
        return {"tool_execution": tool_results, "response": result["messages"][-1].text}
    except Exception as e:
        raise api_error(e) from e

# MODULE 4 - START LANGGRAPH WORKFLOW
@app.post("/module4/start")
def module4_start(request: Module4Request):
    question = request.question.strip()
    if not question:
        raise HTTPException(400, "Question cannot be empty")
    
    thread_id = request.thread_id or str(uuid4())
    chat = get_chat(thread_id)
    if request.thread_id and not chat:
        raise HTTPException(404, "Conversation not found")
    if chat and chat["status"] == "waiting_for_approval":
        raise HTTPException(400, "Review the pending answer first")

    messages = chat["messages"] if chat else []
    messages.append({
        "role": "user",
        "content": question
    })
    history = messages[:-1]
    config = {
        "configurable": {"thread_id": thread_id}
    }
    try:
        result = app.state.module4_graph.invoke(
            {
                "question": question,
                "category": "",
                "answer": "",
                "feedback": "",
                "approved": False,
                "revision_count": 0,
                "history": history,
                "needs_review": False
            },
            config=config
        )
        state = app.state.module4_graph.get_state(config).values
        pending = "__interrupt__" in result
        status = (
            "waiting_for_approval"
            if pending else "completed"
        )
        # SAVE ANSWER AUTOMATICALLY IF REVIEW WAS SKIPPED
        if not pending and state["approved"]:
            messages.append({
                "role": "assistant",
                "content": state["answer"]
            })
        save_chat(
            thread_id=thread_id,
            title=chat["title"] if chat else question[:60],
            messages=messages,
            pending_question=question if pending else None,
            pending_answer=state["answer"] if pending else None,
            category=state["category"],
            status=status,
            revision_count=state["revision_count"]
        )
        return {
            "thread_id": thread_id,
            "question": question,
            "answer": state["answer"],
            "category": state["category"],
            "status": status,
            "revision_count": state["revision_count"],
            "approved": state["approved"]
        }

    except Exception as e:
        raise api_error(e) from e

# MODULE 4 - HUMAN REVIEW
@app.post("/module4/review")
def module4_review(request: ReviewRequest):
    chat = get_chat(request.thread_id)
    if not chat or chat["status"] != "waiting_for_approval":
        raise HTTPException(400, "No pending answer found")
    config = {"configurable": {"thread_id": request.thread_id}}
    try:
        result = app.state.module4_graph.invoke(
            Command(
                resume={"approved": request.approved, "feedback": request.feedback}
            ),
            config=config,
        )
        state = app.state.module4_graph.get_state(config).values
        pending = "__interrupt__" in result
        status = "waiting_for_approval" if pending else "completed"
        messages = chat["messages"]
        # SAVE ONLY THE APPROVED ANSWER
        if not pending and state["approved"]:
            messages.append({"role": "assistant", "content": state["answer"]})
        save_chat(
            thread_id=request.thread_id,
            title=chat["title"],
            messages=messages,
            pending_question=(state["question"] if pending else None),
            pending_answer=(state["answer"] if pending else None),
            category=state["category"],
            status=status,
            revision_count=state["revision_count"],
        )
        return {
            "thread_id": request.thread_id,
            "answer": state["answer"],
            "category": state["category"],
            "status": status,
            "approved": state["approved"],
            "revision_count": state["revision_count"],
        }
    except Exception as e:
        raise api_error(e) from e

# MODULE 4 - GET ALL CONVERSATIONS
@app.get("/module4/history")
def module4_history():
    return {"history": get_all_chats()}

# MODULE 4 - OPEN PREVIOUS CONVERSATION
@app.get("/module4/history/{thread_id}")
def open_module4_chat(thread_id: str):
    chat = get_chat(thread_id)
    if not chat:
        raise HTTPException(404, "Conversation not found")
    return chat

# MODULE 5 - MULTI-AGENT CODING SYST
@app.get("/module5/agents")
def module5_agents():
    return {"agents": coordinator.get_available_agents()}

@app.post("/module5/chat")
def module5_chat(request: Module5Request):
    task = request.task.strip()
    if not task:
        raise HTTPException(status_code=400,detail="Programming task cannot be empty")
    try:
        result = coordinator.run(task)
        return result
    except Exception as e:
        raise api_error(e) from e


# LLM Practical Project 🚀

A hands-on project covering **Large Language Models (LLMs), LangChain, Retrieval-Augmented Generation (RAG), AI Agents, LangGraph, and Multi-Agent Systems**.

This project is organized into five modules, with each module containing practical implementations of important concepts in Generative AI and Agentic AI.

---

## 📁 Project Structure

```text
LLM Prac/
│
├── venv/                           # Python virtual environment
│
├── .env                            # Environment variables and API keys
├── .gitignore                      # Files excluded from Git
├── README.md                       # Project documentation
├── requirements.txt                # Project dependencies
│
├── backend/                        # FastAPI backend
│   ├── __init__.py
│   └── main.py                     # Main API application and routes
│
├── frontend/                       # Streamlit frontend
│   ├── app.py                      # Main Streamlit application
│   ├── config.py                   # Backend API endpoint configuration
│   ├── common.py                   # Shared API helper functions
│   ├── style.css                   # Application styling
│   │
│   └── modules/                    # Individual module interfaces
│       ├── __init__.py
│       ├── module1.py          # General Learning interface
│       ├── module2.py          # PDF Assistant interface
│       ├── module3.py          # AI Agent interface
│       ├── module4.py          # Human-in-the-Loop interface
│       └── module5.py          # Multi-Agent Coding interface
│           
├── Module1/                # LLM Fundamentals and LangChain Basics
|   ├── __init__.py
│   └── main.py
│
├── Module2/                # Retrieval-Augmented Generation (RAG)
│   ├── __init__.py
│   └── main.py
│
├── Module3/                # AI Agents and Tool Calling
│   ├── __init__.py
│   └── main.py
│
├── Module4/                # LangGraph and Agent Orchestration
│   ├── __init__.py
│   └── main.py
│
└── Module5/                # Multi-Agent Systems
    ├── __init__.py
    └── main.py
```

---

## 🛠️ Technologies Used

- Python
- LangChain
- LangGraph
- Google Gemini API
- Hugging Face Embeddings
- ChromaDB
- Pydantic
- Requests
- Python Dotenv

---

# 📚 Modules Overview

## Module 1 – LLM Fundamentals and LangChain Basics

### Topics Covered

- LLM fundamentals and model integration
- Prompts, messages, and prompt templates
- Structured outputs
- Basic chatbot development

### Practical Assignment

Build a chatbot using LangChain with structured output and conversation history.

### Evaluation

Explain:

- LLM interaction flow
- Prompt templates
- Model integration
- Chatbot implementation

---

## Module 2 – Retrieval-Augmented Generation (RAG)

### Topics Covered

- Document loaders and text extraction
- Chunking strategies
- Embeddings and vector databases
- Similarity search and retrieval
- Metadata filtering

### Practical Assignment

Build a PDF-based question-answering application using RAG.

### Evaluation

Explain:

- Complete RAG pipeline
- Chunking strategy
- Embeddings generation
- Vector database storage
- Similarity search and retrieval process

---

## Module 3 – AI Agents and Tool Calling

### Topics Covered

- Agent architecture and execution loop
- Tools and function calling
- Custom tool development
- External API integration
- Agent memory and decision-making

### Practical Assignment

Build an AI agent that can select and execute multiple tools based on user requests.

### Evaluation

Explain:

- How agents select tools
- Tool execution
- Error handling
- Maintaining context
- Agent decision-making

---

## Module 4 – LangGraph and Agent Orchestration

### Topics Covered

- LangGraph fundamentals
- State, nodes, and edges
- Conditional routing
- Workflow orchestration
- Persistence and checkpointing
- Human-in-the-loop

### Practical Assignment

Build a stateful AI workflow using LangGraph.

### Evaluation

Explain:

- Graph execution
- State management
- Conditional routing
- Checkpointing
- Human-in-the-loop implementation

---

## Module 5 – Multi-Agent Systems

### Topics Covered

- Single-agent vs multi-agent architecture
- Supervisor and specialist agents
- Agent collaboration and delegation
- Agent handoffs
- Shared context and orchestration

### Practical Assignment

Build a multi-agent application with a coordinator and specialist agents.

### Evaluation

Explain:

- Multi-agent architecture
- Agent collaboration
- Task delegation
- Agent communication
- Architecture and design decisions

---

# ⚙️ Installation and Setup

## 1. Install Python

Install Python 3.14 or later.

Check your Python installation:

```bash
python --version
```

## 2. Open the Project Folder

Open the main LLM folder in VS Code.

```bash
cd LLM Prac
```

## 3. Create a Virtual Environment

Create the virtual environment inside the main LLM folder:

```bash
python -m venv venv
```

## 4. Activate the Virtual Environment

```cmd
venv\Scripts\activate 
```

After activation, your terminal should show:

```text
(venv)
```

## 5. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```
---

# 🔑 Environment Variables Configuration

The `.env` file is stored in the main LLM folder.

## Create a .env File

Create a file named `.env` in the main project folder.

Add your Google Gemini API key:

```env
GOOGLE_API_KEY=your_google_api_key
```

# ▶️ Running the Projects

Activate the virtual environment from the main LLM folder first.

The application consists of two independent services:

- **FastAPI** – Backend API
- **Streamlit** – Frontend Interface

Both services must be running simultaneously for the application to work correctly.

### Run the Backend Server

Open the first terminal in the main LLM project folder.
Execute the following command:

```bash
uvicorn backend.main:app --reload
```

The FastAPI backend will be available at:

```text
http://127.0.0.1:8000
```

### Run the Frontend Application

Open a second terminal in the main LLM project folder.
Execute the following command:

```bash
streamlit run frontend/app.py
```

The Streamlit application will automatically open in your default browser.

**Default Frontend Address:**

```text
http://localhost:8501
```
---
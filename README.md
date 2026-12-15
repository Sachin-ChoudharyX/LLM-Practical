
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

- Python – Core programming language
- LangChain – LLM application development
- LangGraph – Stateful workflow and agent orchestration
- Groq API – Large Language Model integration
- Hugging Face Embeddings – Text embedding generation
- ChromaDB – Vector database for document retrieval
- Pydantic – Data validation and structured outputs
- Requests – HTTP communication between frontend and backend
- Python Dotenv – Environment variable management
- FastAPI – Backend API development
- Streamlit – Interactive frontend development

---

# 📚 Modules Overview

## Module 1 – LLM Fundamentals and LangChain Basics

### Topics Covered

- LLM fundamentals and model integration
- Prompts, messages, and prompt templates
- Structured outputs
- Basic chatbot development

### Practical Example: Smart Learning Chatbot

Build an intelligent chatbot using LangChain and Groq that can answer general questions, maintain conversation history, and generate structured responses.

#### Example Interaction:
```text
User:
Explain what an LLM is.

Assistant:
An LLM (Large Language Model) is an AI model trained on large amounts of text data to understand and generate human language.

User:
What are its applications?

Assistant:
LLMs are used in chatbots, content generation, summarization, translation, and question answering.
```
---

## Module 2 – Retrieval-Augmented Generation (RAG)

### Topics Covered

- Document loaders and text extraction
- Chunking strategies
- Embeddings and vector databases
- Similarity search and retrieval
- Metadata filtering

### Practical Example: PDF-Based Question Answering Assistant

Build a PDF assistant that allows users to upload documents and ask questions based on their contents.
The application retrieves relevant information from uploaded documents and uses an LLM to generate context-aware answers.

#### Example Interaction:
```text
User:
Uploads an employee handbook PDF.

User:
What is the annual leave policy?

Assistant:
According to the uploaded employee handbook, the annual leave policy specifies ...

Source: employee_handbook.pdf
```
---

## Module 3 – AI Agents and Tool Calling

### Topics Covered

- Agent architecture and execution loop
- Tools and function calling
- Custom tool development
- External API integration
- Agent memory and decision-making

### Practical Example: Personal AI Assistant

Build an AI agent that can understand user requests, select appropriate tools, execute them, and return results.The agent decides which tool to use based on the user's request.

#### Example Interaction:
```text
User:
What is 25 multiplied by 40?

Agent:
Selects the Calculator Tool.

Tool Result:
1000

Assistant:
25 multiplied by 40 is 1000.
```
---

## Module 4 – LangGraph and Agent Orchestration

### Topics Covered

- LangGraph fundamentals
- State, nodes, and edges
- Conditional routing
- Workflow orchestration
- Persistence and checkpointing
- Human-in-the-loop

### Practical Example: Human-in-the-Loop Approval Workflow

Build a stateful AI workflow using LangGraph where an AI agent processes a request and waits for human approval before proceeding.

#### Example Interaction:
```text
User:
What is a Python decorator?

Question Classification:
PROGRAMMING

Programming Node:
Generates an explanation with practical examples.

Human Review:
Displays the generated answer for approval.

Human Review:
Approved.

Final Output:
Answer successfully approved.
```
---

## Module 5 – Multi-Agent Systems

### Topics Covered

- Single-agent vs multi-agent architecture
- Supervisor and specialist agents
- Agent collaboration and delegation
- Agent handoffs
- Shared context and orchestration

### Practical Example: AI Research and Coding Team

Build a multi-agent application where multiple specialized AI agents collaborate to complete a complex task.A Supervisor Agent coordinates the workflow and delegates tasks to specialized agents.

#### Example Interaction:
```text
User:
Write a program to check whether a number is prime.

Coordinator Agent:
Delegates the task to three specialist agents.

C++ Agent:
Generates a C++17 solution.

Java Agent:
Generates a Java solution.

Python Agent:
Generates a Python 3 solution.

Execution:
All three agents work in parallel.

Shared Context:
Collects and stores all three solutions.

Final Output:
Returns C++, Java, and Python solutions with explanations and complexity analysis.
```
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

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

If the key is missing or empty, the backend reports an error at startup.
If Groq rejects the key, check or replace it and restart the backend. A
permission error can also mean the key does not have access to the chosen model.
Do not commit the `.env` file.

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
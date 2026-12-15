from dotenv import load_dotenv
from pathlib import Path
from pydantic import BaseModel, Field
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# STRUCTURED OUTPUT
class LearningResponse(BaseModel):
    topic: str = Field(description="Topic explained to the user")
    explanation: str = Field(description="Clear explanation with detail appropriate to the question")
    example: str = Field(description="A relevant practical example, or an empty string when not needed")

# INITIALIZE GROQ LLM
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)

# ENABLE STRUCTURED OUTPUT
structured_llm = llm.with_structured_output(LearningResponse,method="json_schema")

# CREATE PROMPT TEMPLATE
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
        You are a friendly AI assistant.
        Talk naturally with the user.
        For learning questions, explain the topic clearly and in enough detail
        to help a beginner understand it. Cover relevant key concepts and
        include a real-world example when useful.
        For greetings and casual conversation, respond briefly and naturally,
        and leave the example empty.
        Be polite, friendly, and helpful.
        For learning questions, provide an appropriate example; use programming
        code only when relevant.
        """,
        ),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{question}"),
    ]
)

# LANGCHAIN CHAIN
chain = prompt | structured_llm

# CONVERSATION HISTORY
history = InMemoryChatMessageHistory()
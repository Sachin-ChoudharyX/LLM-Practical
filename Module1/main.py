from dotenv import load_dotenv
from pathlib import Path
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# STRUCTURED OUTPUT
class LearningResponse(BaseModel):
    topic: str = Field(description="Topic explained to the user")
    explanation: str = Field(description="Detailed explanation of the topic")
    example: str = Field(description="Practical programming example")

# INITIALIZE GEMINI LLM
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.3)

# ENABLE STRUCTURED OUTPUT
structured_llm = llm.with_structured_output(LearningResponse)

# CREATE PROMPT TEMPLATE
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
        You are a friendly AI assistant.
        Talk naturally with the user.
        Reply simply and clearly.
        Be polite, friendly, and helpful.
        Provide proper examples whenever needed to make your answers easy to understand.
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
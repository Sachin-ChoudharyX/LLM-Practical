from pathlib import Path
from dotenv import load_dotenv
import requests
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# CALCULATOR TOOL
@tool
def calculator(a: float, b: float, operation: str) -> float:
    """
    Perform addition, subtraction, multiplication or division.
    """

    operation = operation.lower().strip()
    if operation in ["add", "addition", "plus", "+"]:
        return a + b
    elif operation in ["subtract", "subtraction", "minus", "-"]:
        return a - b
    elif operation in ["multiply", "multiplication", "times", "*"]:
        return a * b
    elif operation in ["divide", "division", "/"]:
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    else:
        raise ValueError(f"Unsupported operation: {operation}")

# RANDOM JOKE TOOL
@tool
def joke_tool() -> str:
    """
    Get a random joke using an external API.
    """

    url = "https://api.chucknorris.io/jokes/random"
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data["value"]
    except requests.RequestException as error:
        return f"API Error: {error}"
    except (KeyError, ValueError):
        return "Unable to retrieve a joke."

# CUSTOM TOOL - TEXT ANALYZER
@tool
def text_analyzer(text: str) -> str:
    """
    Analyze text and calculate word count,character count, uppercase and lowercase letters.
    """

    words = len(text.split())
    characters = len(text)
    uppercase = sum(1 for char in text if char.isupper())
    lowercase = sum(1 for char in text if char.islower())
    return (
        f"Word count: {words}\n"
        f"Character count: {characters}\n"
        f"Uppercase letters: {uppercase}\n"
        f"Lowercase letters: {lowercase}"
    )

# REGISTER ALL TOOLS
tools = [calculator, joke_tool, text_analyzer]

# INITIALIZE GEMINI LLM
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0)

# CREATE AI AGENT
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""

    You are a helpful AI assistant.
    You have access to three tools:
    1. Calculator:
        Perform addition, subtraction,multiplication and division.
    2. Joke Tool:
        Get a random joke using an external API.
    3. Text Analyzer:
        Analyze text and calculate word count,character count, uppercase and lowercase letters.

    Instructions:
    - Understand the user's request.
    - Select the appropriate tool.
    - Execute the required tool.
    - Use the tool result to answer.
    - If multiple tools are required,execute them in the correct order.
    - Never invent tool results.
    - If a tool fails, explain the issue.
    - Do not use tools when they are unnecessary.
    """,
)

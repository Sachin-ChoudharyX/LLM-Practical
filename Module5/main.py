from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv
from groq import AuthenticationError, PermissionDeniedError
from langchain_groq import ChatGroq
from langchain.agents import create_agent

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.3)

AVAILABLE_AGENTS = [
    {
        "name": "C++ Agent",
        "language": "C++",
        "description": "Generates efficient C++17 solutions.",
    },
    {
        "name": "Java Agent",
        "language": "Java",
        "description": "Generates Java solutions using standard Java.",
    },
    {
        "name": "Python Agent",
        "language": "Python",
        "description": "Generates clean Python 3 solutions.",
    },
]

# SHARED CONTEXT
class SharedContext:
    def __init__(self, task):
        self.task = task
        self.outputs = {}
        
    def add_output(self, language, result):
        self.outputs[language] = result

    def get_outputs(self):
        return self.outputs

# BASE CODING AGENT
class CodingAgent:
    def __init__(self, name, language, instructions):
        self.name = name
        self.language = language
        self.agent = create_agent(
            model=llm,
            tools=[],
            system_prompt=f"""
            {instructions}

            You are a specialist coding agent.
            Solve programming problems using {language} only.
            Provide a correct, complete solution in Markdown with these sections
            in this order:
            1. **Solution Explanation**: Explain the task and approach clearly.
            2. ### Code: Give complete executable source code in a fenced
               {language} code block.
            3. ### Step-by-Step Walkthrough: Explain each important part of the
               code in order, including short snippets when useful.
            4. ### Complexity Analysis: Explain both time and space complexity.
            5. ### Sample Input & Output: Show matching input and output in
               separate fenced blocks.
            Do not add a separate correctness proof unless the user requests it.
            Do not generate solutions in other languages.
            """,
        )

    def run(self, task):
        result = self.agent.invoke({"messages": [{"role": "user", "content": task}]})
        message = result["messages"][-1]
        content = message.content
        if isinstance(content, list):
            response = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict) and block.get("type") == "text"
            )
        else:
            response = str(content)
        return response


# SPECIALIST AGENTS
class CppAgent(CodingAgent):
    def __init__(self):
        super().__init__(
            "C++ Agent",
            "C++",
            """
            You are an expert C++ programmer.
            Use modern C++17.
            Include necessary header files.
            Use int main() and proper input/output.
            Write efficient and readable code.
            """,
        )

class JavaAgent(CodingAgent):
    def __init__(self):
        super().__init__(
            "Java Agent",
            "Java",
            """
            You are an expert Java programmer.
            Use public class Main.
            Include the main method.
            Use Scanner or BufferedReader.
            Write efficient and readable code.
            """,
        )

class PythonAgent(CodingAgent):
    def __init__(self):
        super().__init__(
            "Python Agent",
            "Python",
            """
            You are an expert Python programmer.
            Use Python 3.
            Follow PEP 8 conventions.
            Write efficient and readable code.
            """,
        )

# COORDINATOR AGENT
class CoordinatorAgent:
    def __init__(self):
        self.agents = [CppAgent(), JavaAgent(), PythonAgent()]

    def get_available_agents(self):
        return AVAILABLE_AGENTS

    def run(self, task):
        context = SharedContext(task)
        auth_error = None
        successful_agents = 0
        # Execute all specialist agents in parallel
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {
                agent.language: executor.submit(agent.run, task)
                for agent in self.agents
            }

            for language, future in futures.items():
                try:
                    result = future.result()
                    context.add_output(language, result)
                    successful_agents += 1
                except (AuthenticationError, PermissionDeniedError) as error:
                    auth_error = error
                    context.add_output(
                        language,
                        "Agent Error: Groq authentication or model access failed. "
                        "Check GROQ_API_KEY and the model permissions.",
                    )
                except Exception as error:
                    context.add_output(language, f"Agent Error: {str(error)}")
        if auth_error is not None and not successful_agents:
            raise auth_error
        # Return results to FastAPI
        return {"task": task,"total_agents": len(self.agents),"solutions": context.get_outputs(),}

# CREATE COORDINATOR
coordinator = CoordinatorAgent()

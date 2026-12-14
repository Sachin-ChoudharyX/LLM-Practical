from pathlib import Path
from typing import TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.3)

def get_text(response):
    content = response.content
    if isinstance(content, list):
        return "\n".join(
            item.get("text", "") for item in content if isinstance(item, dict)
        )
    return content

# DEFINE STATE
class LearningState(TypedDict):
    question: str
    category: str
    answer: str
    feedback: str
    approved: bool
    revision_count: int
    history: list
    needs_review: bool

# CREATE NODES
def classify_node(state: LearningState):
    prompt = f"""
        Classify this question into one category:
        PROGRAMMING: Programming or technical questions.
        GENERAL: Normal conversation or other questions.
        Return only PROGRAMMING or GENERAL.
        Question: {state['question']}
        """
    response = llm.invoke(prompt)
    category = get_text(response).strip().upper()
    category = "PROGRAMMING" if "PROGRAMMING" in category else "GENERAL"
    print("\nQuestion classified:", category)
    return {"category": category}

def programming_node(state: LearningState):
    prompt = f"""
        You are a friendly programming teacher.
        Use the conversation history to understand follow-up questions.
        Maintain context from previous questions.
        Explain concepts simply.
        Provide practical programming examples.
        Conversation History:
        {state['history']}

        Current Question:
        {state['question']}
        """
    response = llm.invoke(prompt)
    return {"answer": get_text(response)}

def general_node(state: LearningState):
    prompt = f"""
        You are a friendly AI assistant.
        Use conversation history to understand follow-up questions.
        Maintain context from previous messages.
        Answer naturally using simple language.
        Give examples whenever useful.
        Conversation History:
        {state['history']}

        Current Question:
        {state['question']}
        """
    response = llm.invoke(prompt)
    return {"answer": get_text(response)}

# CHECK WHETHER HUMAN REVIEW IS REQUIRED
def review_decision_node(state: LearningState):
    prompt = f"""
        Decide whether this user message requires human approval.
        Return NO for:
        - Greetings such as hi, hello, hey.
        - Casual conversations such as how are you.
        - Personal introductions such as my name is AAC.
        - Simple social responses such as thank you.

        Return YES for:
        - Programming questions.
        - Technical questions.
        - Educational questions.
        - Informational questions.
        - Explanations and tutorials.

        If unsure, return YES.Return only YES or NO.
        Question: {state['question']}
        """
    response = llm.invoke(prompt)
    decision = get_text(response).strip().upper()
    return {"needs_review": decision.startswith("YES")}

# AUTOMATIC APPROVAL FOR CASUAL MESSAGES
def auto_approve_node(state: LearningState):
    return {"approved": True, "feedback": ""}

def human_review_node(state: LearningState):
    review = interrupt(
        {
            "question": state["question"],
            "answer": state["answer"],
            "message": "Do you approve this answer?",
        }
    )
    return {
        "approved": review["approved"],
        "feedback": review.get("feedback", ""),
        "revision_count": state["revision_count"] + (0 if review["approved"] else 1),
    }

def revision_node(state: LearningState):
    prompt = f"""
    You are a friendly AI assistant.
    Improve the previous answer using the user's feedback.
    Conversation History:
    {state['history']}

    Original question:
    {state['question']}

    Previous answer:
    {state['answer']}

    User feedback:
    {state['feedback']}
    Provide an improved answer in simple language.
    """
    response = llm.invoke(prompt)
    print("\nAnswer revised successfully!")
    return {"answer": get_text(response)}

# CONDITIONAL ROUTING
def route_question(state: LearningState):
    if state["category"] == "PROGRAMMING":
        return "programming"
    return "general"

def check_review(state: LearningState):
    if state["needs_review"]:
        return "review"
    return "skip"

def check_approval(state: LearningState):
    if state["approved"]:
        return "approved"
    return "revise"

# CREATE GRAPH
workflow = StateGraph(LearningState)
workflow.add_node("classify", classify_node)
workflow.add_node("programming", programming_node)
workflow.add_node("general", general_node)
workflow.add_node("review_decision", review_decision_node)
workflow.add_node("auto_approve", auto_approve_node)
workflow.add_node("human_review", human_review_node)
workflow.add_node("revision", revision_node)
# EDGES
workflow.add_edge(START, "classify")
workflow.add_conditional_edges(
    "classify", route_question, {"programming": "programming", "general": "general"}
)
workflow.add_edge("programming", "review_decision")
workflow.add_edge("general", "review_decision")
workflow.add_conditional_edges(
    "review_decision", check_review, {"review": "human_review", "skip": "auto_approve"}
)
workflow.add_edge("auto_approve", END)
workflow.add_conditional_edges(
    "human_review", check_approval, {"approved": END, "revise": "revision"}
)
workflow.add_edge("revision", "human_review")

# COMPILE WORKFLOW
def build_workflow(checkpointer):
    return workflow.compile(checkpointer=checkpointer)
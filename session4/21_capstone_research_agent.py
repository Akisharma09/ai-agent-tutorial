"""
Session 4 — Capstone: The AI Data Engineer
==========================================

This capstone combines:
1. Tool Calling (Session 3 / 4)
2. State Deltas (Session 4)
3. Conditional Routing & Cycles (Session 4)

We will build a "Data Analyst" pipeline:
Query -> [Researcher] <-> [SQL Tool]
             ↓
        [Evaluator] -> (If insufficient, loop back to Researcher)
             ↓
        [Summarizer]
             ↓
           [END]
"""

from typing import Annotated, TypedDict
import operator
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

# 1. Mock Database Tool
@tool
def run_sql_query(query: str) -> str:
    """Run a SQL query on the analytics database. The only allowed tables are: users"""
    print(f"\n[TOOL] Executing SQL: {query}")
    query_lower = query.lower()
    
    if "users" in query_lower and "2024" in query_lower:
        return "Result: The MAU for Jan 2024 was 45,000."
    elif "users" in query_lower:
        return "Error: Please specify the year in your query."
    else:
        return "Result: Table not found."

tools = [run_sql_query]
tool_node = ToolNode(tools)

# 2. State & Models
class AgentState(TypedDict):
    """Our custom state adds an `is_valid` flag to the standard messages list."""
    messages: Annotated[list, operator.add]
    is_valid: bool

# We use qwen3:8b for all roles
llm = ChatOllama(model="qwen3:8b", temperature=0)
researcher_llm = llm.bind_tools(tools)

# 3. Nodes
def researcher(state: AgentState):
    print("\n--- 🔍 Node: Researcher ---")
    sys_msg = SystemMessage(content="You are a data analyst. You MUST use the `run_sql_query` tool to find information to answer the user's question. If the tool returns an error, try a different query.")
    messages = [sys_msg] + state["messages"]
    response = researcher_llm.invoke(messages)
    return {"messages": [response]}

def evaluator(state: AgentState):
    print("\n--- ⚖️ Node: Evaluator ---")
    sys_msg = SystemMessage(content="You are a strict evaluator. Look at the conversation history. Has the user's original query been fully answered with actual data metrics? If there is an error message from the tool, it has NOT been answered. Respond with exactly 'YES' or 'NO'.")
    
    response = llm.invoke([sys_msg] + state["messages"])
    is_valid = "YES" in response.content.upper()
    
    if is_valid:
        print("✅ Evaluator: We have the data!")
        return {"is_valid": True}
    else:
        print("❌ Evaluator: We need more data. Looping back...")
        # We push the researcher to try again
        return {
            "is_valid": False, 
            "messages": [HumanMessage(content="Evaluator: The data retrieved is insufficient or resulted in an error. Please adjust your SQL query and try again.")]
        }

def summarizer(state: AgentState):
    print("\n--- 📝 Node: Summarizer ---")
    sys_msg = SystemMessage(content="You are a friendly data executive. Read the conversation and summarize the final metric findings for the user clearly.")
    response = llm.invoke([sys_msg] + state["messages"])
    return {"messages": [response]}

# 4. Routing Logic
def route_researcher(state: AgentState):
    """If the researcher called a tool, go to tools. Otherwise, go to evaluator."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "tools"
    return "evaluator"

def route_evaluator(state: AgentState):
    """If valid, summarize. If invalid, go back to research."""
    if state.get("is_valid", False):
        return "summarizer"
    return "researcher"

# 5. Build Graph
workflow = StateGraph(AgentState)

workflow.add_node("researcher", researcher)
workflow.add_node("tools", tool_node)
workflow.add_node("evaluator", evaluator)
workflow.add_node("summarizer", summarizer)

workflow.add_edge(START, "researcher")

# From researcher, we call a tool OR we evaluate
workflow.add_conditional_edges("researcher", route_researcher, {"tools": "tools", "evaluator": "evaluator"})

# After a tool runs, we evaluate the result
workflow.add_edge("tools", "evaluator")

# Evaluator decides if we loop or move on
workflow.add_conditional_edges("evaluator", route_evaluator, {"summarizer": "summarizer", "researcher": "researcher"})

# Summarizer always ends
workflow.add_edge("summarizer", END)

app = workflow.compile()

if __name__ == "__main__":
    print("🚀 Starting Data Engineer Agent...\n")
    
    # Notice we ask a vague question. The tool requires a year. The agent will hit an error and have to retry!
    query = "What were our monthly active users?"
    print(f"User: {query}")
    
    # Run the graph
    result = app.invoke(
        {"messages": [HumanMessage(content=query)], "is_valid": False},
        {"recursion_limit": 10}
    )
    
    print("\n📊 FINAL SUMMARY REPORT:")
    print(result["messages"][-1].content)

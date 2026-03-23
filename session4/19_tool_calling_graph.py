"""
Session 4 — Step 3: Tool Calling with LangGraph
===============================================

In this script, we combine the Tools from Session 3 with the StateGraph from Session 4.
We use LangGraph's prebuilt `ToolNode` and `tools_condition` to route execution.
"""

from langchain_core.tools import tool
from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition

# 1. Define our Custom Tool
@tool
def get_weather(location: str) -> str:
    """Get the current weather for a specific location."""
    print(f"\n[TOOL] Fetching weather for {location}...")
    if "new york" in location.lower():
        return "It is 22°C and sunny in New York."
    elif "london" in location.lower():
        return "It is 15°C and raining in London."
    return f"It is 20°C and clear in {location}."

tools = [get_weather]
tool_node = ToolNode(tools)

# 2. Define our LLM Node
# We bind the tools to the model so it knows they exist!
llm = ChatOllama(model="qwen3:8b", temperature=0).bind_tools(tools)

def ai_brain(state: MessagesState):
    print("--- 🧠 Node: Thinking ---")
    response = llm.invoke(state["messages"])
    # We return the response as a message list update
    return {"messages": [response]}

# 3. Build the Graph
workflow = StateGraph(MessagesState)

# Add our nodes
workflow.add_node("agent", ai_brain)
workflow.add_node("tools", tool_node)

# Set the entry point
workflow.add_edge(START, "agent")

# We use the built-in tools_condition router.
# If the LLM output says "call a tool", it goes to 'tools'.
# If the LLM output has a final answer, it goes to END.
workflow.add_conditional_edges("agent", tools_condition)

# After the tool runs, we must route BACK to the agent so it can read the tool output!
workflow.add_edge("tools", "agent")

app = workflow.compile()

# 4. Execution
if __name__ == "__main__":
    print("🚀 Running LangGraph Agent...\n")
    
    query = "What is the weather like in London today?"
    print(f"User: {query}\n")
    
    result = app.invoke({"messages": [HumanMessage(content=query)]})
    
    print("\n📊 FINAL ANSWER:")
    print(result["messages"][-1].content)

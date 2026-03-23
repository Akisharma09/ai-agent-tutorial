"""
Session 4 — Step 4: Self-Correction Loops (Try, Fail, Fix)
==========================================================

One of LangGraph's superpowers is CYCLES. 
Standard LangChain goes from A -> B -> C -> End.
LangGraph can go A -> B -> C -> B -> C -> B -> End.

In this script, we build a "Coder" agent and a "Critic" agent.
1. The Coder writes Python code.
2. The Critic tries to run the code.
3. If it crashes, the Critic routes BACK to the Coder with the error message.
4. If it works, the Critic routes to END.
"""

from langchain_core.messages import HumanMessage
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END, MessagesState
import re

llm = ChatOllama(model="qwen3:8b", temperature=0)

def extract_code(text):
    """Helper to extract python code from the LLM's markdown response."""
    match = re.search(r"```python\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text.strip()

# 1. First Node: The LLM writes code
def coder(state: MessagesState):
    print("\n--- 💻 Node: Coder (Writing Code) ---")
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

# 2. Second Node: The "Environment" tests the code
def critic(state: MessagesState):
    print("--- 🕵️ Node: Critic (Testing Code) ---")
    last_message = state["messages"][-1].content
    code = extract_code(last_message)
    
    try:
        # Warning: Using `exec()` is dangerous in production! This is just for local tutorials.
        # We run the code to see if it works.
        local_vars = {}
        exec(code, {}, local_vars)
        print("✅ Critic: Code executed successfully!")
        
        # We append a success message
        return {"messages": [HumanMessage(content="SUCCESS: Code executed perfectly!")]}
    
    except Exception as e:
        # If the code crashes, we catch the error!
        error_msg = f"ERROR: Your code failed with {type(e).__name__}: {e}. Please fix the code and try again."
        print(f"❌ Critic: {error_msg}")
        
        # We append the error message so the LLM can read it and fix it
        return {"messages": [HumanMessage(content=error_msg)]}

# 3. The Routing Logic
def route_critic(state: MessagesState):
    last_message = state["messages"][-1].content
    if "SUCCESS" in last_message:
        return END
    else:
        return "coder"  # Loop back to fix it!

# 4. Build the Graph
workflow = StateGraph(MessagesState)

workflow.add_node("coder", coder)
workflow.add_node("critic", critic)

workflow.add_edge(START, "coder")
workflow.add_edge("coder", "critic")

# Add the conditional cycle
workflow.add_conditional_edges("critic", route_critic)

app = workflow.compile()

# Execution
if __name__ == "__main__":
    print("🚀 Running Self-Correcting Graph...\n")
    
    # We give it a prompt that is highly likely to cause a ZeroDivisionError on the first try
    query = "Write a python script that defines a `calculate_average(numbers)` function. Then, call it to print the average of an empty list: `[]`."
    
    print(f"User: {query}")
    
    # We set recursion_limit to 5 so it doesn't infinite loop if the LLM gets stuck
    result = app.invoke(
        {"messages": [HumanMessage(content=query)]}, 
        {"recursion_limit": 5}
    )
    
    print("\n📊 FINAL EVENT SUMMARY:")
    for i, m in enumerate(result["messages"]):
        role = "User" if isinstance(m, HumanMessage) else "AI"
        preview = m.content[:80].replace('\n', ' ')
        print(f"   {i+1}. [{role}] {preview}...")

"""
Session 4 — Step 2: The 'Delta' Pattern (Deltas vs. Globals)
=========================================================

The user asked: "We were already using a list. How is this different?"

CONCEPT: In Session 3, we manually edited a global list.
In Session 4, nodes return a 'Delta' (an update).
LangGraph's 'Annotated' State merges these updates automatically.

  DATA ENGINEER ANALOGY:
  - Session 3 = Overwriting a table in Excel.
  - Session 4 = Appending to a Log Table in a DB (The Ledger).
"""

import operator
from typing import Annotated, TypedDict, List
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END

# 1. THE REDUCER: This is the Magic!
# 'Annotated[List[str], operator.add]' tells LangGraph:
# "Whenever a node returns a list of messages, APPEND it to the existing list."
class GraphState(TypedDict):
    # This says: Any update to 'messages' should be ADDED to the previous state.
    messages: Annotated[List[str], operator.add]

# 2. Define the LLM Node
# Notice: This node does NOT 'append' to the list centrally.
# It just returns its OWN small update.
llm = ChatOllama(model="qwen3:8b", temperature=0)

def llm_node(state: GraphState):
    print("--- 📝 Node: Running AI Brain ---")
    query = state["messages"][-1] # Read the last message
    
    # We just return the update we want to merge
    response = llm.invoke(query)
    
    # We return a dict with the new message. 
    # LangGraph will run operator.add behind the scenes!
    return {"messages": [response.content]}

# 3. Build & Compile
workflow = StateGraph(GraphState)
workflow.add_node("brain_node", llm_node)
workflow.add_edge(START, "brain_node")
workflow.add_edge("brain_node", END)

app = workflow.compile()

# 4. Execution
print("🚀 Running LangGraph with Delta Updates...\n")

query = "Who won the World Series in 2023?"
initial_state = {"messages": [query]}

# Run the graph
result = app.invoke(initial_state)

print("\n📊 FINAL MESSAGES IN STATE:")
for i, m in enumerate(result["messages"]):
    print(f"   {i+1}. {m[:60]}...")

print("\n💡 OBSERVATION:")
print("In the code (Line 38), we didn't do 'state.messages.append()'.")
print("We just returned the new message, and LangGraph MERGED it.")
print("This prevents 'Side Effects' and makes parallel work easy!")

"""
Session 4 — Step 1: Nodes & State (The Flowchart)
================================================

CONCEPT: In LangGraph, we don't build a 'Chain'. We build a 'Graph'.
1. State: A dictionary that is passed between every step (The Memory).
2. Nodes: Functions that take the State, do work, and return an update.
3. Edges: The paths that connect the Nodes.

  DATA ENGINEER ANALOGY:
  - State = A Staging Table in a Data Warehouse.
  - Nodes = Transformation Tasks (dbt or SQL scripts).
  - Graph = The DAG that orchestrates them.
"""

from typing import TypedDict, List
from langgraph.graph import StateGraph, START, END

# 1. Define the 'State' (The shared memory)
# Every node in the graph will have access to this.
class GraphState(TypedDict):
    messages: List[str]
    user_name: str

# 2. Define the 'Nodes' (The workers)
def node_1_hello(state: GraphState):
    print("--- 📝 Node 1: Saying Hello ---")
    new_message = f"Hello {state['user_name']}!"
    # We return the NEW values to be merged into the state
    return {"messages": [new_message]}

def node_2_technical(state: GraphState):
    print("--- 📝 Node 2: Adding technical context ---")
    new_message = "Welcome to Session 4: LangGraph!"
    # We append to the messages list
    return {"messages": state["messages"] + [new_message]}

# 3. Build the Graph
# StateGraph(StateClass) tells the graph what data structure to use.
workflow = StateGraph(GraphState)

# Add our nodes
workflow.add_node("hello_node", node_1_hello)
workflow.add_node("tech_node", node_2_technical)

# Define the flow (The Edges)
workflow.add_edge(START, "hello_node")     # Start -> Node 1
workflow.add_edge("hello_node", "tech_node") # Node 1 -> Node 2
workflow.add_edge("tech_node", END)          # Node 2 -> End

# 4. Compile and Run
app = workflow.compile()

print("🚀 Running LangGraph Flowchart...\n")

initial_state = {"user_name": "Akshay", "messages": []}
result = app.invoke(initial_state)

print("\n📊 FINAL GRAPH STATE:")
for i, msg in enumerate(result["messages"]):
    print(f"   {i+1}. {msg}")

print("\n💡 OBSERVATION:")
print("Notice how Node 2 could read what Node 1 wrote.")
print("The 'State' is a shared bucket that flows through the graph.")

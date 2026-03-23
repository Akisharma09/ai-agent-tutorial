"""
Session 3 — Step 3: Tools & Function Calling (Giving the AI 'Hands')
===================================================================

CONCEPT: A 'Tool' is a Python function that we expose to the LLM.
The LLM doesn't 'run' the code; it returns a 'Tool Call' request,
which our code then executes.

  DATA ENGINEER ANALOGY:
  - Tool = An External API or a Stored Procedure.
  - bind_tools() = Granting 'EXECUTE' permissions to the LLM user.
"""

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage

# 1. Define a Tool
# The docstring is CRITICAL. The LLM uses it to decide when to call the tool.
@tool
def get_user_balance(user_id: str) -> str:
    """Returns the current balance of a given user ID."""
    # In a real app, this would be a SQL query:
    # SELECT balance FROM users WHERE id = user_id
    mock_db = {
        "akshay_123": "$2,500.00",
        "john_456": "$10.50"
    }
    return mock_db.get(user_id, "User not found.")

@tool
def process_refund(user_id: str, amount: float) -> str:
    """Processes a refund for a user. returns success or failure."""
    return f"✅ Successfully refunded ${amount} to user {user_id}."

# 2. Initialize the Model and BIND the tools
model = ChatOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    model="qwen3:8b",
    temperature=0
)

# This Step is Key: It tells the LLM: "Here are functions you can use."
model_with_tools = model.bind_tools([get_user_balance, process_refund])

# 3. Execution (The AI Decides!)
def run_interaction(query: str):
    print(f"\n❓ User: {query}")
    
    # Send the query to the model
    response = model_with_tools.invoke([HumanMessage(content=query)])
    
    # Check if the LLM wants to call a tool
    if response.tool_calls:
        print("🛠️ AI DECISION: Call Tool!")
        for tool_call in response.tool_calls:
            print(f"   👉 Tool: {tool_call['name']}")
            print(f"   👉 Args: {tool_call['args']}")
            
            # (Note: In a full Agent, we would execute this and send the result back.
            # For now, we are just seeing the DECISION.)
    else:
        print(f"🤖 AI Answer: {response.content}")

# Test 1: Asking for information that requires a tool
run_interaction("What is the balance for user akshay_123?")

# Test 2: Asking the AI to perform an action
run_interaction("Refund $50.00 to john_456.")

# Test 3: Normal conversation (No tool needed)
run_interaction("Who are you?")

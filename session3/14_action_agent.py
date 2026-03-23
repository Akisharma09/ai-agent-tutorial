"""
Session 3 — 🎯 CAPSTONE: The Action Agent (Closing the Loop)
=========================================================

CONCEPT: In this script, we 'Close the Loop'.
1. User asks a question.
2. AI decides to use a tool.
3. OUR PYTHON CODE runs the tool.
4. WE SEND THE RESULT BACK to the AI.
5. AI gives the final answer.

  DATA ENGINEER ANALOGY:
  - This is a 'Closed Loop Control System'.
  - AI = The Sensor/Brain.
  - Python = The Actuator/Hands.
"""

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage

# 1. Define the Tools
@tool
def get_user_balance(user_id: str) -> str:
    """Returns the current balance of a given user ID."""
    mock_db = {"akshay_123": "$2,500.00", "john_456": "$10.50"}
    return mock_db.get(user_id, "User not found.")

@tool
def process_refund(user_id: str, amount: float) -> str:
    """Processes a refund for a user."""
    return f"✅ Successfully refunded ${amount} to user {user_id}."

tools = [get_user_balance, process_refund]
tools_map = {t.name: t for t in tools} # A quick lookup map

# 2. Initialize the Model
model = ChatOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    model="qwen3:8b",
    temperature=0
).bind_tools(tools)

# 3. THE "CLOSED LOOP" LOGIC
def run_agent(query: str):
    print(f"\n❓ User: {query}")
    
    # Message History (very simple)
    messages = [HumanMessage(content=query)]
    
    # --- STEP A: The Decision ---
    response = model.invoke(messages)
    messages.append(response) # Keep the AI's decision in history
    
    if response.tool_calls:
        print("🛠️ AI: 'I need to use a tool...'")
        
        for tool_call in response.tool_calls:
            # --- STEP B: The Execution (Our Python code runs the function) ---
            print(f"   🏃 Running Tool: {tool_call['name']}...")
            selected_tool = tools_map[tool_call["name"]]
            tool_output = selected_tool.invoke(tool_call["args"]) # get_user_balance(user_id="akshay_123")
            
            # --- STEP C: Reporting Back (Send the result into history) ---
            messages.append(ToolMessage(
                content=str(tool_output),
                tool_call_id=tool_call["id"]
            ))
            print(f"   📬 Tool Result: {tool_output}")
            
        # --- STEP D: Final Answer (Ask the LLM again with the tool result) ---
        print("🤖 AI: 'Analyzing the result...'")
        final_response = model.invoke(messages)
        print(f"\n✅ FINAL ANSWER: {final_response.content}")
    else:
        print(f"\n🤖 FINAL ANSWER: {response.content}")

# ──────────────────────────────────────────────
# TEST THE LOOP
# ──────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀 Initializing Action Agent...")
    run_agent("What is the balance for user akshay_123?")
    print("-" * 30)
    run_agent("Refund $50 to john_456.")

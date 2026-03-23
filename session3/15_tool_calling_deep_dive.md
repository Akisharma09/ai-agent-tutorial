# 🧠 The Tool Calling Handshake (Deep Dive)

A common point of confusion is: *"How does the AI actually run my Python function?"*

The truth is: **The AI doesn't run it. YOU do.**

---

## The 3-Act Structure of an AI Agent

### Act 1: The AI "Request" (The Intelligence)
- The User asks: *"What is my balance?"*
- The LLM looks at your docstrings and says: *"Aha! I need `get_user_balance` with `user_id='akshay_123'`."*
- **Result**: The LLM sends a **JSON Message** back to your Python script. It stops there. It has **NOT** called the function yet.

### Act 2: The "Dispatcher" (The Execution)
- Your Python script (`14_action_agent.py`) receives the JSON message.
- It sees the name `"get_user_balance"`.
- **Your Code** looks up the function in your memory and runs it:
  ```python
  # This is where the ACTUAL Python execution happens!
  result = get_user_balance(user_id='akshay_123') 
  ```
- **Result**: You now have a string: `"$2,500.00"`.

### Act 3: The "Feedback" (The Loop)
- Your Python script sends this result **BACK** to the LLM. 
- You are basically saying: *"Hey LLM, I ran that function you asked for. The answer is $2,500.00."*
- The LLM reads that result and generates the final human answer: *"Your balance is $2,500.00."*

---

## Why this is so important?
Because the LLM is just a **"Reasoning Engine"**. It's like a genius trapped in a room with no internet. 
- The genius (LLM) can tell you: *"I need to check the database."*
- **YOU** (the Python script) are the clerk who goes into the archives, finds the data, and slides it under the door to the genius.
- The genius (LLM) then uses that data to give the final answer.

### Line-by-Line in `14_action_agent.py`:
- **Line 57**: The LLM makes the decision (`response = model.invoke()`).
- **Line 66**: **YOU** (Python) run the actual tool (`tool_output = selected_tool.invoke()`).
- **Line 77**: **YOU** (Python) send the info back to the LLM (`final_response = model.invoke()`).

"""
Session 1 — Step 2: Conversations & Roles
==========================================

CONCEPT: LLMs support 3 ROLES in a conversation:

  ┌──────────────┬─────────────────────────────────────────────┐
  │ Role         │ What it does                                │
  ├──────────────┼─────────────────────────────────────────────┤
  │ system       │ Sets personality/rules (like a config file) │
  │ user         │ Your input (the question/request)           │
  │ assistant    │ LLM's response (its reply)                  │
  └──────────────┴─────────────────────────────────────────────┘

  DATA ENGINEER ANALOGY:
  - system    = Your dbt project's dbt_project.yml (global config)
  - user      = The SQL query you write
  - assistant = The query result

  The conversation is STATELESS — the LLM doesn't remember past calls.
  You must send the FULL history each time (like a REST API, not a DB session).
"""

from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

# ──────────────────────────────────────────────
# METHOD 1: System message + single turn
# ──────────────────────────────────────────────
response = client.chat.completions.create(
    model="qwen3:8b",
    messages=[
        {
            "role": "system",
            "content": (
                "You are a senior data engineer who explains concepts using SQL and "
                "data pipeline analogies. Keep answers under 3 sentences."
            ),
        },
        {
            "role": "user", 
            "content": "What is an embedding?"
        },
    ],
)

print("🎯 With system prompt:")
print(response.choices[0].message.content)

# ──────────────────────────────────────────────
# METHOD 2: Multi-turn chat (simulates memory)
# ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("💬 Multi-turn Chat Demo:")
print("=" * 60)

# We manually maintain the conversation history — the LLM is stateless!
system_msg = {
    "role": "system",
    "content": (
        "You are a senior data engineer who explains concepts using SQL and "
        "data pipeline analogies. Keep answers under 3 sentences."
    ),
}

history = [system_msg]

# Turn 1
history.append({"role": "user", "content": "What is a vector database?"})
resp1 = client.chat.completions.create(model="qwen3:8b", messages=history)
reply1 = resp1.choices[0].message.content
history.append({"role": "assistant", "content": reply1})
print(f"\nYou:  What is a vector database?")
print(f"Bot:  {reply1}")

# Turn 2 — the model "remembers" turn 1 because WE send the full history
history.append({"role": "user", "content": "How is it different from Snowflake?"})
resp2 = client.chat.completions.create(model="qwen3:8b", messages=history)
reply2 = resp2.choices[0].message.content
history.append({"role": "assistant", "content": reply2})
print(f"\nYou:  How is it different from Snowflake?")
print(f"Bot:  {reply2}")

# Turn 3 — prove it remembers context
history.append({"role": "user", "content": "Give me a one-line summary of everything we discussed."})
resp3 = client.chat.completions.create(model="qwen3:8b", messages=history)
reply3 = resp3.choices[0].message.content
history.append({"role": "assistant", "content": reply3})
print(f"\nYou:  Give me a one-line summary of everything we discussed.")
print(f"Bot:  {reply3}")

# ──────────────────────────────────────────────
# PEEK BEHIND THE CURTAIN: This is what gets sent each time
# ──────────────────────────────────────────────
print("\n📦 Full conversation history (what's sent with every API call):")
for msg in history:
    text = msg["content"][:80]
    print(f"  [{msg['role']:>9}]: {text}...")

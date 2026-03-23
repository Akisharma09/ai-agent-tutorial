"""
Session 1 — Step 5: 🎯 MINI-PROJECT — SQL Assistant CLI
=========================================================

Let's build something real! A CLI tool that:
1. Takes a natural language question about SQL/data engineering
2. Generates a SQL query (Snowflake dialect)
3. Explains the query step by step

This is your first "agent" — it uses structured output to
return both code AND explanation, just like a real AI assistant.
"""

from openai import OpenAI
import json
import re

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

# ──────────────────────────────────────────────
# Define our "agent" config
# ──────────────────────────────────────────────
SYSTEM_PROMPT = """You are a SQL expert assistant. When given a question, respond ONLY with
a JSON object (no markdown, no explanation outside JSON) with these exact fields:
{
  "sql": "the SQL query in Snowflake dialect",
  "explanation": ["step 1...", "step 2...", "step 3..."],
  "optimization_tips": ["tip 1...", "tip 2..."],
  "difficulty": "simple|moderate|complex"
}
Assume a typical e-commerce schema with tables:
customers(id, name, email, created_at),
orders(id, customer_id, total_amount, status, created_at),
products(id, product_name, category_id, price),
order_items(id, order_id, product_id, quantity, unit_price),
categories(id, name)."""


def ask_sql_assistant(question: str) -> None:
    """Send a question and display the structured response."""
    print(f"\n{'='*60}")
    print(f"❓ Question: {question}")
    print(f"{'='*60}")

    response = client.chat.completions.create(
        model="qwen3:8b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        response_format={"type": "json_object"},
        temperature=0,
    )

    raw = response.choices[0].message.content or ""
    # Strip thinking tags if present
    clean_json = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
    
    try:
        result = json.loads(clean_json)
    except json.JSONDecodeError:
        print(f"⚠️  Model returned non-JSON. Raw output length: {len(raw)}")
        print(f"Raw snippet: {raw[:200]}...")
        return

    # Display SQL
    print(f"\n📝 SQL Query:")
    print(f"```sql")
    print(result.get("sql", "N/A"))
    print(f"```")

    # Display explanation
    print(f"\n📖 Explanation:")
    for i, step in enumerate(result.get("explanation", []), 1):
        print(f"   {i}. {step}")

    # Display optimization tips
    if result.get("optimization_tips"):
        print(f"\n⚡ Optimization Tips:")
        for tip in result["optimization_tips"]:
            print(f"   • {tip}")

    print(f"\n   Difficulty: {result.get('difficulty', 'N/A')}")
    print(f"   Tokens used: {response.usage.total_tokens}")


# ──────────────────────────────────────────────
# Run it! Try some questions
# ──────────────────────────────────────────────
if __name__ == "__main__":
    demo_questions = [
        "Find the top 10 customers by total spend in the last 90 days",
        "What percentage of orders contain more than 3 items?",
    ]

    for q in demo_questions:
        ask_sql_assistant(q)

    # Interactive mode
    print("\n\n🎮 Interactive Mode (type 'quit' to exit)")
    print("-" * 40)
    while True:
        user_input = input("\n❓ Ask a SQL question: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("👋 Goodbye!")
            break
        if user_input:
            ask_sql_assistant(user_input)

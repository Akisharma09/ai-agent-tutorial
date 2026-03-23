"""
Session 1 — Step 4: Structured Output (JSON mode)
===================================================

CONCEPT: LLMs can return structured data, not just free text.
This is HUGE for data engineers — you can make the LLM output
clean JSON that you can parse, validate, and load into tables.

  DATA ENGINEER ANALOGY:
  - Free text output = messy CSV with no schema
  - Structured output = Parquet with a strict schema

  This is how agents work: the LLM returns structured "actions"
  that code can interpret (we'll see this in LangGraph later).
"""

from openai import OpenAI
import json
import re

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

# ──────────────────────────────────────────────
# METHOD 1: Ask nicely for JSON (simple but fragile)
# ──────────────────────────────────────────────
response = client.chat.completions.create(
    model="qwen3:8b",
    messages=[
        {
            "role": "user",
            "content": """Analyze this SQL query and return a JSON object with these fields:
            - tables: list of table names referenced
            - operation: SELECT, INSERT, UPDATE, or DELETE
            - has_join: true/false
            - complexity: "simple", "moderate", or "complex"

            SQL: SELECT o.order_id, c.name, p.product_name
                 FROM orders o
                 JOIN customers c ON o.customer_id = c.id
                 JOIN products p ON o.product_id = p.id
                 WHERE o.created_at > '2024-01-01'

            Return ONLY valid JSON, no markdown, no explanation.""",
        }
    ],
    temperature=0,
)

print("📋 Method 1 — Ask for JSON:")
raw = response.choices[0].message.content or ""
# Strip thinking tags if present
clean_json = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
print(f"Raw Output (first 100 chars): {raw[:100]}...")

try:
    parsed = json.loads(clean_json)
    print(f"\n✅ Parsed successfully!")
    print(f"   Tables: {parsed.get('tables')}")
    print(f"   Operation: {parsed.get('operation')}")
except json.JSONDecodeError:
    print("❌ Failed to parse! Model output non-JSON text.")


# ──────────────────────────────────────────────
# METHOD 2: Use JSON mode (reliable!)
# ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("📋 Method 2 — JSON mode (structured output):")
print("=" * 60)

response2 = client.chat.completions.create(
    model="qwen3:8b",
    messages=[
        {
            "role": "system",
            "content": "You are a SQL analyzer. Always respond with valid JSON only.",
        },
        {
            "role": "user",
            "content": """Analyze this SQL query and return a JSON object with fields:
            tables (array of strings), operation (string), has_join (boolean), complexity (string).

            SQL: SELECT o.order_id, c.name FROM orders o JOIN customers c ON o.customer_id = c.id
            WHERE o.created_at > '2024-01-01'""",
        },
    ],
    response_format={"type": "json_object"},  # Forces valid JSON output!
    temperature=0,
)

raw2 = response2.choices[0].message.content or ""
# Even with json_object mode, some models might prepend thinking
clean_json2 = re.sub(r"<think>.*?</think>", "", raw2, flags=re.DOTALL).strip()

parsed2 = json.loads(clean_json2)
print(json.dumps(parsed2, indent=2))
print(f"\n✅ JSON mode forces the model to follow a structure!")
print(f"   This is the 'API' between your LLM and your Python code.")



# ──────────────────────────────────────────────
# METHOD 3: The "Hierarchy of Constraints" Test 🧪
# ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("📋 Method 3 — JSON Mode vs. XML Prompt (The Paradox Test)")
print("=" * 60)

response3 = client.chat.completions.create(
    model="qwen3:8b",
    messages=[
        {
            "role": "system",
            "content": "You are a SQL analyzer. Always respond with valid JSON only.",
        },
        {
            "role": "user",
            "content": """Analyze this SQL query and return a XML object with fields:
            tables, operation, has_join, complexity.

            SQL: SELECT o.order_id, c.name FROM orders o JOIN customers c ON o.customer_id = c.id
            WHERE o.created_at > '2024-01-01'""",
        },
    ],
    response_format={"type": "json_object"},  # The "Hard" Constraint
    temperature=0,
)

raw3 = response3.choices[0].message.content or ""
clean_json3 = re.sub(r"<think>.*?</think>", "", raw3, flags=re.DOTALL).strip()

parsed3 = json.loads(clean_json3)
print(json.dumps(parsed3, indent=2))

print("\n💡 KEY DISCOVERY:")
print("Even though we asked for XML in the prompt, the model returned JSON!")
print("This proves that API parameters (response_format) act as 'Hard Constraints'")
print("that overrule the 'Soft Constraints' (the text in your prompt).")
print("This is the secret to building bulletproof automation pipelines. 🎯")
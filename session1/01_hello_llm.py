"""
Session 1 — Step 1: Your First LLM API Call
============================================

CONCEPT: An LLM is just a function:
    f(text_in) → text_out

Think of it like a SQL function, but instead of:
    SELECT my_function('input') → 'output'

You do:
    llm.generate('What is Snowflake?') → 'Snowflake is a cloud data warehouse...'

Key terms:
  - PROMPT:       The input text you send (like a SQL query)
  - COMPLETION:   The output text you get back (like query results)
  - TOKEN:        A chunk of text (~4 chars). LLMs think in tokens, not words.
  - TEMPERATURE:  Randomness dial (0 = deterministic, 1 = creative)
  - MODEL:        Which LLM brain to use (qwen3:8b running locally via Ollama)

WHY OPENAI SDK + OLLAMA?
  Ollama exposes an OpenAI-compatible API at http://localhost:11434.
  This means you learn the industry-standard OpenAI SDK, but run
  models locally for FREE with zero rate limits. When you're ready
  for cloud, just change the base_url and api_key — code stays the same!
"""

from openai import OpenAI

# ──────────────────────────────────────────────
# STEP 1: Create a client pointing to local Ollama
# ──────────────────────────────────────────────
# Ollama runs at localhost:11434 and speaks the OpenAI protocol.
# No API key needed! (we pass "ollama" as a dummy value)
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",  # Required by SDK but Ollama ignores it
)

# ──────────────────────────────────────────────
# STEP 2: Your first LLM call — dead simple
# ──────────────────────────────────────────────
response = client.chat.completions.create(
    model="qwen3:8b",  # Your local model
    messages=[
        {"role": "user", "content": "Explain what a data warehouse is in 2 sentences."}
    ],
)

print("=" * 60)
print("🤖 LLM Response:")
print("=" * 60)
print(response.choices[0].message.content)

# ──────────────────────────────────────────────
# STEP 3: Check token usage (like checking query cost)
# ──────────────────────────────────────────────
print(f"\n📊 Token Usage:")
print(f"   Input tokens:  {response.usage.prompt_tokens}")
print(f"   Output tokens: {response.usage.completion_tokens}")
print(f"   Total tokens:  {response.usage.total_tokens}")

# ──────────────────────────────────────────────
# WHY THIS MATTERS:
# ──────────────────────────────────────────────
# Tokens = cost (on cloud APIs). Just like Snowflake credits.
#   GPT-4o:       ~$2.50 per 1M input tokens
#   Ollama local: $0.00 forever!
# Always monitor your token usage.
#
# BONUS: This exact same code works with OpenAI — just change:
#   client = OpenAI(api_key="sk-...")   # removes base_url
#   model = "gpt-4o"                    # changes model name
# Everything else stays identical!

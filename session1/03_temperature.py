"""
Session 1 — Step 3: Temperature & Generation Config
=====================================================

CONCEPT: Temperature controls randomness.

  ┌─────────────┬──────────────────────────────────────────┐
  │ Temperature │ Behavior                                 │
  ├─────────────┼──────────────────────────────────────────┤
  │ 0.0         │ Deterministic (same input = same output) │
  │ 0.3-0.5     │ Slight variation (good for most tasks)   │
  │ 0.7-1.0     │ Creative, diverse outputs                │
  │ 1.5-2.0     │ Wild, chaotic, often nonsensical         │
  └─────────────┴──────────────────────────────────────────┘

  DATA ENGINEER ANALOGY:
  Think of temperature like SAMPLE() in SQL:
    - temp=0 → SELECT TOP 1 ... ORDER BY score DESC  (always picks the best)
    - temp=1 → SELECT ... ORDER BY RANDOM()           (picks randomly)
"""

from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

prompt = "Name one creative use of Snowflake that nobody talks about."

# ──────────────────────────────────────────────
# Compare different temperatures
# ──────────────────────────────────────────────
for temp in [0.0, 0.5, 1.0, 1.5]:
    response = client.chat.completions.create(
        model="qwen3:8b",
        messages=[{"role": "user", "content": prompt}],
        temperature=temp,
        max_tokens=2000,  # qwen3 uses tokens to "think" first
    )
    raw = response.choices[0].message.content or ""

    # Split out the thinking vs the actual answer
    import re
    think_match = re.search(r"<think>(.*?)</think>", raw, flags=re.DOTALL)
    answer = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()

    print(f"🌡️  temp={temp}:")
    if think_match:
        thinking = think_match.group(1).strip()
        print(f"   🧠 Thinking: {thinking[:150]}...")
    print(f"   💬 Answer:   {answer[:200]}")
    print(f"   📊 Tokens:   {response.usage.total_tokens}")
    print()

# ──────────────────────────────────────────────
# NOTE: Detailed learning notes on LLM internals have been moved to:
# ../LEARNING_NOTES.md
# ──────────────────────────────────────────────

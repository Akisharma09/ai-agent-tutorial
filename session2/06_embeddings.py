"""
Session 2 — Step 1: Embeddings (Vectorized Text)
==============================================

CONCEPT: Embeddings are the "math" version of meaning.
An Embedding Model takes text and returns a fixed-length array of floats.

  ┌───────────────┐      ┌─────────────────┐      ┌──────────────────────────┐
  │ "Data Arch"  │ ───▶ │ Embedding Model │ ───▶ │ [0.12, -0.45, 0.89, ...] │
  └───────────────┘      └─────────────────┘      └──────────────────────────┘

  DATA ENGINEER ANALOGY:
  - Text = Raw Unstructured Data
  - Embedding = A HASH (but instead of a collision-resistant hash, 
               it's a "meaning-preserving" hash).
               
  If two sentences mean the same thing, their vectors will be 
  "close" to each other in 4096-dimensional space.
"""

from openai import OpenAI
import numpy as np

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

def get_embedding(text):
    # Ollama has a dedicated embeddings endpoint
    response = client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding

# ──────────────────────────────────────────────
# 1. Compare three sentences
# ──────────────────────────────────────────────
# Note: nomic-embed-text is a common, fast embedding model for Ollama
# If you don't have it, run: ollama pull nomic-embed-text

sentences = [
    "Snowflake is a cloud data warehouse.",
    "Databricks is a unified data analytics platform.",
    "I love eating pizza on Fridays."
]

print("📊 Generating embeddings...")
vec1 = get_embedding(sentences[0])
vec2 = get_embedding(sentences[1])
vec3 = get_embedding(sentences[2])

print(f"✅ Vector size: {len(vec1)} floats")
print(f"✅ Preview (first 5 values): {vec1[:5]}")

# ──────────────────────────────────────────────
# 2. Similarity (The Magic Sauce)
# ──────────────────────────────────────────────
def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

sim_1_2 = cosine_similarity(vec1, vec2)
sim_1_3 = cosine_similarity(vec1, vec3)

print("\n📈 Similarity Scores (Higher is closer):")
print(f"   - 'Data Warehouse' vs 'Data Analytics': {sim_1_2:.4f}")
print(f"   - 'Data Warehouse' vs 'Eating Pizza':   {sim_1_3:.4f}")

print("\n💡 OBSERVATION:")
print("The first two are both about data platforms, so their similarity is high.")
print("The third is unrelated, so its similarity is much lower.")
print("This is exactly how RAG works: we search for vectors that are 'close' to your question!")

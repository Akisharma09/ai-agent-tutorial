"""
Session 2 — Step 2: Vector Stores (The Staging Area)
===================================================

CONCEPT: A Vector Store is a database designed to index and query vectors.
In RAG, we don't search for text; we search for the "nearest vectors".

  DATA ENGINEER ANALOGY:
  - ChromaDB = A Specialized Table with an HNSW index (for fast vector search).
  - SQL Search = `WHERE column = 'value'` (Exact)
  - Vector Search = `ORDER BY distance(embedding, query_embedding) LIMIT 5` (Fuzzy)

We'll use ChromaDB — a popular, open-source vector database that runs entirely in-memory or locally.
"""

import chromadb
from openai import OpenAI

# Initialize our RAG components
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
db_client = chromadb.Client()  # In-memory transient database

# 1. Create a "Collection" (Think of this as a table in SQL)
# We call it 'documentation'
collection = db_client.get_or_create_collection(name="documentation")

def get_embedding(text):
    response = client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding

# ──────────────────────────────────────────────
# 2. SEED THE DATABASE (INSERT data)
# ──────────────────────────────────────────────
# Let's add some "internal documentation" about Snowflake
docs = [
    "Snowflake accounts can be optimized using auto-clustering.",
    "Data sharing in Snowflake allows multi-account access without moving data.",
    "Snowpark provides a Python API for data engineering in Snowflake.",
    "I like to go for a run in the morning to stay active.",
    "Snowflake gives connector to python, which can help load data using stages"
]

print("📦 Indexing documents into ChromaDB...")
for i, text in enumerate(docs):
    embedding = get_embedding(text)
    collection.add(
        ids=[f"id_{i}"],
        embeddings=[embedding],
        documents=[text],
        metadatas=[{"source": "snowflake_docs"}]
    )

print(f"✅ Indexed {len(docs)} documents.")

# ──────────────────────────────────────────────
# 3. SEARCH THE DATABASE (QUERY data)
# ──────────────────────────────────────────────
query = "How do I share data in Snowflake?"
print(f"\n❓ Question: {query}")

# First, turn the question into a vector (same way as docs!)
query_embedding = get_embedding(query)

# Now, find the 'nearest neighbors' in the vector space
results = collection.query(
    query_embeddings=[query_embedding],
    n_results=2  # Give me the TOP 2 most similar results
)

print("\n🔍 Search Results (Top 2 matches):")
for i in range(len(results['documents'][0])):
    doc = results['documents'][0][i]
    dist = results['distances'][0][i]  # Lower distance means more similar!
    print(f"   Match {i+1}: {doc} (Distance: {dist:.4f})")

print("\n💡 OBSERVATION (THE DISTANCE RULE):")
print("In most vector databases like ChromaDB, we measure DISTANCE, not Similarity.")
print("  - Distance 0.0 = Identical Meaning")
print("  - Distance 1.0+ = Unrelated Meaning")
print("RULE: Lower Distance is BETTER (it means the vectors are closer).")

print("\nWhy 'Morning run' was skipped with n_results=2:")
print("  1. Data Sharing (Dist: ~0.36)  <-- Closest match")
print("  2. Snowpark (Dist: ~0.60)      <-- 2nd closest match")
print("  3. Morning Run (Dist: ~1.20)   <-- Very far away!")
print("\nThis is the 'Retrieval' part of RAG — filtering for context.")

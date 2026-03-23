"""
Session 2 — Step 3: The Full RAG Loop (Retriever + Generator)
============================================================

CONCEPT: RAG is a 3-step pipeline:
1. RETRIEVE: Find the most relevant documents from the Vector Store.
2. AUGMENT: "Stuff" those documents into the System Prompt.
3. GENERATE: Ask the LLM to answer using ONLY that context.

🛡️ THE TWO LAYERS OF RAG SECURITY (Avoiding Hallucinations)
---------------------------------------------------------
1. LAYER 1: HARD FILTER (The Math)
   We set a 'Distance Threshold'. If the document is too far away (e.g., > 0.5), 
   we don't even let the LLM see it. This is "Search-level" security.

2. LAYER 2: SOFT FILTER (The Reasoning)
   We tell the LLM: "If the context doesn't answer the question, say you don't know."
   Even if one 'weak' match gets through the math, the LLM's brain catches it.
"""

import chromadb
from openai import OpenAI
import re

# Initialize our RAG components
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
db_client = chromadb.Client()
collection = db_client.get_or_create_collection(name="project_knowledge")

def get_embedding(text):
    response = client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding

# ──────────────────────────────────────────────
# 1. SETUP: Index some "Private" data
# ──────────────────────────────────────────────
private_data = [
    "Project 'Antigravity' is a secret internal initiative to build agentic AI.",
    "The budget for Project Antigravity is $2.5 million for Q3 2024.",
    "The lead engineer for Antigravity is Akshay Sharma.",
    "Company holiday: Friday is a day off for everyone."
]

print("📦 Indexing private internal data...")
for i, text in enumerate(private_data):
    collection.add(
        ids=[f"id_{i}"],
        embeddings=[get_embedding(text)],
        documents=[text]
    )

# ──────────────────────────────────────────────
# METHOD A: Standard RAG (Retrieve Top N)
# ──────────────────────────────────────────────
def ask_standard_rag(question: str):
    print(f"\n[METHOD A] Standard RAG (Top 2 results)")
    print(f"❓ Question: {question}")
    
    results = collection.query(query_embeddings=[get_embedding(question)], n_results=2)
    context = "\n".join(results['documents'][0])
    
    for i, doc in enumerate(results['documents'][0]):
        dist = results['distances'][0][i]
        print(f"   - Match {i+1}: {doc[:50]}... (Dist: {dist:.4f})")
    
    response = generate_answer(question, context)
    print(f"🤖 AI Answer: {response}")

# ──────────────────────────────────────────────
# METHOD B: Thresholded RAG (Retrieve + Hard Math Filter)
# ──────────────────────────────────────────────
def ask_threshold_rag(question: str, threshold: float = 0.5):
    print(f"\n[METHOD B] Thresholded RAG (Dist < {threshold})")
    print(f"❓ Question: {question}")
    
    results = collection.query(query_embeddings=[get_embedding(question)], n_results=5)
    
    context_list = []
    for i in range(len(results['documents'][0])):
        doc = results['documents'][0][i]
        dist = results['distances'][0][i]
        
        if dist < threshold:
            print(f"   ✅ KEEP: {doc[:50]}... (Dist: {dist:.4f})")
            context_list.append(doc)
        else:
            print(f"   ❌ SKIP: {doc[:50]}... (Dist: {dist:.4f} too high)")
    
    context = "\n".join(context_list)
    if not context:
        print("   ⚠️  No context passed the math filter! Sending EMPTY context to LLM.")

    response = generate_answer(question, context)
    print(f"🤖 AI Answer: {response}")

def generate_answer(question, context):
    SYSTEM_PROMPT = f"""Use the following context to answer. If not there, say you don't know.
    CONTEXT:
    {context}"""
    
    res = client.chat.completions.create(
        model="qwen3:8b",
        messages=[{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": question}],
        temperature=0
    )
    answer = res.choices[0].message.content or ""
    return re.sub(r"<think>.*?</think>", "", answer, flags=re.DOTALL).strip()

# ──────────────────────────────────────────────
# RUN THE COMPARISON
# ──────────────────────────────────────────────
if __name__ == "__main__":
    q1 = "Who is the lead for Antigravity?"
    q2 = "Who is the company CEO?"
    
    print("\n" + "="*60)
    print("TEST 1: SENSITIVE DATA (Project Lead)")
    print("="*60)
    ask_standard_rag(q1)
    ask_threshold_rag(q1)

    print("\n" + "="*60)
    print("TEST 2: OUT-OF-BOUNDS DATA (Company CEO)")
    print("="*60)
    ask_standard_rag(q2)
    ask_threshold_rag(q2)

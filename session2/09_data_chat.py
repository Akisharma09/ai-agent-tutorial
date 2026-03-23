"""
Session 2 — 🎯 FINAL CHALLENGE: Chat with your Data
===================================================

This script combines everything you've learned in Session 2:
1. Load a file (any .txt file)
2. Chunk the text (so it stays within context limits)
3. Index the chunks into ChromaDB
4. Enter an interactive loop where the LLM answers using your file!

  DATA ENGINEER ANALOGY:
  - This is a full ETL pipeline:
    RAW FILE (Source) -> CHUNKING (Transformation) -> CHROMADB (Staging) -> RAG (Reporting)
"""

import chromadb
from openai import OpenAI
import os
import re

# Components
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
db_client = chromadb.Client()
collection = db_client.get_or_create_collection(name="document_chat")

def get_embedding(text):
    return client.embeddings.create(model="nomic-embed-text", input=text).data[0].embedding

def chunk_text(text, chunk_size=500):
    """Simple character-based chunking."""
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

def index_document(file_path):
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    print(f"📄 Processing document: {file_path}...")
    chunks = chunk_text(content)
    
    print(f"📦 Indexing {len(chunks)} chunks into ChromaDB...")
    for i, chunk in enumerate(chunks):
        collection.add(
            ids=[f"chunk_{i}"],
            embeddings=[get_embedding(chunk)],
            documents=[chunk]
        )
    print("✅ Indexing complete!")

def chat_with_docs():
    THRESHOLD = 0.9  # Increased from 0.5 for better recall
    
    print("\n" + "="*50)
    print("🤖 DOCUMENT CHATBOT (Type 'q' to quit)")
    print("="*50)
    
    while True:
        query = input("\n❓ Ask about your document: ").strip()
        if query.lower() in ('q', 'quit', 'exit'):
            break
            
        # 1. Retrieve
        results = collection.query(query_embeddings=[get_embedding(query)], n_results=5)
        
        context_list = []
        print("\n🔍 Retrieval Debug:")
        for i in range(len(results['documents'][0])):
            doc = results['documents'][0][i]
            dist = results['distances'][0][i]
            
            if dist < THRESHOLD:
                print(f"   ✅ KEEP: {doc[:40]}... (Dist: {dist:.4f})")
                context_list.append(doc)
            else:
                print(f"   ❌ SKIP: {doc[:40]}... (Dist: {dist:.4f})")
        
        context = "\n".join(context_list)
        
        # 2. Generate
        prompt = f"Use the context to answer. If not found, say you don't know.\n\nCONTEXT:\n{context}"
        
        res = client.chat.completions.create(
            model="qwen3:8b",
            messages=[{"role": "system", "content": prompt}, {"role": "user", "content": query}],
            temperature=0
        )
        
        ans = res.choices[0].message.content or ""
        ans = re.sub(r"<think>.*?</think>", "", ans, flags=re.DOTALL).strip()
        
        print(f"\n💡 Found {len(context_list)} relevant chunks.")
        print(f"🤖 AI Answer:\n{ans}")

# ──────────────────────────────────────────────
# RUN IT: Let's index your LEARNING_NOTES.md!
# ──────────────────────────────────────────────
if __name__ == "__main__":
    notes_path = "/Users/akshaysharma/Desktop/projects/ai-agent-tutorial/LEARNING_NOTES.md"
    index_document(notes_path)
    chat_with_docs()

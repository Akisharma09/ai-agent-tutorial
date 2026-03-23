"""
Session 3 — Step 2: Modern RAG with LangChain (LCELE Pattern)
============================================================

CONCEPT: Instead of using "Black Box" functions like 'create_retrieval_chain',
we use LCEL (LangChain Expression Language) to build our own RAG pipeline.

🔍 THE PIPELINE:
   (Retriever + Input) | Prompt | LLM | Parser

  DATA ENGINEER ANALOGY:
  - This is a 'Composable DAG' (Direct Acyclic Graph).
  - You control every stage of the ETL flow.
"""

from langchain_community.embeddings import OllamaEmbeddings
from langchain_openai import ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# 1. Initialize Components
# We use ChatOpenAI for the LLM because qwen3 is fine with the OpenAI schema.
llm = ChatOpenAI(base_url="http://localhost:11434/v1", api_key="ollama", model="qwen3:8b", temperature=0)

# But for Embeddings, we use the literal 'OllamaEmbeddings' to avoid input-type mismatches.
embeddings = OllamaEmbeddings(
    base_url="http://localhost:11434",
    model="nomic-embed-text"
)

# 2. Setup Vector Store (Chroma)
texts = [
    "Snowflake supports Snowflake-managed icebergs for open data formats.",
    "Dynamic Tables in Snowflake simplify incremental data processing.",
    "The lead developer of this tutorial is Akshay Sharma."
]

vectorstore = Chroma.from_texts(
    texts=texts,
    embedding=embeddings,
    collection_name="tutorial_docs"
)

retriever = vectorstore.as_retriever(search_kwargs={"k": 2})

# 3. Define the Prompt
template = """Answer the question based ONLY on the following context:
{context}

Question: {question}
"""
prompt = ChatPromptTemplate.from_template(template)

# 4. EXPLAINING THE "MODERN" RAG CHAIN (LCELE)
# This replaces 'create_retrieval_chain' entirely.
#
# How it works:
# 1. We start with a dict: {"context": <retriever>, "question": RunnablePassthrough()}
# 2. The retriever runs and fills 'context' with text chunks.
# 3. 'question' stays as the user's input.
# 4. The whole dict is passed to the 'prompt' | 'llm' | 'parser'.

rag_chain = (
    {"context": retriever, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

# 5. Execution
print("🛡️ Running Modern LangChain RAG (LCELE)...\n")

query = "How do I process data incrementally in Snowflake?"
print(f"❓ Query: {query}")

# Because we're using LCELE, the response is just the string answer!
response = rag_chain.invoke(query)

print(f"\n🤖 Answer: {response}\n")

print("💡 OBSERVATION:")
print("We switched to the 'Modern' LCEL pattern (prompt | llm | parser).")
print("This is more robust, modular, and works even if legacy modules are missing!")

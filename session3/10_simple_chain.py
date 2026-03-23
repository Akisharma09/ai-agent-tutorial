"""
Session 3 — Step 1: Simple Chains (LCELE & Prompts)
=================================================

CONCEPT: LangChain Expression Language (LCEL) uses the Pipe operator (|)
to chain components together like a Unix pipeline.

  DATA ENGINEER ANALOGY:
  - LCEL = A Data Pipeline (Airflow or dbt dag).
  - PromptTemplate = A SQL Template (Jinja).
  - Chain = The orchestrated execution of that template.
"""

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Initialize the Model
# We use ChatOpenAI because Ollama is 100% compatible with the OpenAI API.
model = ChatOpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama", # Required but ignored by Ollama
    model="qwen3:8b",
    temperature=0
)

# 2. Define a Prompt Template
# Instead of manual dicts, we use placeholders like {topic}.
prompt = ChatPromptTemplate.from_template(
    "You are a helpful assistant. Tell me a 1-sentence technical fact about {topic}."
)

# 3. Define the Chain (The "Pipe" syntax)
# This is the "Magic": Prompt -> Model -> Parser
chain = prompt | model | StrOutputParser()

# 4. Invoke the Chain
# We pass a dictionary of variables, and LangChain handles the rest!
topics = ["Snowflake", "Vector Databases", "LangChain"]

print("⛓️ Running LangChain LCELE Pipeline...\n")

for t in topics:
    # .invoke() starts the execution
    response = chain.invoke({"topic": t})
    print(f"🔹 Topic: {t}")
    print(f"🤖 Answer: {response}\n")

print("💡 OBSERVATION:")
print("Notice how clean the code is compared to Session 1.")
print("We didn't have to manually strip <think> tags or manage message lists.")
print("The 'StrOutputParser' handles the messy LLM response for us.")

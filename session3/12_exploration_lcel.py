"""
Session 3 — Exploration: LCEL Dictionaries & Passthroughs
==========================================================

CONCEPT: Think of LCEL as a "Dataflow Graph".
A Dictionary {} in a chain is a 'Parallel Fork'.
It takes one input and splits it into multiple paths.

  MATH ANALOGY:
  Input (X) ───▶ { "original": PassThrough(X), "square": Square(X) }
"""

from langchain_core.runnables import RunnablePassthrough, RunnableLambda, RunnableParallel

# 1. Define a "Tool" (A simple function)
# Imagine this is our 'Retriever'
def square_it(n: int):
    return n * n

# 2. Build a "Mathematical Chain"
# We wrap the dictionary in RunnableParallel to give it an .invoke() method!
chain = RunnableParallel({
    "original": RunnablePassthrough(), # Just pass the input through
    "squared": RunnableLambda(square_it) # Apply a function to the input
})

# 3. Execution
number = 10
print(f"🔢 Input: {number}")

# When we invoke, both branches run in parallel.
result = chain.invoke(number)

print(f"📦 Result Object: {result}")
print(f"   - The 'original' key holds: {result['original']}")
print(f"   - The 'squared' key holds:  {result['squared']}")

print("\n" + "="*50)
print("💡 WHY DO WE DO THIS IN RAG?")
print("="*50)
print("In RAG, we have:")
print("{ 'context': retriever, 'question': RunnablePassthrough() }")
print("\n1. The 'retriever' is the 'Square' (it transforms the input into documents).")
print("2. The 'RunnablePassthrough' is the 'Original' (it keeps the user question).")
print("\nWe need BOTH to feed the final Prompt Template!")

"""
Session 3 — Anatomy of a Tool (The 'White Box' Version)
======================================================

The user asked: "What is the actual code inside the decorator?"
This script shows a RE-IMPLEMENTATION of the @tool decorator 
using pure Python. No LangChain magic!

  CONCEPT:
  - Decorator = A wrapper class.
  - invoke()  = The 'Unpacking' function (using **kwargs).
"""

# ---------------------------------------------------------
# ACT 1: Building our own 'Mini-Tool' Decorator from scratch
# ---------------------------------------------------------
class MyTool:
    def __init__(self, func):
        self.func = func
        self.name = func.__name__
        self.description = func.__doc__

    def invoke(self, args_dict: dict):
        """
        THIS IS THE MAGIC LINE.
        The '**' operator takes a dictionary and 'unpacks' it
        into function arguments.
        """
        print(f"🛠️  MYTOOL INTERNALS: Unpacking {args_dict} into {self.name}...")
        
        # This is exactly what LangChain's .invoke() does under the hood:
        return self.func(**args_dict)

# ---------------------------------------------------------
# ACT 2: Using our custom decorator
# ---------------------------------------------------------
@MyTool
def get_balance(user_id: str):
    """Returns the balance for a user."""
    return f"Balance for {user_id} is $2,500"

# ---------------------------------------------------------
# ACT 3: Execution
# ---------------------------------------------------------
# This simulates the AI sending us a JSON request
ai_request_args = {"user_id": "akshay_123"}

print("🚀 Running our 'White Box' Tool Implementation...\n")

# Normally you'd do: get_balance(user_id="akshay_123")
# But the AI gives us a DICT, so we use .invoke()
result = get_balance.invoke(ai_request_args)

print(f"\n✅ Result: {result}")

print("\n" + "="*50)
print("💡 KEY TAKEAWAY:")
print("="*50)
print("The 'invoke' method is just a wrapper around Python's '**' operator.")
print("It turns: {'key': 'value'}")
print("Into:  func(key='value')")

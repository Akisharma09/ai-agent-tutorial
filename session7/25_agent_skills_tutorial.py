"""
Session 7: Agent Skills — Teaching Agents "How" to Work
=======================================================

While Model Context Protocol (MCP) gives your agent the *tools* (APIs, Databases, Files),
"Agent Skills" give your agent the *methodology* and *instructions* on how to use them.

In this directory, we've created a folder called `data_visualizer_skill`.
An Agent Skill in our framework (like Antigravity) is just a structured folder:

session7/
└── data_visualizer_skill/
    ├── SKILL.md             <-- The brain of the skill. Contains name, description, and instructions.
    └── scripts/
        └── plot_data.py     <-- Helper scripts that the agent can execute via bash.

How an Agent Uses Skills:
-------------------------
1. DISCOVERY: The agent scans for folders containing `SKILL.md`.
2. READING: When faced with a complex task (like "plot this data"), the agent reads `SKILL.md`.
3. EXECUTION: The agent follows the step-by-step instructions in the markdown, which might tell
   it to run a specific script (like `plot_data.py`) with specific arguments.

Below is a conceptual snippet showing how we might load a skill into a LangChain System Prompt.
"""

import os
import yaml

def load_skill(skill_folder_path: str) -> str:
    """Reads a SKILL.md file and formats it into instructions for the LLM."""
    skill_file = os.path.join(skill_folder_path, "SKILL.md")
    
    if not os.path.exists(skill_file):
        return "Skill not found."
        
    with open(skill_file, "r") as f:
        content = f.read()
        
    # We return the skill content so it can be injected into the Agent's system prompt!
    return f"--- AVAILABLE SKILL INSTRUCTIONS ---\n{content}\n------------------------------------"

if __name__ == "__main__":
    print("🧠 Simulating Agent Skill Discovery...\n")
    
    skill_path = "./data_visualizer_skill"
    skill_instructions = load_skill(skill_path)
    
    print("The agent is about to be given the following specialized instructions:")
    print(skill_instructions)
    print("\n✅ With this loaded in the System Prompt, the Agent now knows exactly HOW to plot data!")


# command to use is: Please use the new Data Visualizer skill we created in session7 to plot this revenue data as a bar chart. X-axis (Tiers): Free, Pro, Enterprise Y-axis (Revenue): 100, 500, 1200
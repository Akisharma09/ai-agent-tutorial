# 🤖 AI Agent Tutorial Playground

Welcome to the **AI Agent Tutorial Playground**! This is a complete, step-by-step curriculum for learning how to build modern, autonomous AI agents using LangChain, LangGraph, and the Model Context Protocol (MCP).

---

## 🚀 Quick Start (Setup via pip & uv)

This project uses `uv` for lightning-fast dependency management. We recommend installing `uv` as a Python module to get started quickly.

### 1. Prerequisites
- **Python 3.10+** (The project is configured for Python 3.14, but will run on earlier versions if you adjust `pyproject.toml`).
- **Ollama**: [Download Ollama](https://ollama.com/)

### 2. Setup
Clone the repo, install the `uv` tool via pip, and then sync the environment.

```bash
# Clone the repository
git clone https://github.com/Akisharma09/ai-agent-tutorial.git
cd ai-agent-tutorial

# Install uv via pip
pip install uv

# Sync all tutorial dependencies and create a venv
uv sync

# Pull the required local model
ollama pull qwen3:8b
```

### 3. Running Sessions
Use `uv run` to execute any session script. This automatically uses the correct virtual environment.

```bash
uv run session1/01_hello_llm.py
```

---

## 📚 Curriculum Overview

- **Session 1: LLM Fundamentals** — Parameters, Tokenization, and Structured Outputs.
- **Session 2: RAG & Vector Search** — Embeddings and Cosine Similarity.
- **Session 3: Agent Tooling** — LLM Multi-step reasoning.
- **Session 4: Stateful Graphs (LangGraph)** — Cycles and self-correction.
- **Session 5: Model Context Protocol (MCP)** — Standardized Bridges to Databases.
- **Session 6: The Autonomous System** — Capstone project merging LangGraph and MCP.
- **Session 7: Agent Skills** — The `SKILL.md` methodology.

---

*Happy Coding!* 🚀

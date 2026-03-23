# 🧠 AI Agent Learning Notes: Deep Dive Edition

This document contains the foundational concepts we've discussed during our weekend tutorial. Use this for quick reference as we move to advanced topics!

---

## 1. LLM Fundamentals (Session 1)

### What are Parameters? (The Knowledge)
- A **parameter** is a single weight (a floating-point number) stored in a matrix.
- **qwen3:8b** has ~8 billion such numbers.
- **Data Engineer Analogy:** Imagine a Snowflake table with 8 billion rows and 1 column of float values. These numbers were "learned" by training the model on trillions of words. The relationship between these 8 billion numbers represents the model’s "knowledge."
- **Storage:** These 8 billion numbers are typically stored as 4-bit or 8-bit floats, which is why the 8B model fits into a ~5GB file.

### Model Architecture (The Schema)
Each LLM has a "schema" or architecture that defines its shape:
- **Hidden Size (d_model):** 4096. Every token is represented as a vector of 4096 floating-point numbers.
- **Layers:** 36. The input vector passes through 36 sequential transformation stages.
- **Heads:** 32. Each layer has 32 "attention heads" that look at different parts of the context.
- **Vocabulary Size:** 151,936. The total number of unique sub-word tokens the model knows.

---

## 2. The Tokenization Deep Dive (BPE)

### Phase 1: Training the Tokenizer (Done Once)
- **Algorithm:** **Byte-Pair Encoding (BPE)**.
- **Process:** Start with individual characters. Count the most frequent adjacent pairs (e.g., "t" + "h" = "th"). Merge them into a new token. Repeat until reaching the target vocabulary size (151,936).
- **Result:** A deterministic "Merge Rules" file that ships with the model.

### Phase 2: Tokenizing Your Input (Every API Call)
1.  **Text to Characters:** "data warehouse" → `["d", "a", "t", "a", " ", "w", "a", "r", "e", "h", "o", "u", "s", "e"]`.
2.  **Apply Merge Rules:** The tokenizer applies the *exact same rules* from Phase 1 in order.
3.  **Result:** `["data", " ", "ware", "house"]`.
4.  **Token IDs:** These pieces are looked up in the vocabulary table to get IDs like `[1473, 220, 2853, 7104]`.
- **Note:** This is purely deterministic string manipulation. No AI is involved. This is why LLMs struggle to count letters; they see "strawberry" as `["str", "aw", "berry"]`, never seeing the individual "r"s unless forced.

---

## 3. The Execution Pipeline (The Math)

When you send "What is SQL" to the model:

### Step 1: Embedding Lookup (151,936 × 4096 Matrix)
- The Token IDs are looked up in a pre-computed **Embedding Matrix**.
- Each ID retrieves a unique 4096-dimensional vector.
- **Inference Reality:** It's just a row lookup from a giant table stored in RAM.

### Step 2: Transformer Layers (The Heavy Lifting)
- The vectors pass through **36 Layers**.
- **Crucial Detail:** While the vocabulary is 151K, the model's internal layers stay in **4096-dimensional space**.
- Each layer performs matrix multiplications (Input Vector [1x4096] × Weight Matrix [4096x4096]).
- This is where the 8 billion parameters live. Every token generated touches all these numbers.

### Step 3: Output Projection (Reverse Lookup)
- After 36 layers, we have a final 4096-dimensional vector.
- To turn this back into text, the model multiplies it by the **transpose of the original embedding matrix** (4096 × 151,936).
- This produces a "score" (logit) for every single one of the 151,936 possible tokens.

### Step 4: Sampling & Temperature
- **Temperature (T) = 0.0:** Deterministic. Always pick the token with the highest score. (`SELECT TOP 1`).
- **Temperature (T) = 1.0:** Creative. Sample randomly from the scores. (`ORDER BY RANDOM()`).
- **Higher T:** Flattens the probability distribution, making unlikely tokens more probable.

---

## 4. Operational Realities

### Local vs. Cloud LLMs
- **Local (Ollama):** The 8 billion multiplications happen on **YOUR Mac's GPU/NPU**. This generates heat and spins your fans. (Free, Private, No Quotas).
- **Cloud (API):** The math happens on Nvidia H100s in a data center. (Paid, Scalable, Zero local heat).

### The "Thinking" Penalty
- Modern models (like qwen3) generate internal reasoning (wrapped in `<think>` tags) before responding.
- **Token Budget:** These thinking tokens **count towards your `max_tokens`**. If `max_tokens` is too low, the model will burn them all on thinking and return an empty answer!

---

## 5. Structured Outputs & Reliability (The "Engineer's Choice")

### Hard Constraints vs. Soft Constraints
During our experiment, we found a critical principle for reliable automation:
1.  **Soft Constraints (Prompts):** Instructions like "Return XML" are in the prompt. The model *tries* to follow them but can deviate.
2.  **Hard Constraints (API Settings):** Parameters like `response_format={"type": "json_object"}` are part of the model's generation grammar.
- **Discovery:** Hard constraints ALWAYS win! Even if you ask for XML in the prompt, if the API is set to JSON mode, the model will force itself to output valid JSON.

### Why this is essential for ETL/Agents
- **Predictability:** In data pipelines, a failing parse because of a single missing comma or trailing text ("Sure! Here is your JSON...") breaks everything.
- **Enforced Schema:** JSON mode ensures your Python code can always call `json.loads()` safely, making your agent-to-code interface robust and bulletproof.

---

## 6. Cosine Similarity: The Math of Meaning (Session 2)

### The Concept (Vector Space)
Every sentence is turned into a 768 or 4096-dimensional vector (a list of numbers). If two sentences are similar, their vectors point in roughly the **same direction**.

### The Formula
`similarity = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))`

### Breakdown for Data Engineers:
1.  **Dot Product (`np.dot(a, b)`) — "The Alignment":**
    - Multiply each corepsonding element and sum them up (`a1*b1 + a2*b2 + ...`).
    - If both vectors have high values in the same dimensions (e.g., both are "about data"), the sum is large.
    - **Analogy:** This is like a fuzzy JOIN score.

2.  **Norms (`np.linalg.norm(a)`) — "The Unit Length":**
    - This is the length (magnitude) of the vector, calculated via Pythagorean theorem ($\sqrt{a_1^2 + a_2^2 + \dots}$).
    - High-energy or long text might have "longer" vectors.

3.  **The Division — "Normalization":**
    - By dividing by the lengths, we "strip away" the length.
    - **Key Insight:** We only care about the **Angle ($\theta$)**, not the magnitude.
    - If the angle is 0°, the cosine is 1 (Identical).
    - If the angle is 90°, the cosine is 0 (Unrelated).

### The "Aha!" Moment: The Derivation
As we discussed, the math cancels out the magnitudes (lengths) and leaves only the **direction**:

- **$\text{Alignment} = |a| \cdot |b| \cdot \cos(\theta)$** (The Dot Product)
- **$\text{Normalization} = |a| \cdot |b|$** (The Norms)
- **$\text{Result} = \frac{|a| \cdot |b| \cdot \cos(\theta)}{|a| \cdot |b|} = \cos(\theta)$**

---

## 7. Vector Databases: Distance vs. Similarity

### The Core Metric
In your code (`07_vector_store.py`), you saw a "Distance" score. Here is the rule of thumb:

- **Similarity (Cosine):** Higher is better ($1.0$ = same).
- **Distance (L2 or Cosine Distance):** **Lower is better** ($0.0$ = same).

**Equation:** $\text{Distance} = 1 - \text{Similarity}$

### Why yours showed 0.9 as "last":
A distance of **0.93** means it is very **FAR** from the query.
A distance of **0.36** means it is very **CLOSE** to the query.

### Python Tip: The "Invisible Concatenation" 🐛
In Python, if you have two strings side-by-side without a comma in a list:
```python
docs = [
    "A"
    "B"
]
```
Python makes it `["AB"]`. Always check your commas!

---

## 8. RAG Logic: Two Layers of Security

When a RAG system answers "I don't know", it's happening at two levels:

1.  **Level 1: Hard Filtering (Retriever)**
    - You set a `THRESHOLD` (e.g., 0.5).
    - If the vector distance is > 0.5, you **throw the data away** and pass nothing to the LLM.
    - **Analogy:** This is like a `WHERE score > 0.5` in SQL.

2.  **Level 2: Soft Filtering (Generator)**
    - You pass a prompt that says *"Only use this context"*.
    - The LLM's brain compares your question to the context. If it sees "CEO" vs "Project Antigravity", its reasoning says *"These don't match"*.
    - **Analogy:** This is like the LLM doing a manual check of the data after the query returns results.

---

## 9. LangGraph: Stateful AI Workflows (Session 4)

### Data Engineering Analogy: Airflow for Agents
If LangChain is the SQL/dbt transform, LangGraph is the Airflow orchestrator.
- **Nodes:** Define Python functions (or LLM calls) as specific steps in the DAG.
- **Edges:** Control the flow between nodes.
- **Conditional Edges:** Used for conditional routing (like `tools_condition` or an Evaluator checking data validity).

### The State (The Delta Pattern)
Instead of modifying a global list of messages manually, LangGraph uses **Reducers** (like `operator.add`). 
When a node runs, it returns a "Delta" (an update), and LangGraph merges it into the main state automatically.

### The Agentic Loop & Tool Calling
Using `ToolNode` and `chat_model.bind_tools()`, the LLM can decide to run Python functions. 
Crucially, you draw an edge *back* to the LLM agent AFTER the tool runs. This allows the LLM to read the tool's output and synthesize the final answer.

### Cycles and Self-Correction
Unlike standard pipelines (A -> B -> C), graphs can loop (A -> B -> A). We implemented loops for:
1. **Self-Correction (Try, Fail, Fix):** A "Critic" node tests generated code, and routes the error message back to the "Coder" if an exception is thrown.
2. **Research Evaluation:** A "Researcher" node retrieves data, and an "Evaluator" loops back to the Researcher if the retrieved metrics are insufficient to answer the user's question.

*Safety Tip:* Always set a `recursion_limit` when calling `.invoke()`. This acts as a safety valve to prevent an agent from infinite looping and burning API credits!

---

## 10. Model Context Protocol (Session 5)

### What is MCP?
MCP (Model Context Protocol) is an open standard that acts like an ODBC/JDBC driver for AI tools. 
Instead of hardcoding Python functions directly inside an agent's codebase, you build a standalone **MCP Server** that securely exposes those tools.

### Why use it?
1. **Decoupling:** Tools live on their own server, not in the agent's logic.
2. **Reusability:** Any agent (LangChain, Claude Desktop, Cursor, etc.) speaking the MCP protocol can discover and use those tools, regardless of the language they are written in.
3. **Security:** The agent only communicates over a secure stream (like `stdio` or SSE) and never sees your database credentials or backend code.

### Core Architecture
- **Resources:** Static data the agent can read automatically (e.g., exposing a database schema via `sqlite://schema`).
- **Tools:** Executable functions the agent can trigger (e.g., executing a `SELECT` query).
- **Transport:** The method of communication. For local script-to-script communication, `stdio` (Standard I/O stream via JSON-RPC) is commonly used. *Warning:* When using `stdio` transport, the server must NEVER use standard `print()` statements, or it will corrupt the JSON-RPC data stream!

---

## 11. The Complete Autonomous System (Session 6 Capstone)

In our final capstone, we merged LangGraph (Session 4) and MCP (Session 5) to build a production-grade architecture that securely interacts with a database.

### The Architecture Pattern
This is how modern enterprise agents are built:
1. **The Tool Server (MCP):** A stateless server exposing `query_database` tools and a database `schema` resource over stdio.
2. **The Graph Orchestrator (LangGraph):** A `StateGraph` that manages the LLM memory and execution loops.
3. **The Dynamic Tools:** Instead of hardcoding API keys or database drivers into the agent, the agent dynamically interrogates the MCP Server for its tools, securely wrapping them into native LangChain `@tool` calls (`session.call_tool(...)`).
4. **The Agentic Loop:** The LLM reads the schema (from MCP), formulates SQL, triggers the ToolNode, queries the MCP server, and generates the final human-readable answer.

---

## 12. Agent Skills: Detailed Methodology (Session 7)

While MCP (Session 5) provides the **Tools** (The Hammer), Agent Skills provide the **Methodology** (How to build the house).

### What is a Skill?
A skill is a specialized, structured instruction set stored as a folder in your repository. It teaches the agent domain-specific knowledge that general LLMs might not have.

**Folder Structure:**
- `SKILL.md` (Required): The brain of the skill. Contains name, description, and step-by-step instructions.
- `scripts/`: Helper scripts (Python, Bash) the agent triggers to execute the skill.
- `examples/`: Reference implementations for the agent to study.
- `resources/`: Any extra templates or data assets.

### Discovery & The Skill Registry
1. **Local Sandboxing:** During development, you can point an agent to a folder (like `session7/data_visualizer_skill`).
2. **Production Registry:** In real systems, skills are stored in a standard hidden folder like `.agents/skills/`.
- **Auto-Discovery:** When the agent initializes, it scans this registry and "learns" the names and descriptions of every skill automatically.

### Injection into System Prompt
The text inside `SKILL.md` is formatted and injected into the Agent's **System Prompt**. This transforms the agent into a specialist. For example, our "Data Visualizer" skill taught the agent:
- When to use a bar chart vs. a line chart.
- The exact shell command needed to run the plotting script.
- A requirement to check that data lengths match before executing.

### Agent Behavior Patterns
- **The Autonomous Path:** If an agent has a Database tool AND a Visualization skill, it will fetch the data and plot it without asking you any questions.
- **The Conversational Path:** If the agent is missing a parameter (e.g., you didn't provide the revenue numbers), it reads the `SKILL.md` requirements, realizes it can't proceed, and asks you for the missing information instead of crashing.

**Key Takeaway:** Skills are the final piece of the puzzle. They allow you to scale your AI's capabilities by simply adding markdown files and helper scripts to your repository, rather than constantly retraining or fine-tuning models.

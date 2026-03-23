"""
Session 5 — MCP: Connecting Agents to Tools
===========================================

MCP (Model Context Protocol) is the "JDBC driver" for AI agents. 
Instead of writing tool code inside your agent script, you write a standalone MCP server. 
Then, ANY agent (LangChain, Cursor, Claude Desktop) can connect to it and use the tools.

In this script, we build a FastMCP server that connects to a local SQLite database.
"""

from mcp.server.fastmcp import FastMCP
import sqlite3
import pandas as pd

# 1. Setup the dummy database
DB_PATH = "analytics.db"

def setup_db():
    """Create a dummy analytics database for the tutorial."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''CREATE TABLE IF NOT EXISTS users
                      (id INTEGER PRIMARY KEY, name TEXT, signup_date TEXT, tier TEXT)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS transactions
                      (id INTEGER PRIMARY KEY, user_id INTEGER, amount REAL, timestamp TEXT)''')
    
    # Insert fake data if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO users (name, signup_date, tier) VALUES (?, ?, ?)",
                           [("Alice", "2024-01-15", "Pro"), 
                            ("Bob", "2024-02-20", "Free"),
                            ("Charlie", "2024-03-05", "Pro")])
        cursor.executemany("INSERT INTO transactions (user_id, amount, timestamp) VALUES (?, ?, ?)",
                           [(1, 49.99, "2024-04-01"), 
                            (1, 49.99, "2024-05-01"),
                            (3, 19.99, "2024-04-10")])
        conn.commit()
    conn.close()

# Ensure DB is created on load
setup_db()

# 2. Create the fastMCP Server instance
# We use FastMCP (the FastAPI equivalent for MCP servers)
mcp = FastMCP("SQLite Analytics Server")

# 3. Expose Tools to the AI Agent
@mcp.tool()
def query_database(sql: str) -> str:
    """Execute a READ-ONLY SQL query on the analytics database to analyze user and transaction data.
    Do NOT execute INSERT, UPDATE, or DELETE queries.
    """
    # Very basic safety check for the tutorial
    if any(forbidden in sql.upper() for forbidden in ["INSERT", "UPDATE", "DELETE", "DROP", "CREATE"]):
        return "Error: Only SELECT queries are permitted on this server."
        
    try:
        conn = sqlite3.connect(DB_PATH)
        # We use pandas to easily format the results
        df = pd.read_sql_query(sql, conn)
        conn.close()
        
        if df.empty:
            return "No results found."
        
        # We return the dataframe as a string (CSV format is usually best for LLMs)
        return f"Query Results:\n{df.to_csv(index=False)}"
    except Exception as e:
        return f"Error executing query: {str(e)}"

# 4. Expose Resources to the AI Agent
# Resources are data that the agent can read automatically (like documentation or schemas)
@mcp.resource("sqlite://schema")
def get_database_schema() -> str:
    """Returns the schema of the analytics database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
    schemas = cursor.fetchall()
    conn.close()
    
    schema_str = "\n".join([row[0] for row in schemas if row[0]])
    return f"Database Schema:\n{schema_str}"

# 5. Run the server!
if __name__ == "__main__":
    # Start the server using stdio transport
    mcp.run(transport='stdio')

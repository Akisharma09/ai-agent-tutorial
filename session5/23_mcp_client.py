"""
Session 5 — Step 2: The MCP Client
==================================

In the real world, you usually don't write this client from scratch. 
Instead, you just plug your Server into Claude Desktop, Cursor, or LangChain, 
and they handle this handshake for you "under the hood."

However, to understand the magic of MCP, we will build a raw Python client
that connects to the `22_sqlite_mcp_server.py` we just built!
"""

import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def run_mcp_client():
    # 1. Define how to connect to the server (we use stdio: standard input/output)
    # Think of this like defining the ODBC connection string!
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["22_sqlite_mcp_server.py"]
    )

    print("🔌 Starting MCP Client and connecting to SQLite Server...")
    
    # 2. Open the connection and session
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            
            # The client MUST initialize to negotiate protocol versions
            await session.initialize()
            print("✅ Connected successfully to MCP Server!\n")
            
            # --- DEMO 1: Reading Resources ---
            print("--- 📚 Discovery: Resources ---")
            # The client asks: "What data resources do you have?"
            resources = await session.list_resources()
            for r in resources.resources:
                print(f"Found Resource: {r.uri}")
            
            print("\n--- 📖 Reading the Schema Resource ---")
            schema = await session.read_resource("sqlite://schema")
            print(schema.contents[0].text.strip())

            # --- DEMO 2: Discovering Tools ---
            print("\n--- 🛠️ Discovery: Tools ---")
            # The client asks: "What functions can I execute?"
            tools = await session.list_tools()
            for t in tools.tools:
                print(f"Found Tool: {t.name}\nDescription: {t.description}\n")
                
            # --- DEMO 3: Executing a Tool ---
            print("--- 🎯 Executing Tool remotely ---")
            sql_query = "SELECT tier, COUNT(*) as count FROM users GROUP BY tier"
            print(f"Sent Query: {sql_query}")
            
            # The client sends the execution request to the server
            result = await session.call_tool("query_database", arguments={"sql": sql_query})
            
            print("\n--- 📊 Result from Server ---")
            print(result.content[0].text)

if __name__ == "__main__":
    asyncio.run(run_mcp_client())

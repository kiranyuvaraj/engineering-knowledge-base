"""call the MCP web_search tool directly with an MCP client (no LLM)."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value

QUERY = "latest AI breakthroughs in 2025"


async def main():
    async with Client(stdio(HERE / "search_server.py")) as client:
        print("Tools:", [t.name for t in await client.list_tools()])
        res = value(await client.call_tool("web_search", {"query": QUERY, "max_results": 3}))
        print(str(res)[:2000])


asyncio.run(main())

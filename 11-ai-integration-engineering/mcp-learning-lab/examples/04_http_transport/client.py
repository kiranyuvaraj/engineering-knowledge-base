"""HTTP transport client. Start the server first:  python http_server.py   (terminal 1)
then run this file (terminal 2)."""
import asyncio, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))
from fastmcp import Client
from mcp_helpers import value


async def main():
    async with Client("http://127.0.0.1:8765/mcp") as c:
        print("tools:", [t.name for t in await c.list_tools()])
        print("time :", value(await c.call_tool("current_time", {})))
        print("count:", value(await c.call_tool("word_count", {"text": "MCP makes tools reusable"})))


asyncio.run(main())

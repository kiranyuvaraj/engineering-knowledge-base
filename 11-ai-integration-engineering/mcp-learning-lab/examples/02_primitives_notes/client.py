"""Tools + Resources + Prompts: discover and use all three MCP primitives."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value

from fastmcp.exceptions import ToolError


async def main():
    async with Client(stdio(HERE / "notes_server.py")) as c:
        print("== TOOLS ==")
        for t in await c.list_tools():
            print(f"  {t.name}: {t.description}")
        print(" ", value(await c.call_tool("add_note", {"title": "mcp", "text": "MCP is like USB-C for AI"})))
        print(" ", value(await c.call_tool("search_notes", {"keyword": "usb"})))
        try:
            await c.call_tool("delete_note", {"title": "missing"})
        except ToolError as e:
            print("  handled error:", e)
        print("\n== RESOURCES ==")
        print("  static   :", [str(r.uri) for r in await c.list_resources()])
        print("  templates:", [t.uriTemplate for t in await c.list_resource_templates()])
        print("  notes://mcp ->", (await c.read_resource("notes://mcp"))[0].text)
        print("\n== PROMPTS ==")
        p = await c.get_prompt("summarize_note", {"title": "mcp"})
        print("  rendered:", p.messages[0].content.text)


asyncio.run(main())

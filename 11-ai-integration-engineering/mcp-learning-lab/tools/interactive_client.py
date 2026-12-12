"""
Generic interactive MCP client - point it at ANY server file and explore by hand.
  python tools/interactive_client.py examples/02_primitives_notes/notes_server.py
Commands: tools | call <tool> <json> | resources | read <uri> | prompts | prompt <name> <json> | quit
"""
import asyncio, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "examples" / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value


async def main(server):
    async with Client(stdio(server)) as c:
        print(f"Connected to {server}. 'tools' to list, 'quit' to exit.")
        while True:
            try:
                line = (await asyncio.to_thread(input, "mcp> ")).strip()
            except EOFError:
                break
            if not line:
                continue
            cmd, _, rest = line.partition(" ")
            try:
                if cmd == "quit":
                    break
                elif cmd == "tools":
                    for t in await c.list_tools():
                        print(f"  {t.name}: {t.description}")
                elif cmd == "call":
                    name, _, args = rest.partition(" ")
                    print("  ->", value(await c.call_tool(name, json.loads(args or "{}"))))
                elif cmd == "resources":
                    for r in await c.list_resources():
                        print("  ", r.uri)
                    for t in await c.list_resource_templates():
                        print("  ", t.uriTemplate)
                elif cmd == "read":
                    print((await c.read_resource(rest))[0].text)
                elif cmd == "prompts":
                    for p in await c.list_prompts():
                        print("  ", p.name)
                elif cmd == "prompt":
                    name, _, args = rest.partition(" ")
                    print((await c.get_prompt(name, json.loads(args or "{}"))).messages[0].content.text)
                else:
                    print("  unknown command")
            except Exception as e:
                print("  error:", e)


if len(sys.argv) < 2:
    sys.exit("usage: python tools/interactive_client.py <path/to/server.py>")
asyncio.run(main(sys.argv[1]))

"""MCP client testing all 4 calculator tools incl. divide-by-zero."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value

from fastmcp.exceptions import ToolError


async def main() -> int:
    failures = 0
    async with Client(stdio(HERE / "calc_server.py")) as client:
        print("Discovered tools:", [t.name for t in await client.list_tools()])
        print("-" * 50)
        cases = [("add", 10, 5, 15), ("subtract", 10, 5, 5), ("multiply", 10, 5, 50),
                 ("divide", 10, 5, 2), ("add", -3.5, 1.5, -2), ("divide", 1, 4, 0.25)]
        for name, a, b, expected in cases:
            got = value(await client.call_tool(name, {"a": a, "b": b}))
            ok = abs(got - expected) < 1e-9
            failures += not ok
            print(f"[{'PASS' if ok else 'FAIL'}] {name}({a}, {b}) = {got}")
        print("-" * 50)
        try:
            await client.call_tool("divide", {"a": 10, "b": 0})
            print("[FAIL] divide(10, 0) should raise an error")
            failures += 1
        except ToolError as e:
            print(f"[PASS] divide(10, 0) rejected -> {e}")
    print("ALL TESTS PASSED" if not failures else f"{failures} TEST(S) FAILED")
    return failures


sys.exit(asyncio.run(main()))

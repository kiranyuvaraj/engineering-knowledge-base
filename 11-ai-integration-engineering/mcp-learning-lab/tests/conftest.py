import asyncio, importlib.util, os, sys
from pathlib import Path

os.environ["GROQ_API_KEY"] = ""          # tests must never call a real LLM (offline fallbacks are used)

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples" / "common"))

from fastmcp import Client            # noqa: E402
from mcp_helpers import value          # noqa: E402


def load_server(rel_path: str):
    """Import a server file by path (example folder names start with digits)."""
    path = ROOT / "examples" / rel_path
    spec = importlib.util.spec_from_file_location(path.stem + "_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def call(server_module, tool, args=None):
    """Call one tool through a real MCP client connected in-memory to the server."""
    async def go():
        async with Client(server_module.mcp) as c:
            return value(await c.call_tool(tool, args or {}))
    return asyncio.run(go())


def with_client(server_module, fn):
    """Run an async function(client) against the server, in one MCP session."""
    async def go():
        async with Client(server_module.mcp) as c:
            return await fn(c)
    return asyncio.run(go())

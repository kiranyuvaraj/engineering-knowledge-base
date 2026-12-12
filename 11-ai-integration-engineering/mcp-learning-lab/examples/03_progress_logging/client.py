"""Server -> client messages during a running tool call: logs + progress."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value



async def on_log(msg):
    d = msg.data
    print(f"   [server log/{msg.level}] {d.get('msg') if isinstance(d, dict) else d}")


async def on_progress(progress, total, message):
    print(f"   [progress] {progress:.0f}/{total:.0f}")


async def main():
    async with Client(stdio(HERE / "progress_server.py"), log_handler=on_log, progress_handler=on_progress) as c:
        print("result:", value(await c.call_tool("process_files", {"count": 4})))


asyncio.run(main())

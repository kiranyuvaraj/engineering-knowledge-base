"""
Exercise 4 - same kind of server, but over HTTP instead of stdio.
stdio : client launches the server as a child process (local only).
HTTP  : server runs on its own at a URL; many clients can connect (remote / shared).
Start it first in terminal 1:  python 04_http_server.py
"""
from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("HttpDemo")


@mcp.tool
def current_time() -> str:
    """Server's current date and time."""
    return datetime.now().isoformat(timespec="seconds")


@mcp.tool
def word_count(text: str) -> dict:
    """Count words and characters."""
    return {"words": len(text.split()), "characters": len(text)}


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8765)   # endpoint: http://127.0.0.1:8765/mcp

"""Helpers shared by all MCP clients."""
import sys
from pathlib import Path
from fastmcp.client.transports import PythonStdioTransport


def stdio(server_file) -> PythonStdioTransport:
    """Launch a server .py file as a subprocess (stdio transport) using the current Python."""
    return PythonStdioTransport(str(Path(server_file).resolve()), python_cmd=sys.executable)


def value(result):
    """Plain Python value from a tool result."""
    if getattr(result, "data", None) is not None:
        return result.data
    sc = getattr(result, "structured_content", None)
    if sc:
        return sc.get("result", sc)
    return result.content[0].text if result.content else None

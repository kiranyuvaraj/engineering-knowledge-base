# Glossary and cheat sheet

## Glossary

| Term | Meaning |
|------|---------|
| MCP | Model Context Protocol, an open standard for connecting AI apps to tools and data |
| Host | The application the user talks to |
| Client | Component in the host that connects to one server |
| Server | Program exposing tools, resources and prompts |
| Tool | Callable action with a typed input schema |
| Resource | Read-only data addressed by a URI |
| Resource template | Resource URI with parameters, like `notes://{title}` |
| Prompt | Reusable prompt template |
| JSON-RPC | Message format used by MCP (requests with ids, notifications without) |
| stdio | Transport where the client starts the server and exchanges lines over stdin and stdout |
| Streamable HTTP | Transport where the server runs at a URL |
| JSON Schema | Format describing a tool's inputs |
| Agent | An LLM in a loop that chooses tools |
| Orchestrator | Agent that coordinates other agents or steps |
| Prompt injection | Malicious instructions hidden in data the model reads |
| Least privilege | Give each component only the access it needs |

## FastMCP cheat sheet

```python
from fastmcp import FastMCP, Context

mcp = FastMCP("Name")

@mcp.tool                                   # action
def add(a: float, b: float) -> float:
    """Docstring becomes the description the model reads."""
    return a + b

@mcp.resource("notes://{title}")            # read-only data
def note(title: str) -> str: ...

@mcp.prompt                                 # template
def summarize(title: str) -> str: ...

@mcp.tool
async def long_job(n: int, ctx: Context) -> str:
    await ctx.info("starting")              # log to client
    await ctx.report_progress(1, n)         # progress to client

if __name__ == "__main__":
    mcp.run()                               # stdio
    # mcp.run(transport="http", host="127.0.0.1", port=8765)
```

```python
from fastmcp import Client
from fastmcp.exceptions import ToolError

async with Client("server.py") as c:                 # or a URL for HTTP
    await c.list_tools()
    r = await c.call_tool("add", {"a": 1, "b": 2})   # r.data
    await c.list_resources(); await c.read_resource("notes://all")
    await c.list_prompts();   await c.get_prompt("summarize", {"title": "x"})
```

Test without a subprocess by passing the server object: `Client(mcp)`.

## Message cheat sheet

| Method | Direction | Purpose |
|--------|-----------|---------|
| `initialize` | client to server | handshake and capabilities |
| `notifications/initialized` | client to server | handshake done (no reply) |
| `tools/list`, `tools/call` | client to server | discover and run tools |
| `resources/list`, `resources/read` | client to server | discover and read resources |
| `prompts/list`, `prompts/get` | client to server | discover and render prompts |
| `notifications/progress`, log messages | server to client | live updates during a call |

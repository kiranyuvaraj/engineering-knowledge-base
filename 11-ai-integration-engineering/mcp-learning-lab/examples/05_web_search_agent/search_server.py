from fastmcp import FastMCP
from agno.tools.duckduckgo import DuckDuckGoTools

mcp = FastMCP("Agno-WebSearch")
ddg = DuckDuckGoTools()          # Agno's built-in DuckDuckGo toolkit


@mcp.tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web (DuckDuckGo via Agno) and return the top results as JSON text."""
    try:
        return ddg.web_search(query=query, max_results=max_results)
    except Exception as e:
        return f"Search failed: {e}"


if __name__ == "__main__":
    mcp.run()
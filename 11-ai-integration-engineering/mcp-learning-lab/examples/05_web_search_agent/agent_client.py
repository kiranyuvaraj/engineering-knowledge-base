"""an Agno agent (Groq LLM) that uses the MCP web_search tool to answer the query.
Needs GROQ_API_KEY in the repo-root .env file (copy .env.example to .env)."""
import asyncio, os, sys
from pathlib import Path
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
load_dotenv(HERE.parents[1] / ".env")

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.mcp import MCPTools
from mcp import StdioServerParameters

QUERY = "latest AI breakthroughs in 2025"


async def main():
    if not os.getenv("GROQ_API_KEY"):
        sys.exit("GROQ_API_KEY missing. Copy .env.example to .env (repo root) and add your key.")
    params = StdioServerParameters(command=sys.executable, args=[str(HERE / "search_server.py")])
    async with MCPTools(server_params=params) as mcp_tools:
        agent = Agent(
            name="Web Search Agent",
            model=Groq(id=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")),
            tools=[mcp_tools],
            instructions=["Use the web_search tool for current information.",
                          "Answer with 5 concise bullet points."],
            markdown=True)
        response = await agent.arun(QUERY)
        print(response.content)


asyncio.run(main())

"""3 Agno agents + orchestrator sharing ONE MCP server.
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

PARAMS = StdioServerParameters(command=sys.executable, args=[str(HERE / "supply_chain_server.py")])


def model():
    return Groq(id=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"))


async def run_agent(name, allowed_tools, task, instructions):
    # include_tools limits which MCP tools this agent can see
    async with MCPTools(server_params=PARAMS, include_tools=allowed_tools) as tools:
        agent = Agent(name=name, model=model(), tools=[tools], instructions=instructions, markdown=True)
        return (await agent.arun(task)).content


async def main():
    if not os.getenv("GROQ_API_KEY"):
        sys.exit("GROQ_API_KEY missing. Copy .env.example to .env (repo root) and add your key.")

    risk = await run_agent("Risk Agent", ["fetch_supplier_risk"],
        "Check suppliers: Apex Components Ltd, Nordic Packaging AB, Delta Raw Materials Co. "
        "Report each risk score and flag those with risk score > 70.",
        ["Call fetch_supplier_risk once per supplier.", "Flag a supplier only if risk_score > 70."])
    print("RISK AGENT\n", risk, "\n" + "-" * 70)

    inventory = await run_agent("Inventory Agent", ["check_inventory_levels"],
        "Check SKU-1001, SKU-2002, SKU-3003 and raise an alert for any SKU with stock below reorder point.",
        ["Call check_inventory_levels once per SKU.", "Alert only when stock < reorder_point."])
    print("INVENTORY AGENT\n", inventory, "\n" + "-" * 70)

    logistics = await run_agent("Logistics Agent", ["get_logistics_status"],
        "Check shipments SHP-9001, SHP-9002, SHP-9003 and identify the delayed ones (reason and days).",
        ["Call get_logistics_status once per shipment."])
    print("LOGISTICS AGENT\n", logistics, "\n" + "-" * 70)

    async with MCPTools(server_params=PARAMS, include_tools=["generate_executive_brief"]) as tools:
        orchestrator = Agent(name="Orchestrator", model=model(), tools=[tools], markdown=True,
            instructions=["You receive reports from three specialist agents.",
                'Call generate_executive_brief ONCE with data_dict = {"risk": ..., "inventory": ..., "logistics": ...} '
                "built from those reports, then present the returned brief as a boardroom-ready report "
                "with a title and a short list of recommended actions."])
        final = await orchestrator.arun(
            f"RISK REPORT:\n{risk}\n\nINVENTORY REPORT:\n{inventory}\n\nLOGISTICS REPORT:\n{logistics}")
    print("FINAL BOARDROOM REPORT\n", final.content)


asyncio.run(main())

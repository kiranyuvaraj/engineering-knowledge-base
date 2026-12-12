"""test the 4 supply-chain MCP tools directly, without any agent."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value



async def main():
    async with Client(stdio(HERE / "supply_chain_server.py")) as c:
        for s in ["Apex Components Ltd", "Nordic Packaging AB", "Delta Raw Materials Co"]:
            print(value(await c.call_tool("fetch_supplier_risk", {"supplier_name": s})))
        for sku in ["SKU-1001", "SKU-2002", "SKU-3003"]:
            print(value(await c.call_tool("check_inventory_levels", {"product_sku": sku})))
        for sh in ["SHP-9001", "SHP-9002", "SHP-9003"]:
            print(value(await c.call_tool("get_logistics_status", {"shipment_id": sh})))
        brief = value(await c.call_tool("generate_executive_brief", {"data_dict": {"note": "demo", "risk": "2 suppliers > 70"}}))
        print("\nBRIEF:\n", brief)


asyncio.run(main())

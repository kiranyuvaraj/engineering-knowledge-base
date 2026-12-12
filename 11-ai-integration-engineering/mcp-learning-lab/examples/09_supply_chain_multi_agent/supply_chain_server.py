import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "common"))   # shared helpers
import json
from fastmcp import FastMCP
from llm_utils import ask_llm

mcp = FastMCP("SupplyChain-Intel")

SUPPLIERS = {
    "Apex Components Ltd":   {"risk_score": 82, "country": "Taiwan",  "disruptions": ["2023 port strike (9 days)", "2024 chip shortage"]},
    "Nordic Packaging AB":   {"risk_score": 41, "country": "Sweden",  "disruptions": ["2022 minor delay (2 days)"]},
    "Delta Raw Materials Co": {"risk_score": 76, "country": "Vietnam", "disruptions": ["2023 flood (14 days)", "2024 export curbs"]},
}
INVENTORY = {
    "SKU-1001": {"product": "Control Board",  "stock": 120, "reorder_point": 200, "days_of_supply": 4},
    "SKU-2002": {"product": "Packaging Box",  "stock": 850, "reorder_point": 300, "days_of_supply": 21},
    "SKU-3003": {"product": "Aluminium Sheet", "stock": 90,  "reorder_point": 100, "days_of_supply": 3},
}
SHIPMENTS = {
    "SHP-9001": {"location": "Port of Singapore",  "eta": "2026-12-14", "delayed": True,  "delay_days": 5, "reason": "Port congestion"},
    "SHP-9002": {"location": "Rotterdam",          "eta": "2026-12-12", "delayed": False, "delay_days": 0, "reason": None},
    "SHP-9003": {"location": "Chennai Port",       "eta": "2026-12-18", "delayed": True,  "delay_days": 3, "reason": "Customs hold"},
}


@mcp.tool
def fetch_supplier_risk(supplier_name: str) -> dict:
    """Return risk score (0-100), country and disruption history for a supplier."""
    s = SUPPLIERS.get(supplier_name)
    return {"supplier": supplier_name, **s} if s else {"error": f"Unknown supplier {supplier_name}"}


@mcp.tool
def check_inventory_levels(product_sku: str) -> dict:
    """Return current stock, reorder point and days-of-supply for a SKU."""
    i = INVENTORY.get(product_sku)
    return {"sku": product_sku, **i, "below_reorder_point": i["stock"] < i["reorder_point"]} if i else {"error": f"Unknown SKU {product_sku}"}


@mcp.tool
def get_logistics_status(shipment_id: str) -> dict:
    """Return location, estimated arrival and delay flags for a shipment."""
    s = SHIPMENTS.get(shipment_id)
    return {"shipment_id": shipment_id, **s} if s else {"error": f"Unknown shipment {shipment_id}"}


@mcp.tool
def generate_executive_brief(data_dict: dict) -> str:
    """Use an LLM to convert raw supply-chain data into a 3-paragraph executive summary."""
    fallback = ("Executive brief (template - LLM unavailable)\n\n"
                "Paragraph 1 - Supplier risk: " + json.dumps(data_dict.get("risk", data_dict))[:400] + "\n\n"
                "Paragraph 2 - Inventory: " + json.dumps(data_dict.get("inventory", ""))[:400] + "\n\n"
                "Paragraph 3 - Logistics: " + json.dumps(data_dict.get("logistics", ""))[:400])
    prompt = ("Convert the following supply-chain data into a board-level executive summary of EXACTLY 3 paragraphs: "
              "(1) supplier risk, (2) inventory position, (3) logistics and recommended actions. "
              "Be specific with names and numbers and do not invent data.\n\nDATA:\n" + json.dumps(data_dict, indent=2))
    return ask_llm(prompt, system="You are a supply-chain analyst writing for the board.", fallback=fallback)


if __name__ == "__main__":
    mcp.run()
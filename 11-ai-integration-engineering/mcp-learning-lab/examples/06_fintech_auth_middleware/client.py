"""test the secured FinTech server: invalid key first, then valid key; then show the audit log."""
import sys, asyncio
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from fastmcp import Client
from mcp_helpers import stdio, value


LOG = HERE / "fintech_audit.log"
LOG.unlink(missing_ok=True)


async def run_calls(api_key, label):
    print(f"\n===== {label} (key={api_key!r}) =====")
    async with Client(stdio(HERE / "fintech_server.py")) as client:
        calls = [("get_exchange_rate", {"base": "USD", "target": "INR"}),
                 ("convert_currency", {"amount": 250, "base": "EUR", "target": "GBP"}),
                 ("get_market_summary", {"ticker": "AAPL"})]
        for name, args in calls:
            print(f"{name:20s} ->", value(await client.call_tool(name, {**args, "api_key": api_key})))


async def main():
    await run_calls("wrong-key", "INVALID KEY (expect 401)")
    await run_calls("fin-key-123", "VALID KEY (expect results)")
    print("\n===== AUDIT LOG (timestamp | tool | key hash | status | duration) =====")
    print(LOG.read_text())


asyncio.run(main())

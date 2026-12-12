import functools, hashlib, logging, os, time
from pathlib import Path
from datetime import datetime, timezone
from fastmcp import FastMCP

mcp = FastMCP("FinTech-Secure")

# ---- audit logger (never print to stdout: stdout is the MCP stdio channel) ----
audit = logging.getLogger("audit")
audit.setLevel(logging.INFO)
_h = logging.FileHandler(Path(__file__).parent / "fintech_audit.log")
_h.setFormatter(logging.Formatter("%(message)s"))
audit.addHandler(_h)

VALID_KEYS = set(os.getenv("FINTECH_API_KEYS", "fin-key-123,fin-key-456").split(","))


def _hash(key: str) -> str:
    return hashlib.sha256((key or "").encode()).hexdigest()[:12]


def require_api_key(func):
    """Authentication middleware: runs BEFORE the tool body, logs every call."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = kwargs.get("api_key", "")
        start = time.perf_counter()
        ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if key not in VALID_KEYS:
            result = {"error": "Unauthorized", "code": 401}
            status = "DENIED"
        else:
            result = func(*args, **kwargs)
            status = "OK"
        ms = (time.perf_counter() - start) * 1000
        audit.info(f"{ts} | tool={func.__name__} | key_hash={_hash(key)} | status={status} | duration_ms={ms:.2f}")
        return result
    return wrapper


# ---- mocked market data (USD based) so the demo is deterministic/offline ----
USD_RATES = {"USD": 1.0, "EUR": 0.92, "GBP": 0.79, "INR": 83.2, "JPY": 151.5}
MARKET = {
    "AAPL": {"name": "Apple Inc.", "price": 189.30, "change_pct": 0.84, "volume": 51_200_000},
    "TSLA": {"name": "Tesla Inc.", "price": 242.10, "change_pct": -1.92, "volume": 98_700_000},
    "INFY": {"name": "Infosys Ltd.", "price": 18.45, "change_pct": 0.35, "volume": 6_400_000},
}


def _rate(base, target):
    base, target = base.upper(), target.upper()
    if base not in USD_RATES or target not in USD_RATES:
        raise ValueError(f"Unsupported currency. Supported: {sorted(USD_RATES)}")
    return USD_RATES[target] / USD_RATES[base]


@mcp.tool
@require_api_key
def get_exchange_rate(base: str, target: str, api_key: str = "") -> dict:
    """Get the exchange rate from base currency to target currency."""
    return {"base": base.upper(), "target": target.upper(), "rate": round(_rate(base, target), 6)}


@mcp.tool
@require_api_key
def convert_currency(amount: float, base: str, target: str, api_key: str = "") -> dict:
    """Convert an amount from base currency into target currency."""
    r = _rate(base, target)
    return {"amount": amount, "base": base.upper(), "target": target.upper(),
            "rate": round(r, 6), "converted": round(amount * r, 2)}


@mcp.tool
@require_api_key
def get_market_summary(ticker: str, api_key: str = "") -> dict:
    """Get a short market summary (price, daily change, volume) for a ticker."""
    data = MARKET.get(ticker.upper())
    if not data:
        return {"error": f"Unknown ticker {ticker}", "code": 404}
    return {"ticker": ticker.upper(), **data}


if __name__ == "__main__":
    mcp.run()
from fastmcp import FastMCP

mcp = FastMCP("Calculator")


@mcp.tool
def add(a: float, b: float) -> float:
    """Add two numbers and return a + b."""
    return a + b


@mcp.tool
def subtract(a: float, b: float) -> float:
    """Subtract b from a and return a - b."""
    return a - b


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers and return a * b."""
    return a * b


@mcp.tool
def divide(a: float, b: float) -> float:
    """Divide a by b and return a / b. Raises an error if b is zero."""
    if b == 0:
        raise ValueError("Division by zero is not allowed")
    return a / b


if __name__ == "__main__":
    mcp.run()   # stdio transport (default)
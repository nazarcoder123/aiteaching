from fastmcp import FastMCP

mcp = FastMCP("Calculator MCP Server")

@mcp.tool
def addition(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b

@mcp.tool
def subtraction(a: float, b: float) -> float:
    """Subtract b from a."""
    return a - b

@mcp.tool
def multiplication(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b

@mcp.tool
def division(a: float, b: float) -> float:
    """Divide a by b."""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


if __name__ == "__main__":
    mcp.run()
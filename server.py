
from fastmcp import FastMCP

mcp = FastMCP("DevOps MCP Server")


@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@mcp.tool
def health_check() -> str:
    """Check whether the server is operational."""
    return "MCP server is healthy and operational."


@mcp.tool
def get_environment() -> dict:
    """Return demonstration deployment information."""
    return {
        "environment": "development",
        "service": "DevOps MCP Server",
        "status": "running"
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")

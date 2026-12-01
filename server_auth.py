import os
from fastmcp import FastMCP
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from server import add, health_check, get_environment

auth = StaticTokenVerifier(
    tokens={
        os.environ["MCP_AUTH_TOKEN"]: {
            "client_id": "devops-client",
            "scopes": ["tools:read"]
        }
    },
    required_scopes=["tools:read"]
)

mcp = FastMCP("Secured DevOps MCP Server", auth=auth)

mcp.tool(add)
mcp.tool(health_check)
mcp.tool(get_environment)

if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8001
    )
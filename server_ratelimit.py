

import os
import time
from collections import defaultdict, deque
from threading import Lock

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from fastmcp.exceptions import ToolError
from fastmcp.server.auth.providers.jwt import StaticTokenVerifier
from fastmcp.server.dependencies import get_access_token

auth = StaticTokenVerifier(
    tokens={
        os.environ["TENANT_A_TOKEN"]: {
            "client_id": "tenant-a",
            "scopes": ["tools:read"]
        },
        os.environ["TENANT_B_TOKEN"]: {
            "client_id": "tenant-b",
            "scopes": ["tools:read"]
        }
    },
    required_scopes=["tools:read"]
)

mcp = FastMCP("Rate-Limited MCP Server", auth=auth)

RATE_LIMIT = 5
WINDOW_SECONDS = 60

request_history = defaultdict(deque)
rate_lock = Lock()

tenant_data = {
    "tenant-a": {
        "company": "Company A",
        "project": "Cloud Infrastructure",
        "servers": 5
    },
    "tenant-b": {
        "company": "Company B",
        "project": "Network Automation",
        "servers": 12
    }
}


def check_rate_limit(tenant_id):
    with rate_lock:
        now = time.monotonic()
        history = request_history[tenant_id]

        while history and now - history[0] >= WINDOW_SECONDS:
            history.popleft()

        if len(history) >= RATE_LIMIT:
            raise ToolError(
                "Rate limit exceeded: maximum 5 tool calls per 60 seconds"
            )

        history.append(now)


@mcp.tool
def get_tenant_data() -> dict:
    """Return the authenticated tenant's data."""
    token = get_access_token()

    if token is None:
        raise PermissionError("Authentication required")

    check_rate_limit(token.client_id)

    return tenant_data[token.client_id]


@mcp.tool
def access_tenant_data(tenant_id: str) -> dict:
    """Access data only for your own tenant."""
    token = get_access_token()

    if token is None:
        raise PermissionError("Authentication required")

    check_rate_limit(token.client_id)

    if token.client_id != tenant_id:
        raise PermissionError("Cross-tenant access denied")

    return tenant_data[tenant_id]


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=8003
    )

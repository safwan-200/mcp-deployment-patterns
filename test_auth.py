import asyncio
import os
from fastmcp import Client


async def main():
    token = os.environ.get("MCP_AUTH_TOKEN")

    if not token:
        raise RuntimeError(
            "MCP_AUTH_TOKEN environment variable is not set."
        )

    async with Client(
        "http://127.0.0.1:8001/mcp",
        auth=token
    ) as client:

        print("Authentication successful!")

        tools = await client.list_tools()

        print("\nAvailable tools:")
        for tool in tools:
            print(tool.name)

        result = await client.call_tool(
            "add", {"a": 10, "b": 20}
        )

        assert not result.is_error
        assert result.data == 30

        print("\nCalculator result:", result.data)
        print("Execution error:", result.is_error)


if __name__ == "__main__":
    asyncio.run(main())

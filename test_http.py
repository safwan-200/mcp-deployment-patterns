import asyncio
from fastmcp import Client


async def main():
    async with Client("http://127.0.0.1:8000/mcp") as client:
        print("Connected to MCP HTTP server")

        tools = await client.list_tools()
        names = {tool.name for tool in tools}

        assert {"add", "health_check", "get_environment"} <= names
        print("PASS: Required tools available")

        result = await client.call_tool(
            "add", {"a": 10, "b": 20}
        )

        assert not result.is_error
        assert result.data == 30

        print("PASS: Calculator returned 30")


if __name__ == "__main__":
    asyncio.run(main())

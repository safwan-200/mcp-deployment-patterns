import asyncio
from fastmcp import Client


async def main():
    async with Client("http://127.0.0.1:8000/mcp") as client:
        print("Connected to MCP HTTP server")

        tools = await client.list_tools()

        print("\nAvailable tools:")
        for tool in tools:
            print(tool.name)

        result = await client.call_tool(
            "add", {"a": 10, "b": 20}
        )

        print("\nCalculator result:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())
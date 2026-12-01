import os
import asyncio
from fastmcp import Client
from fastmcp.exceptions import ToolError

URL = "http://127.0.0.1:8003/mcp"


async def main():
    token_a = os.environ["TENANT_A_TOKEN"]
    token_b = os.environ["TENANT_B_TOKEN"]

    async with Client(URL, auth=token_a) as client_a:

        print("Testing Tenant A rate limit\n")

        for i in range(5):
            result = await client_a.call_tool("get_tenant_data")
            assert not result.is_error
            print(f"PASS: Request {i + 1} allowed")

        try:
            await client_a.call_tool("get_tenant_data")
        except ToolError as error:
            if "Rate limit exceeded" not in str(error):
                raise
            print("PASS: Request 6 rejected")
        else:
            raise AssertionError("Rate limit failed")

        print("\nTesting Tenant B independence")

        async with Client(URL, auth=token_b) as client_b:
            result = await client_b.call_tool("get_tenant_data")
            assert not result.is_error
            assert result.data["company"] == "Company B"
            print("PASS: Tenant B remains unaffected")

        print("\nWaiting 61 seconds for rate limit recovery...")
        await asyncio.sleep(61)

        result = await client_a.call_tool("get_tenant_data")
        assert not result.is_error
        print("PASS: Tenant A access restored")

    print("\nAll rate limiting tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
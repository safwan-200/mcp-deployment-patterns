
import os
import asyncio
import httpx
from fastmcp import Client
from fastmcp.exceptions import ToolError

URL = "http://127.0.0.1:8002/mcp"


async def check_tenant(token, own_id, other_id, company):
    async with Client(URL, auth=token) as client:
        print(f"\nTesting {own_id}")

        result = await client.call_tool("get_tenant_data")
        print("Own data:", result.data)
        assert result.data["company"] == company
        print("PASS: Correct tenant data")

        result = await client.call_tool(
            "access_tenant_data", {"tenant_id": own_id}
        )
        assert result.data["company"] == company
        print("PASS: Own tenant access allowed")

        try:
            await client.call_tool(
                "access_tenant_data",
                {"tenant_id": other_id}
            )
        except ToolError as error:
            if "Cross-tenant access denied" not in str(error):
                raise
            print("PASS: Cross-tenant access denied")
        else:
            raise AssertionError("Cross-tenant access allowed!")


async def main():
    await check_tenant(
        os.environ["TENANT_A_TOKEN"],
        "tenant-a", "tenant-b", "Company A"
    )

    await check_tenant(
        os.environ["TENANT_B_TOKEN"],
        "tenant-b", "tenant-a", "Company B"
    )

    async with httpx.AsyncClient() as client:
        response = await client.get(URL)
        assert response.status_code == 401
        print("\nPASS: Unauthenticated access rejected")

    print("\nAll tenant isolation tests passed!")


if __name__ == "__main__":
    asyncio.run(main())

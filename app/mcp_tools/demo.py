import asyncio

from mcp import Client

from app.mcp_tools.log_server import mcp as log_server
from app.mcp_tools.ticket_server import mcp as ticket_server


async def main():
    async with Client(log_server) as client:
        tools = await client.list_tools()
        print("Log tools:", [tool.name for tool in tools.tools])
        result = await client.call_tool("get_application_logs", {"service": "payment-api"})
        print(result.content[0].text)

    async with Client(ticket_server) as client:
        result = await client.call_tool("list_open_tickets", {})
        print(result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())

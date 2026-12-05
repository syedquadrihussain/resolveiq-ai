import asyncio

from mcp import Client

from app.mcp_tools.log_server import mcp as log_server


def test_log_tool():
    async def run():
        async with Client(log_server) as client:
            return await client.call_tool("get_application_logs", {"service": "vpn"})

    assert "password expired" in asyncio.run(run()).content[0].text

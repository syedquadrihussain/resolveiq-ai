from mcp.server import MCPServer

mcp = MCPServer("ResolveIQ Logs")

SIMULATED_LOGS = {
    "payment-api": "ERROR Database connection timeout\nERROR HTTP 500 on /pay",
    "vpn": "WARN Authentication failed: password expired",
}


@mcp.tool()
def get_application_logs(service: str) -> str:
    """Return simulated error logs for a service."""
    return SIMULATED_LOGS.get(service, "No simulated logs for this service")


if __name__ == "__main__":
    mcp.run()

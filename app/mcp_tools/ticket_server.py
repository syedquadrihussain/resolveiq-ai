from mcp.server import MCPServer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import engine
from app.incidents import IncidentCreate
from app.models import Incident

mcp = MCPServer("ResolveIQ Tickets")


@mcp.tool()
def list_open_tickets() -> str:
    """List open incident tickets."""
    with Session(engine) as session:
        rows = session.scalars(select(Incident).where(Incident.status == "open")).all()
        return "\n".join(f"#{r.id} {r.title} ({r.priority})" for r in rows) or "No open tickets"


@mcp.tool()
def create_ticket(title: str, description: str, priority: str) -> str:
    """Create an incident ticket. Priority is low, medium or high."""
    data = IncidentCreate(title=title, description=description, priority=priority)
    with Session(engine) as session:
        incident = Incident(**data.model_dump())
        session.add(incident)
        session.commit()
        return f"Created ticket #{incident.id}"


if __name__ == "__main__":
    mcp.run()

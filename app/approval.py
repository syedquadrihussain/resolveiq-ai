from typing import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

import app.pending as pending
from app.audit import write_audit


class ApprovalState(TypedDict, total=False):
    request: str
    requested_by: str
    approved: bool
    decided_by: str
    result: str


def request_approval(state: ApprovalState):
    write_audit(state.get("requested_by", "system"), "approval_requested", state["request"])
    return {"approved": False}


def wait_for_human(state: ApprovalState):
    answer = interrupt({"question": f"Approve this action? {state['request']}"})
    return {"approved": answer["decision"] == "approve", "decided_by": answer["by"]}


def run_action(state: ApprovalState):
    if state["approved"]:
        write_audit(state["decided_by"], "approved", state["request"])
        return {"result": f"SIMULATED: {state['request']} completed"}
    write_audit(state["decided_by"], "rejected", state["request"])
    return {"result": "Action rejected. Nothing was changed."}


graph = StateGraph(ApprovalState)
graph.add_node("request_approval", request_approval)
graph.add_node("wait_for_human", wait_for_human)
graph.add_node("run_action", run_action)
graph.add_edge(START, "request_approval")
graph.add_edge("request_approval", "wait_for_human")
graph.add_edge("wait_for_human", "run_action")
graph.add_edge("run_action", END)

# In-memory version: used by tests and by the demo below.
approval_workflow = graph.compile(checkpointer=MemorySaver())

_postgres_workflow = None


def get_workflow():
    """Tests use memory. The real app saves paused workflows in PostgreSQL."""
    global _postgres_workflow
    if pending.use_memory():
        return approval_workflow
    if _postgres_workflow is None:
        from langgraph.checkpoint.postgres import PostgresSaver
        from psycopg.conninfo import make_conninfo
        from psycopg.rows import dict_row
        from psycopg_pool import ConnectionPool

        from app.database import engine

        url = engine.url
        conninfo = make_conninfo(
            user=url.username,
            password=url.password,
            host=url.host,
            port=url.port,
            dbname=url.database,
        )
        pool = ConnectionPool(
            conninfo,
            max_size=5,
            kwargs={"autocommit": True, "prepare_threshold": 0, "row_factory": dict_row},
            open=True,
        )
        saver = PostgresSaver(pool)
        saver.setup()
        _postgres_workflow = graph.compile(checkpointer=saver)
    return _postgres_workflow


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "demo-3"}}
    first = approval_workflow.invoke(
        {"request": "Unlock account for user ravi", "requested_by": "asha"}, config
    )
    print("Paused:", first["__interrupt__"][0].value)
    final = approval_workflow.invoke(
        Command(resume={"decision": "approve", "by": "ravi"}), config
    )
    print("Result:", final["result"])
from langgraph.types import Command

import app.approval as approval


def test_reject_changes_nothing(monkeypatch):
    monkeypatch.setattr(approval, "write_audit", lambda *args: None)
    config = {"configurable": {"thread_id": "t1"}}
    paused = approval.approval_workflow.invoke(
        {"request": "Unlock account", "requested_by": "asha"}, config
    )
    assert "__interrupt__" in paused
    final = approval.approval_workflow.invoke(
        Command(resume={"decision": "reject", "by": "ravi"}), config
    )
    assert final["result"] == "Action rejected. Nothing was changed."

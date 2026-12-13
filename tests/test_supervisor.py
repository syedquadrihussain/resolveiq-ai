from types import SimpleNamespace

import app.supervisor as supervisor


def fake_groq(answer):
    def create(**kwargs):
        message = SimpleNamespace(content=answer)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    def factory(**kwargs):
        return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))

    return factory


def test_decide_accepts_a_valid_helper(monkeypatch):
    monkeypatch.setattr(supervisor, "Groq", fake_groq(" Logs. "))
    assert supervisor.decide({"question": "payment is down", "called": []}) == "logs"
    monkeypatch.setattr(supervisor, "Groq", fake_groq("finish"))
    assert supervisor.decide({"question": "x", "called": ["documents"]}) == "finish"


def test_decide_falls_back_on_bad_answers_and_errors(monkeypatch):
    monkeypatch.setattr(supervisor, "Groq", fake_groq("banana"))
    assert supervisor.decide({"question": "printer", "called": []}) == "documents"
    monkeypatch.setattr(supervisor, "Groq", fake_groq("documents"))
    assert supervisor.decide({"question": "payment error", "called": ["documents"]}) == "logs"

    def broken(**kwargs):
        raise RuntimeError("no network")

    monkeypatch.setattr(supervisor, "Groq", broken)
    assert supervisor.decide({"question": "printer", "called": ["documents"]}) == "finish"


def test_step_limit_stops_without_asking_the_llm(monkeypatch):
    def no_decide(state):
        raise AssertionError("decide must not be called at the step limit")

    monkeypatch.setattr(supervisor, "decide", no_decide)
    state = {"question": "x", "called": ["documents", "logs", "tickets", "documents"]}
    assert supervisor.supervisor_node(state) == {"next": "finish"}


def test_full_run_with_fakes(monkeypatch):
    plan = iter(["documents", "tickets", "finish"])
    monkeypatch.setattr(supervisor, "decide", lambda state: next(plan))
    docs = {"documents": "[vpn.md]\nRestart the client.", "sources": ["vpn.md"]}
    monkeypatch.setattr(supervisor, "fetch_documents", lambda state: docs)
    monkeypatch.setattr(supervisor, "fetch_tickets", lambda state: {"tickets": "#1 VPN issue (high)"})
    monkeypatch.setattr(supervisor, "write_answer", lambda state: {"resolution": "Restart the client. [vpn.md]"})
    result = supervisor.supervisor_workflow.invoke({"question": "Is the VPN problem known?"})
    assert result["called"] == ["documents", "tickets"]
    assert result["sources"] == ["vpn.md"]
    assert result["resolution"] == "Restart the client. [vpn.md]"


def test_a_repeated_choice_ends_the_run(monkeypatch):
    monkeypatch.setattr(supervisor, "decide", lambda state: "logs")
    monkeypatch.setattr(supervisor, "fetch_logs", lambda state: {"service": "vpn", "logs": "WARN x"})
    monkeypatch.setattr(supervisor, "write_answer", lambda state: {"resolution": "done"})
    result = supervisor.supervisor_workflow.invoke({"question": "vpn?"})
    assert result["called"] == ["logs"]
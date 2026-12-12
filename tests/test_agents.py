from types import SimpleNamespace

from langchain_core.documents import Document

import app.agents as agents
from app.agents import format_documents, route_after_knowledge, triage


def fake_groq(answer):
    def create(**kwargs):
        message = SimpleNamespace(content=answer)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    def factory(**kwargs):
        completions = SimpleNamespace(create=create)
        return SimpleNamespace(chat=SimpleNamespace(completions=completions))

    return factory


def test_triage_and_routing():
    assert triage({"question": "VPN is not working"}) == {"service": "vpn"}
    assert route_after_knowledge({"service": "unknown"}) == "resolution"


def test_keyword_match_does_not_call_the_llm(monkeypatch):
    def boom(question):
        raise AssertionError("the LLM must not be called")

    monkeypatch.setattr(agents, "llm_triage", boom)
    assert triage({"question": "Payment API shows error 500"}) == {"service": "payment-api"}


def test_llm_is_asked_when_keywords_find_nothing(monkeypatch):
    monkeypatch.setattr(agents, "llm_triage", lambda question: "payment-api")
    assert triage({"question": "Cards are being declined"}) == {"service": "payment-api"}


def test_llm_triage_accepts_only_known_services(monkeypatch):
    monkeypatch.setattr(agents, "Groq", fake_groq(" Payment-API. "))
    assert agents.llm_triage("anything") == "payment-api"
    monkeypatch.setattr(agents, "Groq", fake_groq("banana"))
    assert agents.llm_triage("anything") == "unknown"

    def broken(**kwargs):
        raise RuntimeError("no network")

    monkeypatch.setattr(agents, "Groq", broken)
    assert agents.llm_triage("anything") == "unknown"


def test_format_documents_lists_sources():
    docs = [
        Document(page_content="Check the logs.", metadata={"source": "payment-api.md"}),
        Document(page_content="Restart the client.", metadata={"source": "vpn.md"}),
    ]
    text, sources = format_documents(docs)
    assert sources == ["payment-api.md", "vpn.md"]
    assert "[vpn.md]" in text
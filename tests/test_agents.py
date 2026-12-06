from langchain_core.documents import Document

from app.agents import format_documents, route_after_knowledge, triage


def test_triage_and_routing():
    assert triage({"question": "VPN is not working"}) == {"service": "vpn"}
    assert route_after_knowledge({"service": "unknown"}) == "resolution"


def test_format_documents_lists_sources():
    docs = [
        Document(page_content="Check the logs.", metadata={"source": "payment-api.md"}),
        Document(page_content="Restart the client.", metadata={"source": "vpn.md"}),
    ]
    text, sources = format_documents(docs)
    assert sources == ["payment-api.md", "vpn.md"]
    assert "[vpn.md]" in text

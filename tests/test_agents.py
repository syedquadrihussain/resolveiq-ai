from app.agents import route_after_knowledge, triage


def test_triage_and_routing():
    assert triage({"question": "VPN is not working"}) == {"service": "vpn"}
    assert route_after_knowledge({"service": "unknown"}) == "resolution"

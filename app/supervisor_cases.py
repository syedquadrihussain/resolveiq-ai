"""Frozen test questions for the supervisor. Written before the supervisor was built."""

CASES = [
    {"question": "Payment API shows error 500, what do the logs say and what should I do?", "source": "payment-api.md", "must_call": ["documents", "logs"], "must_not_call": ["tickets"]},
    {"question": "Checkout keeps failing for customers, is there a database problem?", "source": "payment-api.md", "must_call": ["documents", "logs"], "must_not_call": ["tickets"]},
    {"question": "Why can't I log in to the VPN? I think my password may have expired", "source": "vpn.md", "must_call": ["documents", "logs"], "must_not_call": ["tickets"]},
    {"question": "The VPN says authentication failed", "source": "vpn.md", "must_call": ["documents", "logs"], "must_not_call": ["tickets"]},
    {"question": "Are there any open tickets about the VPN?", "routing_only": True, "must_call": ["tickets"], "must_not_call": []},
    {"question": "I changed my password but my phone keeps locking my account", "source": "account-lockout.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "How do I get the VPN client onto a new laptop, and what if it is missing in the portal?", "source": "vpn-install.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "What should I do before my password expires?", "source": "password-expiry.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "The printer on our floor shows as offline", "source": "printer.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "How big can a mailbox be before it stops sending mail?", "source": "mailbox-full.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "The Wi-Fi keeps asking for the password again and again", "source": "wifi.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "My laptop freezes when I open many programs", "source": "slow-laptop.md", "must_call": ["documents"], "must_not_call": ["logs", "tickets"]},
    {"question": "How do I order a new office chair?", "not_found": True, "must_call": [], "must_not_call": ["logs", "tickets"]},
    {"question": "What is the guest Wi-Fi password?", "not_found": True, "must_call": [], "must_not_call": ["logs", "tickets"]},
    {"question": "How do I book a meeting room for next week?", "not_found": True, "must_call": [], "must_not_call": ["logs", "tickets"]},
    {"question": "Payments are failing and the VPN is down too, where do I start?", "source": "payment-api.md", "also": "vpn.md", "must_call": ["documents", "logs"], "must_not_call": ["tickets"]},
    {"question": "Customers can't pay, did someone deploy something recently?", "source": "payment-api.md", "must_call": ["documents", "logs"], "must_not_call": ["tickets"]},
    {"question": "Is a VPN problem already reported, and what can I try meanwhile?", "source": "vpn.md", "must_call": ["documents", "tickets"], "must_not_call": []},
    {"question": "Do open tickets exist for payment errors?", "routing_only": True, "must_call": ["tickets"], "must_not_call": []},
    {"question": "List the open tickets", "routing_only": True, "must_call": ["tickets"], "must_not_call": ["logs"]},
]
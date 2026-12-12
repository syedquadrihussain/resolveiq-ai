import re
import time

from app.agents import workflow

CASES = [
    {"question": "Payment API shows error 500", "source": "payment-api.md"},
    {"question": "VPN is not working", "source": "vpn.md"},
    {"question": "I forgot my password", "source": "password.md"},
    {"question": "The office printer is broken", "source": "printer.md"},
    {"question": "How do I change the BIOS on the CEO laptop?", "not_found": True},
]

CASES += [
    {"question": "I cannot connect to the VPN", "source": "vpn.md"},
    {"question": "VPN keeps disconnecting", "source": "vpn.md"},
    {"question": "My VPN login is rejected", "source": "vpn.md"},
    {"question": "How do I reset my password?", "source": "password.md"},
    {"question": "My account is locked", "source": "account-lockout.md"},
    {"question": "The payment service is returning internal server errors", "source": "payment-api.md"},
    {"question": "Checkout is failing with error 500", "source": "payment-api.md"},
    {"question": "Do I need approval to roll back the payment API?", "source": "payment-api.md"},
    {"question": "How do I set up the office Wi-Fi?", "source": "wifi.md"},
    {"question": "My laptop is very slow", "source": "slow-laptop.md"},
    {"question": "How do I request annual leave?", "not_found": True},
    {"question": "Email is not syncing on my phone", "source": "email.md"},
    {"question": "How do I install Microsoft Office?", "not_found": True},
    {"question": "The meeting room projector is not working", "not_found": True},
    {"question": "Where can I find the company holiday calendar?", "not_found": True},
]
CASES += [
    {"question": "My mails are stuck and nothing new arrives on my phone", "source": "email.md"},
    {"question": "I cannot reach the company network from home", "source": "vpn.md"},
    {"question": "I typed the wrong login details too many times and now I am locked out", "source": "account-lockout.md"},
    {"question": "Customers cannot pay and the checkout service is crashing", "source": "payment-api.md"},
    {"question": "My computer takes ages to open any program", "source": "slow-laptop.md"},
    {"question": "I sent a document to print but nothing comes out of the machine", "source": "printer.md"},
    {"question": "I cannot join the wireless network in meeting room 3", "source": "wifi.md"},
    {"question": "The last release broke payments, can we go back to the old version?", "source": "payment-api.md"},
    {"question": "How do I reset the router at my home?", "not_found": True},
    {"question": "Who approves purchase requests for new monitors?", "not_found": True},
]
CASES += [
    {"question": "The VPN says my sign-in code is wrong", "source": "vpn-mfa.md"},
    {"question": "I got a new phone and the VPN rejects my authenticator codes", "source": "vpn-mfa.md"},
    {"question": "How long am I blocked after three wrong VPN codes?", "source": "vpn-mfa.md"},
    {"question": "The VPN connects but everything loads very slowly", "source": "vpn-slow.md"},
    {"question": "Should I open large shared files over the VPN?", "source": "vpn-slow.md"},
    {"question": "I got a new laptop and need to install the VPN client", "source": "vpn-install.md"},
    {"question": "The software portal does not show the VPN client", "source": "vpn-install.md"},
    {"question": "How often do passwords expire?", "source": "password-expiry.md"},
    {"question": "Which reminders do I get before my password expires?", "source": "password-expiry.md"},
    {"question": "How long does a locked account take to unlock by itself?", "source": "account-lockout.md"},
    {"question": "Outlook says my mailbox is full and I cannot send mail", "source": "mailbox-full.md"},
    {"question": "How big can a mailbox be before it cannot send mail?", "source": "mailbox-full.md"},
]
INVENTED_WORDS = ("telnet", "psql", "sudo", "systemctl", "ssh")
SOURCE_TAG = r"\[([\w\-]+\.md)\]"


def check_answer(case, result):
    problems = []
    text = result["resolution"]
    if case.get("not_found"):
        if "could not find this in the documents" not in text.lower():
            problems.append("should say it could not find the answer")
        return problems

    cited = set(re.findall(SOURCE_TAG, text))
    if case["source"] not in cited:
        problems.append(f"missing source {case['source']}")
    if not cited <= set(result["sources"]):
        problems.append("cites a document that was not found by the search")
    for word in INVENTED_WORDS:
        if word in text.lower():
            problems.append(f"invented word: {word}")
    for line in text.splitlines():
        if line.strip() and not re.search(SOURCE_TAG, line):
            problems.append(f"line without source: {line.strip()[:50]}")
    return problems


def main():
    passed = 0
    for case in CASES:
        try:
            result = workflow.invoke({"question": case["question"]})
            problems = check_answer(case, result)
        except Exception as error:
            problems = [f"error: {error}"]
        passed += not problems
        print("PASS" if not problems else "FAIL", "-", case["question"])
        for problem in problems:
            print("     ", problem)
        time.sleep(4)
    print(f"\nScore: {passed}/{len(CASES)}")


if __name__ == "__main__":
    main()

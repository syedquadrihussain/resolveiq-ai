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
    {"question": "My account is locked", "source": "password.md"},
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

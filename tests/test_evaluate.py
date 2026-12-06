from app.evaluate import check_answer


def test_good_answer_passes():
    case = {"source": "payment-api.md"}
    result = {"resolution": "Check the logs. [payment-api.md]", "sources": ["payment-api.md"]}
    assert check_answer(case, result) == []


def test_invented_command_fails():
    case = {"source": "payment-api.md"}
    result = {"resolution": "Run telnet db-host 5432", "sources": ["payment-api.md"]}
    assert check_answer(case, result) != []


def test_not_found_case():
    case = {"not_found": True}
    result = {"resolution": "I could not find this in the documents.", "sources": []}
    assert check_answer(case, result) == []

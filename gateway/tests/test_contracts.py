import pytest

from app.nlu.schema import NluValidationError, find_money_keys, validate_nlu

VALID_BILL = {
    "intent": "bill",
    "language": "mr",
    "needs_clarification": False,
    "items": [
        {
            "spoken_name": "sakhar",
            "quantity": 2,
            "unit": "kg",
            "confidence": 0.94,
        }
    ],
}

VALID_EXPENSE = {
    "intent": "expense",
    "language": "hi",
    "needs_clarification": False,
    "expense": {"category": "kiraya", "amount": 8000},
}


def test_valid_bill_output_passes():
    validate_nlu(VALID_BILL)


def test_valid_expense_output_passes():
    validate_nlu(VALID_EXPENSE)


def test_valid_clarification_output_passes():
    validate_nlu(
        {
            "intent": "unknown",
            "language": "mixed",
            "needs_clarification": True,
            "clarification_question": "Cheeni ya chana?",
        }
    )


@pytest.mark.parametrize(
    "payload",
    [
        {**VALID_BILL, "price": 5000},
        {**VALID_BILL, "totalPaise": 16000},
        {**VALID_BILL, "profit": 200},
        {
            **VALID_BILL,
            "items": [
                {
                    "spoken_name": "sakhar",
                    "quantity": 2,
                    "unit": "kg",
                    "confidence": 0.94,
                    "unit_price": 5000,
                }
            ],
        },
        {
            **VALID_BILL,
            "query": {"type": "day_close", "params": {"total": 16000}},
        },
    ],
)
def test_money_fields_are_rejected(payload):
    with pytest.raises(NluValidationError):
        validate_nlu(payload)


def test_unknown_intent_is_rejected():
    with pytest.raises(NluValidationError):
        validate_nlu({**VALID_BILL, "intent": "refund"})


def test_missing_language_is_rejected():
    payload = {key: value for key, value in VALID_BILL.items() if key != "language"}
    with pytest.raises(NluValidationError):
        validate_nlu(payload)


def test_negative_quantity_is_rejected():
    payload = {
        **VALID_BILL,
        "items": [
            {
                "spoken_name": "sakhar",
                "quantity": -2,
                "unit": "kg",
                "confidence": 0.94,
            }
        ],
    }
    with pytest.raises(NluValidationError):
        validate_nlu(payload)


def test_money_key_scan_reaches_every_depth():
    payload = {"a": [{"b": {"Total_Paise": 1}}]}
    assert find_money_keys(payload) == ["Total_Paise"]

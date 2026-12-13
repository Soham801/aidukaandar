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


def test_query_item_reference_passes():
    validate_nlu(
        {
            "intent": "query",
            "language": "mr",
            "needs_clarification": False,
            "query": {"type": "item_price", "item": "sakhar"},
        }
    )


@pytest.mark.parametrize(
    "query",
    [
        {"type": "item_price", "params": {"sakhar": {"rupees_per_kg": 50}}},
        {"type": "item_price", "rate": 5000},
        {"type": "day_close", "params": {}},
    ],
)
def test_free_form_query_objects_are_rejected(query):
    with pytest.raises(NluValidationError):
        validate_nlu(
            {
                "intent": "query",
                "language": "mr",
                "needs_clarification": False,
                "query": query,
            }
        )


def test_bill_intent_requires_items():
    with pytest.raises(NluValidationError):
        validate_nlu(
            {"intent": "bill", "language": "mr", "needs_clarification": False}
        )


def test_expense_intent_requires_expense():
    with pytest.raises(NluValidationError):
        validate_nlu(
            {"intent": "expense", "language": "mr", "needs_clarification": False}
        )


def test_expense_amount_is_rejected_for_a_bill():
    with pytest.raises(NluValidationError):
        validate_nlu({**VALID_BILL, "expense": {"category": "kiraya", "amount": 8000}})


def test_gateway_app_imports():
    from app.main import app

    assert app.title == "AIDukaandar gateway"


"""Strict validation for parser output.

The parser may name items, quantities and spoken expense amounts. It may never
produce a price, a line total, a bill total or a profit. Validation is two
layers: a recursive ban on known money key names, then a closed JSON schema.
Every object in the schema is closed, so an unlisted key cannot carry a value
through an open params bag.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

SCHEMA_PATH = (
    Path(__file__).resolve().parents[3] / "contracts" / "nlu_result.schema.json"
)

FORBIDDEN_MONEY_KEYS = {
    "price",
    "prices",
    "pricepaise",
    "unitprice",
    "unitpricepaise",
    "linetotal",
    "linetotalpaise",
    "subtotal",
    "subtotalpaise",
    "total",
    "totalpaise",
    "profit",
    "profitpaise",
    "tax",
    "taxpaise",
}


class NluValidationError(ValueError):
    """Raised when parser output violates the contract."""


def load_schema() -> dict[str, Any]:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _normalise(key: str) -> str:
    return key.replace("_", "").replace("-", "").lower()


def find_money_keys(payload: Any) -> list[str]:
    """Return every key that looks like a money value, at any depth."""
    found: list[str] = []
    if isinstance(payload, dict):
        for key, value in payload.items():
            if _normalise(str(key)) in FORBIDDEN_MONEY_KEYS:
                found.append(str(key))
            found.extend(find_money_keys(value))
    elif isinstance(payload, list):
        for value in payload:
            found.extend(find_money_keys(value))
    return found


def validate_nlu(payload: Any) -> None:
    """Validate one parser result, raising NluValidationError on any breach."""
    money_keys = find_money_keys(payload)
    if money_keys:
        raise NluValidationError(
            f"parser output may not contain money keys: {sorted(set(money_keys))}"
        )

    validator = Draft202012Validator(load_schema())
    errors = sorted(validator.iter_errors(payload), key=lambda error: error.path)
    if errors:
        raise NluValidationError(
            "; ".join(error.message for error in errors[:3])
        )

"""Validate the self-recorded golden evidence set (T0).

The test recomputes every line total from quantity and rate in integer paise
with half-up rounding, independently of the Dart pricing engine, and checks
the hand-written expected totals. It also guards the fixtures against GST
fields, floating-point money values, and missing language coverage.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GOLDEN_PATH = ROOT / "eval" / "cases" / "golden" / "bills.json"
TEXT_PATH = ROOT / "eval" / "cases" / "text" / "utterances.json"
BASELINE_PATH = ROOT / "eval" / "baseline.md"
CONSENT_PATH = ROOT / "eval" / "consent.md"

BASE_UNITS = {
    "kg": 1000,
    "g": 1,
    "litre": 1000,
    "ml": 1,
    "piece": 1,
    "packet": 1,
    "dozen": 12,
    "bundle": 1,
}
DIMENSIONS = {
    "kg": "mass",
    "g": "mass",
    "litre": "volume",
    "ml": "volume",
    "piece": "count",
    "packet": "count",
    "dozen": "count",
    "bundle": "count",
}
PACK_UNITS = {"packet", "bundle"}
MODES = {"loose_rate", "packed_mrp", "packed_shop_price"}
LANGUAGES = {"mr", "hi", "mixed"}
GOLDEN_KEYS = {"schema_version", "currency", "money_unit", "rounding", "source", "bills"}
BILL_KEYS = {"id", "note", "lines", "expected_total_paise"}
UTTERANCE_KEYS = {"schema_version", "source", "languages", "reviewed_by", "utterances"}
# Key tokens that would mean a money computation or personal data leaked into a
# fixture. Matched as substrings so "gst_rate", "tax_paise" and "customer_name"
# cannot slip past an exact-name check.
FORBIDDEN_TOKENS = (
    "gst",
    "hsn",
    "tax",
    "cgst",
    "sgst",
    "igst",
    "cess",
    "customer",
    "phone",
)
DEVANAGARI = re.compile(r"[\u0900-\u097f]")
LATIN = re.compile(r"[A-Za-z]")
# A spoken price would mean the language model is being handed money.
PRICE_WORDS = re.compile(r"(₹|रुपय|रुपए|किंमत|भाव|\bprice\b|\btotal\b)", re.IGNORECASE)


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _round_half_up(numerator: int, denominator: int) -> int:
    assert denominator > 0
    sign = -1 if numerator < 0 else 1
    return sign * ((abs(numerator) + denominator // 2) // denominator)


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _recompute_line(line: dict) -> int:
    numerator = (
        line["unit_price_paise"]
        * line["quantity_milli"]
        * BASE_UNITS[line["quantity_unit"]]
    )
    denominator = 1000 * BASE_UNITS[line["rate_unit"]]
    return _round_half_up(numerator, denominator)


def _walk(obj: object, path: str = ""):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield f"{path}/{key}", str(key), value
            yield from _walk(value, f"{path}/{key}")
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from _walk(value, f"{path}/{index}")


GOLDEN = _load(GOLDEN_PATH)
UTTERANCES = _load(TEXT_PATH)
BILLS = GOLDEN["bills"]
BILL_BY_ID = {bill["id"]: bill for bill in BILLS}


def test_golden_has_twenty_unique_bills():
    assert len(BILLS) == 20
    ids = [bill["id"] for bill in BILLS]
    assert len(set(ids)) == 20
    assert sorted(ids) == [f"B{n:02d}" for n in range(1, 21)]


def test_no_gst_tax_or_personal_data_fields_anywhere():
    assert set(GOLDEN) == GOLDEN_KEYS, set(GOLDEN) ^ GOLDEN_KEYS
    assert set(UTTERANCES) == UTTERANCE_KEYS, set(UTTERANCES) ^ UTTERANCE_KEYS
    for path, key, _ in _walk(GOLDEN):
        lowered = key.lower()
        assert not any(
            token in lowered for token in FORBIDDEN_TOKENS
        ), f"forbidden key {key} at {path}"
    for path, key, _ in _walk(UTTERANCES):
        lowered = key.lower()
        assert not any(
            token in lowered for token in FORBIDDEN_TOKENS
        ), f"forbidden key {key} at {path}"
    for bill in BILLS:
        assert set(bill) <= BILL_KEYS, f"{bill['id']} has unknown keys: {set(bill) - BILL_KEYS}"


def test_no_floating_point_money_values():
    for path, _, value in _walk(GOLDEN):
        assert not isinstance(value, float), f"float value at {path}"


def test_every_line_is_integer_paise_and_recomputes_to_expected():
    allowed = {
        "item",
        "mode",
        "quantity_milli",
        "quantity_unit",
        "rate_unit",
        "unit_price_paise",
        "mrp_paise",
        "expected_line_paise",
        "expected_mrp_warning",
    }
    for bill in BILLS:
        assert bill["lines"], f"{bill['id']} has no lines"
        for index, line in enumerate(bill["lines"]):
            where = f"{bill['id']}[{index}]"
            assert set(line) <= allowed, f"{where} has unknown keys: {set(line) - allowed}"
            assert isinstance(line["item"], str) and line["item"].strip(), where
            assert line["mode"] in MODES, where
            assert _is_int(line["quantity_milli"]) and line["quantity_milli"] > 0, where
            assert _is_int(line["unit_price_paise"]) and line["unit_price_paise"] > 0, where
            assert _is_int(line["expected_line_paise"]), where
            assert line["expected_line_paise"] >= 0, where

            qty_unit = line["quantity_unit"]
            rate_unit = line["rate_unit"]
            assert qty_unit in BASE_UNITS, where
            assert rate_unit in BASE_UNITS, where
            assert DIMENSIONS[qty_unit] == DIMENSIONS[rate_unit], where
            if qty_unit != rate_unit:
                assert not (
                    qty_unit in PACK_UNITS or rate_unit in PACK_UNITS
                ), f"{where} converts pack units without a pack size"

            if line["mode"] == "loose_rate":
                assert "mrp_paise" not in line, f"{where} loose_rate must not carry MRP"
            else:
                assert _is_int(line.get("mrp_paise")), f"{where} requires integer MRP"
                assert line["mrp_paise"] > 0, where
                if line["mode"] == "packed_shop_price":
                    assert line["unit_price_paise"] <= line["mrp_paise"], where

            assert _recompute_line(line) == line["expected_line_paise"], where

            expected_warning = (
                line["mode"] != "loose_rate"
                and line.get("mrp_paise") is not None
                and line["unit_price_paise"] > line["mrp_paise"]
            )
            assert expected_warning == bool(line.get("expected_mrp_warning", False)), where


def test_bill_total_equals_sum_of_hand_computed_lines():
    for bill in BILLS:
        assert _is_int(bill["expected_total_paise"]), bill["id"]
        total = sum(line["expected_line_paise"] for line in bill["lines"])
        assert total == bill["expected_total_paise"], bill["id"]


def test_all_three_pricing_modes_and_every_unit_are_exercised():
    modes = {line["mode"] for bill in BILLS for line in bill["lines"]}
    assert modes == MODES
    units = {line["quantity_unit"] for bill in BILLS for line in bill["lines"]}
    assert units == set(BASE_UNITS)
    warnings = [
        (bill["id"], line["item"])
        for bill in BILLS
        for line in bill["lines"]
        if line.get("expected_mrp_warning")
    ]
    assert warnings, "expected at least one above-MRP warning case"


def test_half_up_rounding_tie_is_recorded_by_hand():
    bill = BILL_BY_ID["B10"]
    line = bill["lines"][0]
    assert line["unit_price_paise"] == 3333
    assert line["quantity_milli"] == 1500
    assert line["expected_line_paise"] == 5000
    assert bill["expected_total_paise"] == 5000


def test_fifty_typed_utterances_cover_every_bill_and_language():
    utterances = UTTERANCES["utterances"]
    assert len(utterances) == 50
    ids = [utterance["id"] for utterance in utterances]
    assert len(set(ids)) == 50

    counts = {language: 0 for language in LANGUAGES}
    referenced = set()
    for utterance in utterances:
        where = utterance["id"]
        assert set(utterance) == {"id", "language", "text", "expected_bill"}, where
        assert utterance["language"] in LANGUAGES, where
        counts[utterance["language"]] += 1
        text = utterance["text"]
        assert isinstance(text, str) and text.strip(), where
        if utterance["language"] in {"mr", "hi"}:
            assert DEVANAGARI.search(text), f"{where} must be written in Devanagari"
        else:
            assert DEVANAGARI.search(text), f"{where} must contain Devanagari"
            assert LATIN.search(text), f"{where} must contain an English loanword"
        assert utterance["expected_bill"] in BILL_BY_ID, where
        referenced.add(utterance["expected_bill"])

    assert counts == {"mr": 20, "hi": 20, "mixed": 10}, counts
    assert referenced == set(BILL_BY_ID), "every bill needs at least one utterance"


def test_utterances_do_not_state_prices_and_are_semantically_reviewed():
    # The parser may never be handed a price, so a fixture utterance must not
    # state one. Semantic match of quantity and item is checked by independent
    # review, recorded in the fixture's reviewed_by field.
    assert UTTERANCES.get("reviewed_by", "").strip()
    for utterance in UTTERANCES["utterances"]:
        assert not PRICE_WORDS.search(
            utterance["text"]
        ), f"{utterance['id']} states a price: {utterance['text']}"


def test_evidence_notes_exist():
    baseline = BASELINE_PATH.read_text(encoding="utf-8")
    consent = CONSENT_PATH.read_text(encoding="utf-8")
    assert "20" in baseline and "50" in baseline and "98" in baseline
    assert "not yet measured" in baseline.lower()
    assert "consent" in consent.lower() and "30" in consent

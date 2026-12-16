# Baseline accuracy — T0

Status: **the fixture set is complete; pipeline accuracy is not yet measured.**
No ASR, parser or voice pipeline exists at T0, so there is no system to score.
This document is the yardstick, not a result.

## Inventory

| Artefact | Count | Path |
|---|---|---|
| Golden bills with hand-computed paise totals | 20 | `eval/cases/golden/bills.json` |
| Typed utterances (20 Marathi, 20 Hindi, 10 mixed) | 50 | `eval/cases/text/utterances.json` |
| Recorded audio of third parties | 0 | `eval/cases/audio/` (empty by design) |
| Validator | 1 | `eval/tests/test_evidence.py` |

## Method

- Every line total and bill total was computed **by hand** in integer paise, with
  half-up rounding on a tie. `B10` records the only tie: 3333 paise/kg × 1.5 kg
  = 4999.5 paise → 5000 paise.
- `eval/tests/test_evidence.py` recomputes each line from quantity and rate with
  integer arithmetic **independently of the Dart engine**, and checks the
  hand-written totals. A mismatch fails the T0 gate.
- Coverage: all three pricing modes (`loose_rate`, `packed_mrp`,
  `packed_shop_price`), all eight units, above-MRP cases (`B11`, `B12`), and
  fractional kilograms, grams, millilitres and dozens.
- Fixtures carry no GST, tax, HSN or GSTIN field, and no floating-point money.

## Results

| Measure | Target | Current |
|---|---|---|
| Exact bill totals | ≥ 98 % (NFR-2) | not yet measured |
| Exact line totals | ≥ 98 % | not yet measured |
| Voice latency p50 / p95 | ≤ 1.5 s / ≤ 2.5 s (NFR-1) | not yet measured |
| Cost per bill | ≤ ₹0.50 (NFR-8) | not yet measured |

The first measurement lands in T2, when one real provider returns entities for
these utterances. T12 reports the full accuracy, latency and cost numbers
against this same set.

## What this set does not cover

- Field audio: noise, dialects, rushed speech and code-switching beyond the ten
  mixed examples. That needs the pilot recordings, which are out of scope until
  the pilot.
- Items outside the starter list, and shops with a different price book.
- Multi-day book keeping, udhaar and expenses; those belong to T6–T7.

## Change protocol

Fixtures are append-only. A wrong expected total is corrected in a commit that
states the arithmetic, and the validator must still pass. Never edit a fixture
to make a failing pipeline pass.

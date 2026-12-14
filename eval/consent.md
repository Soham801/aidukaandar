# Consent record — T0

## Who

The only speaker in this evidence set is the builder. There are no customers,
family members, helpers or pilot shopkeepers in it.

## What was recorded

| Data | Present at T0 | Basis |
|---|---|---|
| Typed Marathi, Hindi and mixed utterances | Yes, 50 | Builder's own text, no personal data |
| Builder's own voice audio | No | Deferred; self-consent is recorded below for when it starts |
| Any other person's voice | No | Needs written consent first; out of scope until the pilot |
| Customer names, phone numbers, addresses | No | Never placed in fixtures |

## Consent basis

- **Self-use:** the builder is the first user of the app and consents to his own
  utterances being used as test fixtures.
- **Third parties:** no recording of another person may be added to
  `eval/cases/audio/` without their recorded consent. A consent note must name
  the speaker, the purpose, the retention period, and how to withdraw.
- **Withdrawal:** any speaker can withdraw, and their audio and transcripts are
  deleted from the fixtures in the same commit that records the withdrawal.

## Retention and storage

- Raw audio, once it exists, is deleted within **30 days** of capture (NFR-6).
- Transcripts and books are encrypted at rest and stay in an India region once
  the gateway stores them (NFR-6, DPDP Act 2023).
- Fixtures never contain live customer data; they contain item names, quantities
  and prices only.

## Scope limit

This record covers T0 only. Consent in the shipped app — the screen shown before
the first bill, export and delete paths — is T14 and must not be assumed from
this file.

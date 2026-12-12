# Product specification — AIDukaandar

> Status: draft. A coding agent must not implement product code until this specification is approved through Genesis.
>
> This is the lean MVP contract. The detailed reference lives in `docs/spec.md` (110 user stories, schema, APIs, tests) and `docs/plan.md` (research, architecture, phases, risks). This file cites them instead of duplicating them.

## Problem

A kirana shopkeeper runs his business on mental arithmetic, a calculator, and a paper diary. Every customer triggers a chain of manual work: remember the price, multiply by quantity, add the lines, handle change, and later reconstruct the day's sales, expenses, and profit. Mistakes cost money and trust, and the diary never answers "what did I earn today?"

Existing POS apps are too complex and English-first for a shopkeeper with a budget Android phone, patchy 4G, and a customer waiting at the counter. General voice assistants cannot do reliable money math and cannot show a total to the customer. The shopkeeper needs one button, one spoken sentence, a correct total he can confirm, and an honest end-of-day summary.

## Users

- **Shopkeeper (primary):** owner-operator of a single-counter kirana or general store in Maharashtra. Speaks Marathi, Hindi, or a mix with English loanwords. Uses a ₹8,000–12,000 Android phone with patchy 4G; reads Devanagari but types slowly.
- **Counter helper (secondary):** a family member who bills customers and must not change prices or settings.
- **Customer (tertiary):** stands at the counter, sees the total on screen, and hears it read back.
- **Developer (first user):** the solo builder, using the app in his own shop before any pilot.

## Functional requirements

- FR-1: The shopkeeper presses and holds one button and speaks items, quantities, and units in one utterance, in Marathi, Hindi, or English loanwords; the app shows a live transcript and builds a draft bill from it.
- FR-2: The draft line prices and bill total are computed by code from the shop's price book in integer paise. The language model output is limited to intent and entities and never contains a price, total, or profit.
- FR-3: Each item is priced as `loose_rate` (shop-set ₹ per kg, litre, or piece, no MRP), `packed_mrp` (sell price defaults to printed MRP), or `packed_shop_price` (shop-set price at or below MRP).
- FR-4: The shopkeeper can add, edit, and deactivate items and their spoken aliases by voice or keypad, starting from a 20-item starter list.
- FR-5: Before commit the app shows and reads back the lines and total; "haan" or "sahi hai" commits, "nahi" or "galat" starts a correction, and silence triggers one repeat then an error state.
- FR-6: Before commit the shopkeeper can change a quantity, remove the last line, or cancel the draft by voice; the bill is recomputed after every correction.
- FR-7: A committed bill is immutable; it can be undone within 30 seconds, which voids it with an audit entry; a later void requires a reason and is never a delete.
- FR-8: The shopkeeper can list committed bills by date and open a bill to see its lines and total. The document is labelled a bill or estimate, not a tax invoice.
- FR-9: The shopkeeper can add an expense by voice or keypad with a category and an amount in paise, and can correct or delete it.
- FR-10: The shopkeeper can record a credit sale against a customer name, list pending udhaar, and settle it in whole or in part; receivables stay accurate.
- FR-11: On request the app reports the day's sales, bill count, expenses, gross profit, margin, pending udhaar, and expected cash, and saves the result as a snapshot.
- FR-12: Billing works with no network through a keypad, draft bills survive a crash, and queued bills sync exactly once when the network returns.
- FR-13: The app understands and replies in Marathi or Hindi per utterance and allows switching language mid-conversation.
- FR-14: The app provides phone OTP sign-in, language choice, shop name, and a device PIN; a limited counter role can bill but cannot change prices or settings.
- FR-15: The shopkeeper can show a static UPI QR for the shop at checkout so the customer can pay from their own UPI app; the app does not process, confirm, or reconcile the payment automatically.
- FR-16: The shopkeeper can share a committed bill as a WhatsApp message; the message contains the shop name, bill number, date, each line, and the exact total, and makes no claim that payment was confirmed.

## Non-functional requirements

- NFR-1: p50 ≤ 1.5 s and p95 ≤ 2.5 s per voice turn, measured from end of speech to first spoken or displayed total.
- NFR-2: ≥ 98% exact total match on the golden bill suite, with unit and rounding errors counted as failures.
- NFR-3: ≥ 90% of in-domain item utterances resolve without a clarification question on the shopkeeper's own price book.
- NFR-4: The app runs on Android 8+ with 2 GB RAM and ships as an APK no larger than 30 MB.
- NFR-5: 100% of billing flows are usable offline through the keypad, and sync never creates a duplicate bill.
- NFR-6: Raw audio is deleted within 30 days, transcripts and books are encrypted at rest, and all data stays in an India region under DPDP consent.
- NFR-7: ≥ 99.5% crash-free sessions, zero loss of committed bills, TLS 1.2+ in transit, shop-scoped tenant isolation, and an audit log for price changes and voids.
- NFR-8: ≤ ₹0.50 per bill on the paid stack; the pilot runs within free tiers.

## Constraints

- Solo student builder, part-time, 18–22 weeks; the product is free for self-use with no subscription in v1.
- Android only, built with Flutter, targeting budget devices on patchy 4G.
- Cloud ASR, TTS, and LLM behind `ASRProvider`, `TTSProvider`, and `LLMProvider` interfaces; LiveKit Agents orchestrates, Gemini Live free tier and Sarvam are the pilot providers.
- All money is stored and computed in integer paise; floating point is forbidden on money paths.
- The language model receives item names and aliases only, never prices; it must not compute money.
- No GST: v1 issues a plain bill or estimate, never a statutory tax invoice.
- Languages are limited to Marathi and Hindi with English loanwords for a Maharashtra pilot.
- India data residency and DPDP Act 2023 obligations apply from the first pilot bill.
- Vendor details, schema, APIs, and testing decisions are in `docs/spec.md`; research and phase sequencing are in `docs/plan.md`.
- No card data and no payment-gateway integration: UPI is a static QR scanned in the customer's own app, and no payment is auto-confirmed or reconciled.

## Non-goals

- GST invoices, GST return filing, e-invoicing, and a `tax_profile`; all are future scope.
- Subscriptions, plan management, payment-gateway integration, automatic payment confirmation, and any billing to the shopkeeper. (Static UPI QR display and WhatsApp bill sharing are in scope.)
- Phone call or IVR channel; v1 is the Android app plus push-to-talk only.
- Multi-store or chain management; one shop per device.
- Inventory forecasting, purchase-order automation, and promised stock accuracy.
- On-device ASR or TTS; offline mode is keypad-only.
- Customer app, loyalty, marketing, e-commerce, and distributor price sync.
- Customer returns and credit notes in v1; voids cover mistakes.
- Always-on wake word; v1 uses press-and-hold push-to-talk.

## Acceptance criteria

- AC-1: 20 scripted Marathi and Hindi utterances produce the 20 expected bills with exact integer-paise totals through the full voice pipeline.
- AC-2: Billing a `packed_mrp` item above its MRP shows a warning and does not commit silently; billing at or below MRP commits normally.
- AC-3: Over the golden set, every captured model output passes a schema that rejects price, total, and profit fields, and no computed total originates from the model.
- AC-4: 50 scripted turns on the pilot device measure p50 ≤ 1.5 s and p95 ≤ 2.5 s end of speech to total.
- AC-5: A bill undone within 30 seconds becomes void with an audit entry; after 30 seconds undo is unavailable and a void requires a reason.
- AC-6: 10 bills created offline sync on reconnect exactly once, and the server bill count equals the local count with no duplicates.
- AC-7: For a seeded day of bills, expenses, and udhaar, the day close matches hand-computed sales, expenses, gross profit, margin, pending udhaar, and expected cash to the paise.
- AC-8: A 100-bill session on an Android 8, 2 GB device completes with ≥ 99.5% crash-free sessions and an APK of 30 MB or less.
- AC-9: The same 10-item basket spoken in Marathi, in Hindi, and in mixed Marathi–Hindi–English produces the same bill total.
- AC-10: Every generated bill is labelled a bill or estimate and contains no GSTIN, HSN, or tax breakup fields.
- AC-11: Opening the UPI QR shows the shop's configured static QR, and no card, gateway, or automatic payment-confirmation flow is invoked.
- AC-12: Sharing a committed bill on WhatsApp produces a message containing the shop name, bill number, date, every line, and the exact integer-paise total.

## Risks

- **Misrecognition** of items or numbers in a noisy shop can produce a wrong bill in front of a customer. Mitigation: confidence thresholds, disambiguation instead of guessing, read-back before commit, keypad fallback.
- **A public wrong total** breaks trust faster than any feature can rebuild it. Mitigation: deterministic pricing, explicit confirmation, 30-second undo, void with audit.
- **The model leaking into money math** would undermine the core guarantee. Mitigation: no prices in the prompt, strict output schema, code-only totals, reconciliation tests.
- **Patchy 4G or vendor outage** can stall billing. Mitigation: offline keypad is a first-class path, provider fallback, idempotent sync.
- **Dialect spread** within Maharashtra may exceed the golden set. Mitigation: record Marathi and code-mixed utterances in Phase 0 and test both languages.
- **Budget-device fragmentation** can hurt stability or size. Mitigation: Android 8+ floor, APK budget, a small named test-device matrix.
- **Free-tier exhaustion** can break daily self-use. Mitigation: usage caps, short replies, cached phrases, measured cost per bill.
- **Scope creep** toward GST, payments, and multi-store delays the only thing that matters: a trustworthy daily bill.
- **Privacy and consent** failures expose customer data. Mitigation: DPDP consent, 30-day audio deletion, encryption, India residency.

## Open questions

- Which Maharashtra town hosts the first 20 shops? The builder lives in a tier-3 city and has not chosen yet; the answer sets the Marathi dialect (Varhadi/Vidarbha, Ahirani/Khandesh, standard Pune, or Kolhapuri) and the Phase 0 golden dataset. Deferred to Phase 0 field research.

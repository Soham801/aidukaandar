# AI Dukaandar — Product & Technical Specification

> **Artifact type:** Matt Pocock `/to-spec` (Problem → Solution → User Stories → Implementation Decisions → Testing Decisions → Out of Scope)
> **Companion document:** `plan.md` (QRSPI plan, research, phases, risks)
> **Status:** Decisions resolved 11 Dec 2026 (see §8.1); ready for implementation planning
> **Date:** 11 December 2026
> **Owner:** Product + Voice AI
> **Working title:** AI Dukaandar
> **Tagline:** *Bolo, bill ban jayega.*

---

## 1. Problem Statement

A kirana shopkeeper in India runs his business on mental arithmetic, a calculator, and a paper diary. Every customer triggers a chain of manual work: remember the price, multiply by quantity, add the lines, handle change, and later reconstruct the day's sales, expenses, and profit. This is slow, error-prone, and invisible. He cannot answer "what did I earn today?" without digging through a diary, and he cannot tell a customer a confident total without a calculator.

Existing POS apps are too complex, too English-first, and too form-heavy for a shopkeeper with a ₹10,000 Android phone, patchy 4G, and a customer waiting at the counter. Voice assistants are either general-purpose chatbots that cannot do reliable money math, or phone-call bots that cannot show a total to the customer.

The result: the shopkeeper keeps doing manual calculations, loses margin to mistakes, and never gets a clear picture of his business.

In Maharashtra, the shopkeeper may speak **Marathi, Hindi, or a mix of both with English loanwords**. Most items are **loose** (sugar, rice, dal, oil) with a shop-set rate per kg or litre; only **branded packs** carry an MRP. There are no fixed shelf prices the way a supermarket has them. GST is usually irrelevant at this scale — the customer pays what the shopkeeper says, and a plain bill is enough.

---

## 2. Solution

A voice-first Android app with **one large push-to-talk button**.

The shopkeeper speaks naturally — in Marathi, Hindi, or a mix: *"Do kilo cheeni, ek kilo chawal, teen packet coffee"* / *"दोन किलो साखर, एक किलो तांदूळ."* The agent:

1. Transcribes the speech.
2. Extracts items, quantities, and units.
3. Resolves them against the shop's **price book** (names and aliases the shopkeeper saved earlier).
4. Calculates the bill **deterministically in code** using the saved sell prices, unit conversions, and rounding rules.
5. Reads the total back and shows it in large type for the customer to see.
6. Saves the bill on confirmation, updates the ledger, and optionally shares it on WhatsApp.

At the end of the day the shopkeeper says *"aaj ka hisaab"* and gets sales, expenses, profit, margin, and pending udhaar (credit). He can add expenses and update prices by voice.

**The defining constraint:** the language model only extracts intent and entities. It never sees, guesses, or computes prices, totals, or profit. All money math is deterministic code. This is what makes the product safe to use in front of a customer.

**Why this is different:** it is not an accounting package and not a chatbot. It replaces the calculator and the diary with a single voice loop, while keeping the shopkeeper in control of every number.

---

## 3. Domain Glossary

These terms are canonical. Code, UI, prompts, and tests must use them consistently.

| Term | Definition | Not to be confused with |
|---|---|---|
| **Shop** | One retail business, the tenant boundary | Device, user |
| **Shopkeeper** | Owner/operator; primary user | Customer |
| **Customer** | Person buying from the shop | Shopkeeper |
| **Item** | A sellable good with a canonical name | Alias, brand |
| **Alias** | A spoken name that resolves to an Item | Item name |
| **Unit** | kg, g, litre, ml, piece, packet, dozen, bundle | Pack |
| **Pack** | A packaged item with a pack size (e.g. 1 packet = 500 g) | Loose item |
| **Loose item** | Item sold by weight/volume from bulk | Pack |
| **Branded item** | Packaged good with a printed MRP | Loose item |
| **Pricing mode** | How an item is priced: `loose_rate`, `packed_mrp`, or `packed_shop_price` | Unit |
| **Rate unit** | The unit the price is quoted in: ₹/kg, ₹/litre, ₹/piece, ₹/packet | Unit |
| **Shop price** | Price the shopkeeper sets; may be below MRP for an offer | MRP |
| **Price Book** | The shop's catalog of items with sell and cost prices | Bill |
| **Sell Price** | Price charged to the customer per unit | MRP, cost price |
| **Cost Price** | Price the shop paid per unit | Sell price |
| **MRP** | Maximum retail price printed on a pack | Sell price |
| **Line** | One item + quantity + unit + unit price on a bill | Bill |
| **Bill** | A set of lines with a total | Tax invoice |
| **Draft Bill** | Unconfirmed bill under construction | Committed bill |
| **Committed Bill** | Confirmed bill; immutable except void/credit note | Draft bill |
| **Void** | Cancel a committed bill with an audit trail | Delete |
| **Credit Note** | Return/refund document against a committed bill | Void |
| **Expense** | Money spent by the shop | Cost of goods sold |
| **Sale** | Revenue from a committed bill | Profit |
| **Ledger Entry** | A money movement: sale, expense, cash, receivable | Bill |
| **Udhaar** | Credit given to a customer; a receivable | Discount |
| **Day Close** | End-of-day snapshot: sales, expenses, profit, cash | Bill |
| **Profit** | Sales − cost of goods sold − expenses | Cash in drawer |
| **Margin** | Profit ÷ sales | Markup |
| **Stock Movement** | Inventory in/out | Sale |
| **Utterance** | One spoken input | Turn |
| **Turn** | One user + agent exchange | Session |
| **Session** | A continuous voice interaction, from mic open to idle | Turn |
| **Intent** | What the user wants: bill, expense, day close, price update, query, undo, confirm, cancel | Entity |
| **Entity** | An item, quantity, unit, amount, or date extracted from speech | Intent |
| **Confidence** | Parser/resolver certainty, 0–1 | Accuracy |
| **Disambiguation** | Asking which item is meant | Correction |
| **Correction** | Modifying a line by voice | Undo |
| **Undo** | Reverting the last action within a short window | Void |
| **Fallback** | Manual keypad mode when AI is unavailable | Failure |
| **Pilot Shop** | A shop in the closed 20-shop pilot | Beta shop |

---

## 4. User Stories

A long, numbered list covering all aspects of the product. Each story is written from the user's perspective.

### Onboarding and setup

1. As a shopkeeper, I want to install the app and sign in with my phone number, so that I do not have to remember a password.
2. As a shopkeeper, I want to choose my language on the first screen, so that the app speaks to me in a language I understand.
3. As a shopkeeper, I want to set my shop name and address, so that bills and summaries carry my identity.
4. As a shopkeeper, I want to add my top 20 items by voice, so that I can start billing in minutes.
5. As a shopkeeper, I want a starter list of common kirana items, so that I do not have to name everything from scratch.
6. As a shopkeeper, I want to set a sell price and a cost price for each item, so that the app can calculate both bills and profit.
7. As a shopkeeper, I want to set the unit for each item (kg, packet, piece, litre), so that quantities are interpreted correctly.
8. As a shopkeeper, I want to mark an item as loose or packed, so that "2 kilo" and "2 packet" mean the right thing.
9. As a shopkeeper, I want to set a pack size for packaged items, so that the app can convert between packets and weight when needed.
10. As a shopkeeper, I want to skip or edit any onboarding step, so that I am not forced into a long setup.
11. As a shopkeeper, I want a short guided tour with audio, so that I understand the one button and the confirmation step.
12. As a shopkeeper, I want to set a device PIN, so that my books are not open to anyone who picks up my phone.
13. As a family member helping at the counter, I want a limited mode with the same billing flow, so that I can bill without changing prices or settings.

### Price book

14. As a shopkeeper, I want to add a new item by voice ("cheeni pachaas rupaye kilo"), so that updating my catalog is as easy as talking.
15. As a shopkeeper, I want to update a price by voice ("cheeni pachaas se pachpan karo"), so that I never sell at an old price.
16. As a shopkeeper, I want to see the old and new price before confirming an update, so that I do not change it by mistake.
17. As a shopkeeper, I want the price change to take effect from a date I choose, so that past bills are not affected.
18. As a shopkeeper, I want to add spoken aliases for an item ("chini", "sugar", "cheeni"), so that the agent understands how my customers and I speak.
19. As a shopkeeper, I want the app to learn a new alias when I correct it, so that the same mistake does not happen twice.
20. As a shopkeeper, I want to search and edit items on a simple list, so that I can fix things without voice.
21. As a shopkeeper, I want to deactivate an item I no longer sell, so that it stops appearing in billing.
22. As a shopkeeper, I want to see which items have no price or no unit, so that I can fix gaps before billing.
23. As a shopkeeper, I want to import items from a photo of my rate list, so that setup is faster (stretch goal).
24. As a shopkeeper, I want to see a warning if I try to bill an item with no price, so that I do not quote a wrong amount.

### Billing

25. As a shopkeeper, I want to press one button and speak the items, so that billing is faster than a calculator.
26. As a shopkeeper, I want to see a live transcript while I speak, so that I know the app is listening.
27. As a shopkeeper, I want the agent to read the total back to me, so that I can confirm before telling the customer.
28. As a shopkeeper, I want to see each item as a chip with quantity and line total, so that I can spot a mistake at a glance.
29. As a shopkeeper, I want the total shown in very large type, so that the customer can see it from across the counter.
30. As a shopkeeper, I want to say "haan" or "sahi hai" to confirm the bill, so that saving is hands-free.
31. As a shopkeeper, I want to say "nahi" or "galat" to correct the bill, so that a mistake does not become final.
32. As a shopkeeper, I want to bill multiple items in one sentence, so that I do not have to repeat the button for every item.
33. As a shopkeeper, I want the agent to ask "aur kuch?" after a short list, so that I can add more items naturally.
34. As a shopkeeper, I want to add an item mid-bill without starting over, so that interruptions do not cost me.
35. As a shopkeeper, I want to bill loose items by weight and packed items by packet in the same bill, so that mixed baskets work.
36. As a shopkeeper, I want the app to handle "aadha kilo", "paav kilo", "dedh kilo", and "do kilo", so that I can speak the way I normally do.
37. As a shopkeeper, I want the app to handle dozen and piece for eggs, biscuits, and similar items, so that units match my trade.
38. As a shopkeeper, I want to apply a discount to a line or the whole bill, so that I can offer a deal.
39. As a shopkeeper, I want to choose cash, UPI, or udhaar as the payment mode, so that my day close is accurate.
40. As a shopkeeper, I want to see a static UPI QR at checkout, so that the customer can pay without me typing an amount.
41. As a shopkeeper, I want to share the bill on WhatsApp, so that the customer has a record.
42. As a shopkeeper, I want the app to work when the customer is talking in the background, so that I do not bill the wrong person's order.
43. As a shopkeeper, I want a clear "listening" and "thinking" state, so that I know when to speak and when to wait.

### Corrections and safety

44. As a shopkeeper, I want to change a quantity by voice ("cheeni teen kilo karo"), so that I can fix a misheard number.
45. As a shopkeeper, I want to remove the last line by voice ("pichla hatao"), so that I can undo a wrong item.
46. As a shopkeeper, I want to undo a saved bill within a short window, so that an accidental confirmation is recoverable.
47. As a shopkeeper, I want to void a bill with a reason, so that my records stay honest without deleting history.
48. As a shopkeeper, I want the agent to ask which item I mean when two items sound similar, so that it never silently guesses.
49. As a shopkeeper, I want the agent to repeat a number slowly when I ask ("dobara bolo"), so that I can verify a total.
50. As a shopkeeper, I want the agent to never invent a price, so that I can trust every total it says.
51. As a shopkeeper, I want a clear error message and a keypad fallback when the AI fails, so that I can still bill the customer.
52. As a shopkeeper, I want every correction to be logged, so that the app learns my language over time.

### Daily close and books

53. As a shopkeeper, I want to say "aaj ka hisaab" and hear my sales, expenses, and profit, so that I know how the day went.
54. As a shopkeeper, I want to see the number of bills and the average bill value, so that I understand my day.
55. As a shopkeeper, I want to see gross profit and margin, so that I know what I actually earned.
56. As a shopkeeper, I want to see pending udhaar by customer, so that I can follow up.
57. As a shopkeeper, I want to add an expense by voice ("aaj kiraya aath hazaar diya"), so that my profit is accurate.
58. As a shopkeeper, I want expenses grouped by category (rent, electricity, transport, misc), so that I can see where money goes.
59. As a shopkeeper, I want to correct or delete an expense, so that a wrong entry does not distort my books.
60. As a shopkeeper, I want the day close saved as a snapshot, so that later price changes do not rewrite history.
61. As a shopkeeper, I want to see a simple cash reconciliation ("cash box mein ₹X hona chahiye"), so that I can spot a shortfall.
62. As a shopkeeper, I want to export my bills and expenses as CSV, so that I can share them with my CA.
63. As a shopkeeper, I want to see a weekly and monthly summary, so that I can spot trends.
64. As a shopkeeper, I want to hear the summary read aloud, so that I do not have to read a screen.

### Udhaar (credit)

65. As a shopkeeper, I want to record a sale as udhaar with a customer name, so that I remember who owes me.
66. As a shopkeeper, I want to see all pending udhaar, so that I can collect.
67. As a shopkeeper, I want to mark an udhaar as paid, so that my receivables stay accurate.
68. As a shopkeeper, I want to send a polite payment reminder on WhatsApp, so that I do not have to call.
69. As a shopkeeper, I want to add a partial payment, so that part-payments are handled correctly.

### Language and voice

70. As a shopkeeper, I want to speak Hindi, Hinglish, or Indian English, so that I can use my natural language.
71. As a shopkeeper, I want the agent to reply in the language I spoke, so that the conversation feels natural.
72. As a shopkeeper, I want the agent to understand common shop words ("packet", "kilo", "MRP", "udhaar"), so that I do not have to translate.
73. As a shopkeeper, I want the agent to handle my regional accent, so that I am not forced to imitate a newsreader.
74. As a shopkeeper, I want the voice to be clear and slow enough in a noisy shop, so that the customer hears the total.
75. As a shopkeeper, I want to interrupt the agent and correct it, so that I stay in control.
76. As a shopkeeper, I want a "repeat" command, so that I can hear the total again.

### Offline and reliability

77. As a shopkeeper, I want to bill with a keypad when the internet is down, so that the customer is never kept waiting.
78. As a shopkeeper, I want offline bills to sync automatically when the network returns, so that my books are complete.
79. As a shopkeeper, I want the app to resume a draft bill after a crash or call, so that I do not lose the order.
80. As a shopkeeper, I want the app to warn me when the voice service is unavailable, so that I know to switch to keypad.
81. As a shopkeeper, I want the app to work on a budget Android phone, so that I do not need to buy a new device.
82. As a shopkeeper, I want the app to use little data, so that my recharge lasts.

### Trust, privacy, and compliance

83. As a shopkeeper, I want a clear consent screen for voice recordings, so that I know what is stored and for how long.
84. As a shopkeeper, I want my raw audio deleted after a short period, so that my customers' conversations are not kept forever.
85. As a shopkeeper, I want my data stored in India, so that it is protected under Indian law.
86. As a shopkeeper, I want to export or delete my data, so that I control it.
87. As a shopkeeper, I want the app to not share my prices or sales with anyone, so that my business stays private.
88. As a shopkeeper, I want a clear disclaimer that the app produces a bill/estimate, not a statutory tax invoice, so that I am not misled.
89. As a shopkeeper, I want a GST setting for when I need it, so that I can enable tax fields later.
90. As a shopkeeper, I want an audit trail of price changes and voids, so that I can resolve disputes.

### Admin, support, and business

91. As a shopkeeper, I want to contact support on WhatsApp from the app, so that I can get help in my language.
92. *(Future — not in v1)* As a shopkeeper, I want to see my subscription status and renewal date, so that I am not surprised.
93. *(Future — not in v1)* As a shopkeeper, I want to pay by UPI autopay, so that renewal is automatic.
94. *(Future — not in v1)* As a shopkeeper, I want a free trial, so that I can decide before paying.
95. As a support agent, I want to see a shop's recent errors and transcripts (with consent), so that I can debug quickly.
96. As a product manager, I want an eval dashboard of accuracy and latency, so that I can see regressions before users do.
97. As a product manager, I want every correction stored as a potential test case, so that the product improves with use.
98. As a product manager, I want feature flags per shop, so that I can roll out changes safely.

### Marathi, MRP, and self-use (added 11 Dec 2026)

99. As a Marathi-speaking shopkeeper, I want to speak Marathi, so that I can bill naturally.
100. As a Marathi-speaking shopkeeper, I want the agent to reply in Marathi, so that the customer understands the total.
101. As a shopkeeper, I want to switch between Marathi and Hindi mid-conversation, so that I do not have to repeat myself.
102. As a shopkeeper, I want to set a rate per kg for loose sugar, rice, and dal, so that the bill matches my rate.
103. As a shopkeeper, I want to store the MRP for branded items, so that I can sell at MRP without checking the pack.
104. As a shopkeeper, I want the app to warn me if I try to sell a branded item above MRP, so that I stay within the law.
105. As a shopkeeper, I want to sell a branded item below MRP for an offer, so that I can run a promotion.
106. As a shopkeeper, I want loose items to have no MRP field, so that the app does not force a meaningless number.
107. As a shopkeeper, I want the bill to show MRP only for branded items, so that the customer is not confused.
108. As a shopkeeper, I want a plain bill, not a GST invoice, so that I do not need GST registration to use the app.
109. As a shopkeeper, I want to enable GST later if my turnover crosses the threshold, so that I do not have to change apps.
110. As a shopkeeper, I want the app to be free for my own use, so that I can try it without a subscription.

---

## 5. Implementation Decisions

### 5.1 Modules and responsibilities

| Module | Responsibility | Must not do |
|---|---|---|
| **App shell** | Onboarding, one-screen voice UI, bill review, history, settings, offline keypad | Business math |
| **Voice gateway** | Session, auth, audio streaming, state machine, rate limits | Parse or price |
| **ASR adapter** | Speech → text, streaming partials, language detect | Interpret intent |
| **NLU parser** | Text → strict JSON intent + entities | Produce prices or totals |
| **Catalog resolver** | Map spoken names to Items; confidence; disambiguation | Guess silently |
| **Pricing engine** | Units, packs, discounts, GST, rounding, totals | Call an LLM |
| **Billing service** | Draft, commit, correct, undo, void, credit note | Delete history |
| **Books service** | Expenses, ledger, udhaar, day close, reports | Recompute past snapshots |
| **Sync service** | Offline queue, idempotency, conflict rules | Lose a bill |
| **Platform** | Observability, eval harness, feature flags, admin | Store raw audio forever |

### 5.2 Key interfaces (conceptual)

- `Transcribe(audioStream) → TranscriptEvent[]` (partial + final, language, confidence)
- `Parse(transcript, shopContext) → IntentResult` (strict JSON, validated)
- `Resolve(spokenName, shopId) → Resolution` (itemId?, confidence, candidates)
- `Price(lines, shopSettings) → PriceResult` (subtotal, discount, tax, roundOff, total)
- `CommitBill(draft, idempotencyKey) → Bill`
- `VoidBill(billId, reason) → Bill`
- `RecordExpense(expense) → Expense`
- `DayClose(shopId, date) → DayCloseSnapshot`
- `Sync(batch) → SyncResult`

### 5.3 Data schema (MVP)

```
shops(id, name, language, gst_enabled, round_off_mode, created_at)
users(id, shop_id, phone, role, pin_hash, created_at)
items(id, shop_id, name_local, pricing_mode, rate_unit, pack_size,
      sell_price_paise, cost_price_paise, mrp_paise NULL,
      gst_rate NULL, is_loose, active, updated_at)
item_aliases(id, item_id, alias, language, source, created_at)
bills(id, shop_id, ts, status, subtotal_paise, discount_paise, tax_paise,
      round_off_paise, total_paise, payment_mode, idempotency_key)
bill_lines(id, bill_id, item_id, qty, unit, unit_price_paise, line_total_paise)
expenses(id, shop_id, category, amount_paise, note, ts, source)
ledger_entries(id, shop_id, ts, type, ref_type, ref_id, amount_paise)
udhaar(id, shop_id, customer_name, phone, amount_paise, due_date,
       settled_at, paid_paise)
stock_movements(id, item_id, qty, direction, ref_type, ref_id, ts)
voice_events(id, shop_id, transcript, parse_json, confidence, corrected,
             created_at, audio_deleted_at)
audit_log(id, shop_id, actor_id, action, entity, entity_id,
          before_json, after_json, ts)
```

Rules:
- Money is **integer paise**. No floats.
- `bills.status ∈ {draft, committed, void, credited}`.
- `bill_lines` are immutable after commit; corrections create a new version or a void + reissue.
- `day_closes` snapshot stores computed totals so later price changes do not rewrite history.
- Every write carries an `idempotency_key` to survive retries.

### 5.3a Pricing modes and GST (resolved)

**Three pricing modes cover the real shop:**

| Mode | Used for | Price source | MRP |
|---|---|---|---|
| `loose_rate` | Sugar, rice, dal, oil, spices | Shopkeeper's rate per kg/litre/piece | None |
| `packed_mrp` | Biscuits, soap, cold drinks, packaged coffee | Printed MRP | Required; sell price defaults to MRP |
| `packed_shop_price` | Packed item on offer | Shopkeeper's price | Optional reference; may be below MRP |

Rules:
- A `loose_rate` item has **no MRP** and never shows an MRP warning.
- A `packed_mrp` item **warns** if `sell_price_paise > mrp_paise` (Legal Metrology rule); it does not silently allow it.
- A `packed_shop_price` item may be below MRP; never above MRP for a branded pack.
- The bill shows MRP as a reference line only for branded items.

**GST:** off by default. v1 produces a **plain bill/estimate**, not a tax invoice. If a shop later needs GST, add a `tax_profile` (GSTIN, HSN, rate, invoice series) and a tax-invoice template; the core bill does not change. Do not claim GST compliance before a CA reviews the template.

### 5.4 API contracts

**Auth**
- `POST /v1/auth/otp/request` `{phone}` → `{requestId}`
- `POST /v1/auth/otp/verify` `{requestId, otp, deviceId}` → `{token, shop}`

**Voice**
- `POST /v1/sessions` `{shopId, language}` → `{sessionId, wsUrl, expiresAt}`
- `WS /v1/voice?sessionId=...` — client sends audio frames; server sends events:
  - `asr.partial` `{text}`
  - `asr.final` `{text, language, confidence}`
  - `nlu.result` `{intent, entities, needsClarification}`
  - `catalog.resolve` `{lines, unresolved[], confidence}`
  - `bill.draft` `{lines, subtotal, total}`
  - `tts.chunk` `{audio}`
  - `error` `{code, message, recoverable}`

**Price book**
- `GET /v1/items?query=` → `{items[]}`
- `POST /v1/items` `{nameLocal, pricingMode, rateUnit, packSize, sellPricePaise, costPricePaise, mrpPaise?, ...}` → `{item}`
- `PATCH /v1/items/{id}` `{...}` → `{item}`
- `POST /v1/items/{id}/aliases` `{alias, language}` → `{alias}`
- `POST /v1/items/import` `{imageUrl}` → `{jobId}` (stretch)

**Bills**
- `POST /v1/bills` `{lines, paymentMode, idempotencyKey}` → `{bill}`
- `PATCH /v1/bills/{id}/lines/{lineId}` `{qty, unit}` → `{bill}`
- `POST /v1/bills/{id}/confirm` → `{bill}`
- `POST /v1/bills/{id}/void` `{reason}` → `{bill}`
- `POST /v1/bills/{id}/credit-note` `{lines, reason}` → `{creditNote}`
- `GET /v1/bills?date=` → `{bills[]}`
- `GET /v1/bills/{id}` → `{bill}`

**Books**
- `POST /v1/expenses` `{category, amountPaise, note, ts}` → `{expense}`
- `GET /v1/expenses?from=&to=` → `{expenses[]}`
- `POST /v1/udhaar` `{customerName, phone?, amountPaise, dueDate}` → `{udhaar}`
- `POST /v1/udhaar/{id}/settle` `{amountPaise}` → `{udhaar}`
- `GET /v1/day-close?date=` → `{snapshot}`
- `POST /v1/day-close` `{date}` → `{snapshot}`
- `GET /v1/reports/summary?period=week|month` → `{summary}`

**Sync**
- `POST /v1/sync` `{since, changes[]}` → `{serverChanges[], conflicts[]}`

**Health**
- `GET /v1/health` → `{status, providers}`

### 5.5 Voice state machine

```
IDLE
  └─ press mic ─▶ LISTENING
LISTENING
  ├─ speech ─▶ TRANSCRIBING
  └─ silence timeout ─▶ IDLE
TRANSCRIBING
  └─ final transcript ─▶ PARSING
PARSING
  ├─ valid intent ─▶ RESOLVING
  ├─ ambiguous ─▶ DISAMBIGUATING
  └─ unknown ─▶ ERROR
RESOLVING
  ├─ all resolved ─▶ CONFIRMING
  ├─ some unresolved ─▶ DISAMBIGUATING
  └─ none resolved ─▶ ERROR
DISAMBIGUATING
  ├─ answer ─▶ RESOLVING
  └─ timeout ─▶ ERROR
CONFIRMING
  ├─ "haan" ─▶ COMMITTED
  ├─ "nahi" ─▶ CORRECTING
  └─ silence ─▶ CONFIRMING (one retry) ─▶ ERROR
CORRECTING
  └─ updated lines ─▶ CONFIRMING
COMMITTED
  └─ undo window (30 s) ─▶ VOIDED
ERROR
  └─ recover ─▶ IDLE | FALLBACK
```

Rules:
- One active session per device.
- Barge-in allowed while TTS is speaking; the agent stops and listens.
- Every state transition is logged with timestamps for latency analysis.
- Timeouts: 8 s silence in LISTENING; 5 s in CONFIRMING; 10 s in DISAMBIGUATING.

### 5.6 NLU contract (strict JSON)

The LLM receives the transcript and a compact shop context (item names + aliases only; **no prices**). It must return:

```json
{
  "intent": "bill | expense | day_close | price_update | query | undo | confirm | cancel | unknown",
  "language": "hi | en | mixed",
  "items": [
    {
      "spoken_name": "cheeni",
      "quantity": 2,
      "unit": "kg",
      "confidence": 0.93
    }
  ],
  "expense": { "category": "rent", "amount": 8000, "note": "kiraya" },
  "query": { "type": "day_close | item_price | udhaar", "params": {} },
  "needs_clarification": false,
  "clarification_question": null
}
```

Validation rules:
- Reject unknown intents; map to `unknown`.
- Reject negative quantities; map to `unknown` with clarification.
- Reject missing units; ask.
- Reject prices or totals in the output; the parser is not allowed to emit them.
- Retry once on invalid JSON with a repair prompt; then fall back to keypad.

### 5.7 Catalog resolver rules

1. Normalize: lowercase, strip fillers ("ka", "ki", "thoda", "please"), transliterate Devanagari ↔ Latin.
2. Exact alias match → confidence 1.0.
3. Fuzzy match (Levenshtein ≤ 2 for short names) → confidence 0.7–0.9.
4. Phonetic match (Indic phonetic keys) → confidence 0.6–0.85.
5. Embedding similarity (optional) → confidence 0.5–0.8.
6. If top score ≥ 0.85 and margin over second ≥ 0.15 → auto-resolve.
7. If top score 0.6–0.85 or margin < 0.15 → disambiguate with the top 3 candidates.
8. If top score < 0.6 → ask "Yeh item nahi mila; add karein?" and offer keypad.
9. On correction, store the chosen alias with `source = learned`.

### 5.8 Pricing rules

- All values in paise; use integer arithmetic; round half-up at the line and bill level.
- Unit conversion table: 1 kg = 1000 g; 1 litre = 1000 ml; 1 dozen = 12 pieces.
- Loose item: `line_total = round(qty_in_base_unit × price_per_base_unit)`.
- Packed item: if the spoken unit is "packet", use `pack_price`; if the spoken unit is weight, convert via `pack_size` and use the per-unit price; if ambiguous, ask.
- Loose items use the shop's `rate_unit` price; there is no MRP comparison.
- `packed_mrp` items default to MRP; warn if the sell price is above MRP.
- `packed_shop_price` items may be below MRP; never above MRP for branded packs.
- GST is off by default; if enabled, compute a separate tax breakup and emit a tax invoice only when a `tax_profile` exists.
- Discount: line-level or bill-level, capped at line total; never negative.
- GST (if enabled): shop setting for inclusive/exclusive; compute tax breakup; do not change the total unless configured.
- Round-off: nearest ₹1 or ₹0.50 per shop setting; show the adjustment explicitly.
- Total = sum(line totals) − discount + tax + round-off.
- A bill with zero lines cannot be committed.
- A total above a configurable ceiling (e.g. ₹1,00,000) requires explicit confirmation.

### 5.9 Provider abstraction

Every voice provider sits behind an interface so we can swap without rewriting:

```
ASRProvider: transcribe(stream) → events
TTSProvider: synthesize(text, voice, language) → audio stream
LLMProvider: parse(transcript, schema) → json
```

Implementations: Sarvam, Gemini Live, Bhashini, Whisper/Piper (self-host). Selection is per-shop config with a global fallback order. Health checks drive failover.

### 5.10 Security and privacy

- Phone OTP + device PIN; no passwords.
- TLS 1.2+ in transit; AES-256 at rest.
- Shop-level tenant isolation; every query scoped by `shop_id`.
- Raw audio stored max 30 days, then deleted; transcripts retained for accuracy and support with consent.
- DPDP Act 2023: consent screen, purpose limitation, data-principal access/delete, breach notification.
- India data residency (`ap-south-1`).
- No card data; UPI via static QR or PSP redirect.
- Audit log for price changes, voids, credits, and role changes.
- Admin access is least-privilege and logged.

### 5.11 Error handling and fallback

- Every error has a user-facing message in the shop's language, plus a recovery action.
- Recoverable errors: retry, repeat, correct, keypad.
- Non-recoverable: keypad-only mode with a banner.
- Never lose a draft bill: persist after every line.
- If the LLM is down, the keypad still bills; if the ASR is down, the keypad still bills; if the DB is down, queue locally.
- Circuit breaker per provider; failover to the next provider.
- Client retries with exponential backoff and idempotency keys.

---

## 6. Testing Decisions

### 6.1 What makes a good test

- Test **external behaviour**, not implementation details.
- A test should fail for a real user-visible reason, not because a private function was renamed.
- Prefer the **highest seam** possible: the billing API, the pricing engine's public function, the resolver's public interface.
- Keep tests deterministic; no live vendor calls in CI (use recorded fixtures).
- One behaviour per test; arrange–act–assert; no sleeps.
- Property-based tests for money math; golden tests for language.

### 6.2 Test seams

| Seam | What it covers | Why here |
|---|---|---|
| **Pricing engine** | Units, packs, discounts, GST, rounding, totals | Pure, deterministic, highest-value |
| **Catalog resolver** | Alias matching, confidence, disambiguation | Isolates language from pricing |
| **NLU parser** | JSON schema, intent, entities, invalid output | Contract with the LLM |
| **Billing service** | Draft → commit → correct → undo → void | User-visible lifecycle |
| **Day close** | Sales, expenses, profit, udhaar, snapshot | Trust-critical |
| **API** | Auth, items, bills, expenses, sync | Client contract |
| **Voice E2E** | Audio → transcript → total → confirm | The actual product |
| **Sync** | Offline queue, conflicts, idempotency | Data integrity |

### 6.3 Test matrix

| Layer | Type | Examples |
|---|---|---|
| Pricing | Unit + property-based | 2 kg × ₹50 = ₹100; 500 g × ₹50/kg = ₹25; 3 packets × ₹30; loose rate vs packed MRP; above-MRP warning; below-MRP offer; rounding; GST only when enabled; discount cap |
| Resolver | Unit + golden | "cheeni" → sugar; "chini" → sugar; "chana" → gram; ambiguous "dal" → ask |
| NLU | Contract + golden | Valid JSON; invalid JSON repair; unknown intent; negative qty |
| Billing | Integration | Commit, correct, undo, void, credit note, idempotency |
| Books | Integration | Expense add/delete; day close matches ledger; udhaar settle |
| API | Contract | Status codes, auth, tenant isolation, pagination |
| Voice E2E | Golden audio | 100 recorded utterances with expected bills |
| Sync | Integration | Offline bill syncs once; conflict resolution; no duplicates |
| Performance | Load | p50/p95 latency; 100 concurrent sessions |
| Security | Manual + automated | OTP, PIN, tenant isolation, audio retention |

### 6.4 Golden dataset

- 500 consented utterances from Phase 0, covering:
  - 50+ items, **Marathi + Hindi + English loanwords**; both Devanagari and Roman script.
  - Number formats: "do", "2", "12", "bees", "pachaas", "sau".
  - Units: kg, g, packet, piece, dozen, litre.
  - Noise: quiet, shop, crowd, TV.
  - Corrections: "nahi", "galat", "teen karo".
- 100 recorded audio files for E2E.
- 20 golden bills with exact expected totals.
- Every production correction is a candidate test case.

### 6.5 Acceptance gates

| Gate | Test evidence |
|---|---|
| G1 | 20 scripted bills, ≥ 90% total accuracy, p50 < 2 s |
| G2 | 5 shopkeepers onboard unaided; 90% alias match |
| G3 | 50 real bills; correction < 15%; zero data loss |
| G4 | 7-day reconciliation; 100% match |
| G5 | ₹8k Android on 3G; 99% crash-free |
| G6 | 20 shops; ≥ 60% voice bills; ≥ 60% weekly retention |
| G7 | 200 shops; ≥ 20% paying; churn < 10%/month |

### 6.6 Prior art

Greenfield repository. No existing test suite. The pricing engine and resolver should be built test-first (red-green-refactor), because they are pure and high-risk. The voice E2E harness is built in Phase 0, before the app, so accuracy is measured from day one.

---

## 7. Out of Scope

- Full double-entry accounting and statutory financial statements.
- GST return filing and e-invoicing; GST invoices in v1.
- Subscription billing, payments, and plan management in v1.
- Inventory forecasting and purchase-order automation.
- Multi-store / chain management.
- Customer-facing app, loyalty, and marketing.
- Card payments and full payment-gateway integration (static UPI QR only).
- E-commerce / delivery integration.
- Distributor price sync (later).
- Voice cloning or custom brand voices.
- Always-on wake word (v1 uses push-to-talk).
- On-device ASR/TTS (v1 uses cloud; offline is keypad-only).
- Languages beyond Marathi/Hindi (with English loanwords) in the MVP.
- Phone-call/IVR channel in v1 (later).
- Desktop/web POS.

---

## 8. Further Notes

### 8.1 Resolved decisions (11 Dec 2026)

| # | Question | Answer |
|---|---|---|
| Q1 | Pilot city + language | **Maharashtra; Marathi + Hindi.** One city. |
| Q2 | Channel | **Android app** (push-to-talk). |
| Q3 | GST | **Off by default**; plain bill/estimate. Future toggle. |
| Q4 | Team + timeline | **Solo student, AI agents + subagents**, 18–22 weeks part-time. |
| Q5 | Pricing | **Free for self-use**; future monetization only. |

**Implementation note:** the app is a billing and books assistant, not a tax-invoice system. A GST profile is a later feature, not a v1 dependency.

### 8.2 Assumptions

- Shopkeeper has an Android 8+ phone with a working mic and 4G most of the day.
- Prices are stable enough to be maintained in a price book.
- The shopkeeper is willing to confirm each bill with a word.
- The customer is physically present and can see the screen.
- **Marathi + Hindi** cover the pilot; English loanwords are common; other languages are later.
- Most items are **loose** with a shop-set rate; only branded packs carry an MRP.
- GST is not required for the pilot; a plain bill is acceptable.
- The app is **free for self-use**; payment is a future hypothesis, not a v1 requirement.

### 8.3 Decision records (ADRs)

| ADR | Decision | Why | Reversible? |
|---|---|---|---|
| ADR-001 | Deterministic pricing; LLM never does math | Trust and correctness | Hard |
| ADR-002 | Push-to-talk, not wake word | Noise, battery, privacy | Easy |
| ADR-003 | Integer paise | Correctness | Easy |
| ADR-004 | Offline-first local SQLite + sync | Reliability | Hard |
| ADR-005 | Voice-first with visual confirmation | Trust; customer sees total | Easy |
| ADR-006 | Void, never delete | Auditability | Easy |
| ADR-007 | Marathi + Hindi first | Depth over breadth | Easy |
| ADR-008 | Cloud ASR/TTS first | Quality; on-device later | Easy |
| ADR-009 | Provider abstraction | No vendor lock-in | Easy |
| ADR-010 | Bill/estimate, not tax invoice, in v1 | Legal safety | Easy |
| ADR-011 | Pricing modes: loose rate / packed MRP / shop price | Matches real kirana pricing; handles MRP legally | Easy |
| ADR-012 | Free self-use first; monetization later | Solo student, low scale; validate usefulness before price | Easy |

### 8.4 Relationship to `plan.md`

- `plan.md` holds the QRSPI research, design, structure, phases, risks, and economics.
- `spec.md` is the implementation contract: what to build, how it behaves, and how it is tested.
- If the two conflict, `spec.md` wins for behaviour; `plan.md` wins for sequencing.

### 8.5 Research sources

- HumanLayer skills (RPI/QRSPI engine): https://github.com/humanlayer/skills
- Matt Pocock skills (`grilling`, `domain-modeling`, `to-spec`): https://github.com/mattpocock/skills
- QRSPI background: https://alexlavaee.me/blog/from-rpi-to-qrspi and https://www.humanlayer.dev/
- LiveKit pricing (free 1,000 agent minutes): https://livekit.io/pricing
- Pipecat (open-source framework): https://github.com/pipecat-ai/pipecat
- Dograh (open-source Vapi/Retell alternative): https://github.com/dograh-hq/dograh
- Sarvam pricing (₹100 credits; STT ₹0.49/min; TTS ₹2/1k chars): https://www.sarvam.ai/api-pricing
- Bhashini (free PoC; paid production): https://bhashini.gitbook.io/bhashini-apis and https://www.bhashini.ai/pricing
- Gemini API pricing (Gemini 4 Live free tier; paid audio rates): https://ai.google.dev/gemini-api/docs/pricing
- Voice platform comparison (Retell/Vapi/ElevenLabs): https://www.retellai.com/blog/best-voice-ai-providers

### 8.6 Definition of Done for this spec

- All five decisions in §8.1 recorded and accepted.
- Every user story mapped to a phase in `plan.md`.
- Pricing engine and resolver test-first; loose-rate and MRP cases covered.
- Marathi + Hindi golden dataset and eval harness in place before Phase 1.
- Privacy review signed off; GST kept off by default.
- No implementation begins until the above is true.

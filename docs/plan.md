# AI Dukaandar — Project Plan

> **Artifact type:** QRSPI `Plan` (with Question, Research, Design, and Structure phases folded in)
> **Companion document:** `spec.md` (the formal `/to-spec` artifact)
> **Status:** Draft v2 — 5 decisions resolved 11 Dec 2026 (Section 3.2)
> **Date:** 11 December 2026
> **Working title:** AI Dukaandar ("AI shopkeeper")
> **Tagline:** *Bolo, bill ban jayega.* — "Speak, and the bill is made."

---

## 0. Document Control

| Field | Value |
|---|---|
| Framework | QRSPI (Questions → Research → Design → Structure → Plan → Implement) |
| Skills applied | HumanLayer `rpi` phase model; Matt Pocock `grilling`, `domain-modeling`, `to-spec`, `to-tickets` |
| Product type | Voice-first Android app + cloud voice agent for Indian kirana / retail shops |
| Primary market | Tier-2 / Tier-3 India, Hindi–Hinglish first |
| MVP target | Daily self-use + 5–20 friendly shops in a Maharashtra town in ~14–17 weeks (part-time) |
| This file | `plan.md` — strategy, research, architecture, phases, risks |
| Companion file | `spec.md` — problem, solution, user stories, implementation + testing decisions |

---

## 1. One-Page Summary

**Problem.** A kirana shopkeeper does dozens of small calculations a day — bill totals, change, daily sales, expenses, profit, credit (udhaar) — mostly in his head, on a calculator, or in a paper diary. Mistakes cost money and trust; the diary never answers "what did I actually earn today?"

**Solution.** A voice-first app with **one big button**. The shopkeeper speaks the items — in Marathi, Hindi, or a mix — "दोन किलो साखर, एक किलो तांदूळ" / "do kilo cheeni, ek kilo chawal, teen packet coffee". The agent understands the items and quantities, looks up prices the shopkeeper has already saved, calculates the bill **in deterministic code**, reads the total back for confirmation, and saves it. At day end he says "aaj ka hisaab" / "आजचा हिशोब" and gets sales, expenses, profit, and pending udhaar.

**The non-negotiable rule.** The LLM only converts speech into structured intent. **It never sees, guesses, or computes prices or totals.** All money math is code. This is what makes the product safe to use in front of a customer.

**Why this wins.** It is not an accounting package and not a chatbot. It replaces the *calculator + diary* with a single voice loop, while keeping the shopkeeper in control of every number.

**The wedge.** Billing is the daily habit. The ledger and day-close summary are the lock-in.

**MVP boundary.** Marathi + Hindi (with English loanwords), one shop per device, voice billing, price book, corrections, daily close, expenses, udhaar, offline keypad fallback. No GST filing, no inventory forecasting, no multi-store, no customer app. Built for **self-use first**; monetization is future scope.

---

## 2. QRSPI Map

| Phase | Question it answers | Where it lives | Status |
|---|---|---|---|
| **Q — Questions** | What do we not know? What must the user decide? | §3 | 5 decisions resolved 11 Dec 2026 |
| **R — Research** | What is true about users, market, and technology? | §4 | Done for v1; field research still required |
| **S — Spec / Design** | Where are we going? What is the product? | §5 + `spec.md` | Draft |
| **S — Structure** | How do we get there, in what order? | §6 | Draft |
| **P — Plan** | What exactly gets built, tested, and accepted? | §7 | Draft |
| **I — Implement** | Build it | Not started | Blocked on sign-off |

**Gate rule.** No implementation starts until §7 Phase 0 acceptance is met (the five decisions are recorded in §3.2).

---

## 3. Questions (Q)

### 3.1 Resolved assumptions (defaults, changeable)

These are explicit so nothing is silently assumed.

| # | Assumption | Default | Why |
|---|---|---|---|
| A1 | Primary language | **Marathi + Hindi + English loanwords** | Maharashtra pilot; Sarvam/Bhashini both support Marathi (`mr`) and Hindi (`hi`) |
| A2 | Primary channel | Android app, push-to-talk button | Customer must *see* the total; works on ₹8k phones |
| A3 | Secondary channel | Phone call (IVR) later | For shopkeepers who won't install an app |
| A4 | Shop type | Single-counter kirana / general store | Simplest, highest volume |
| A5 | Billing model | **Free for self-use; future monetization** | Solo student, low scale; validate usefulness before price |
| A6 | Tax | **Plain bill/estimate; GST off by default** | Most local kirana sales do not need a tax invoice |
| A7 | Device | Android 8+, 2 GB RAM, 25–30 MB APK | Real budget-phone floor |
| A8 | Connectivity | Assume patchy 4G; offline keypad fallback | Small-town reality |
| A9 | Price book size | 20 items at onboarding, grows to 500+ | Fast first value |
| A10 | Money storage | Integer paise, never floats | Correctness |
| A11 | Voice data | Transcripts stored; raw audio deleted in 30 days | DPDP minimization |
| A12 | Pilot geography | One Maharashtra city, 20 shops | Control variables; builder lives in Maharashtra |

### 3.2 Resolved decisions (11 Dec 2026)

| # | Decision | Answer |
|---|---|---|
| D1 | Pilot city + language | **Maharashtra; Marathi + Hindi.** One city, 20 shops. |
| D2 | Primary channel | **Android app** (push-to-talk). Phone/WhatsApp later. |
| D3 | GST in v1? | **No GST in v1.** Plain bill/estimate. Optional future toggle. |
| D4 | Budget & team | **Solo student, low scale, AI agents + subagents.** 18–22 weeks part-time. |
| D5 | Monetization | **Free for self-use now.** Future scope only; no subscription in MVP. |

**GST position (resolved).** The app is a *billing and books assistant*, not a tax-invoice system. Most kirana sales are walk-in, price-on-the-spot, and below the GST threshold. v1 issues a plain bill. A GST profile (GSTIN, HSN, rate, invoice series) is a later toggle, built only if a real shop asks for it and a CA reviews the template.

### 3.3 Research questions (to answer in Phase 0)

| # | Question | Method | Success signal |
|---|---|---|---|
| RQ1 | What does the billing moment actually look like? | 15 shop visits, video, contextual inquiry | A validated 3-state interaction |
| RQ2 | How do shopkeepers speak items and quantities? | 500 consented utterances | Golden dataset + error baseline |
| RQ3 | What error rate breaks trust in front of a customer? | Wizard-of-Oz study | A hard accuracy bar (likely > 98% on totals) |
| RQ4 | Which channel is easiest: app, call, WhatsApp? | Same task on all 3, 10 shops | A clear winner with task time |
| RQ5 | What price data exists and in what form? | Collect rate lists, distributor bills | Onboarding design |
| RQ6 | What does "profit" mean to them? | Interviews | A definition that matches their mental model |
| RQ7 | Will they pay, and how much? | 3-tier pricing test | Willingness-to-pay range |
| RQ8 | How noisy is a real shop? | Decibel + audio samples | Mic/noise-suppression spec |
| RQ9 | Which dialects are needed? | Local field survey | Language scope for pilot |
| RQ10 | What are the tax/legal expectations? | 1 CA + 1 GST practitioner | A compliant invoice template |

---

## 4. Research (R)

### 4.1 User and market findings (to validate in Phase 0)

- The shopkeeper already knows his prices. The pain is **arithmetic and record-keeping**, not price discovery.
- Billing is **interrupted constantly**. Any interaction longer than ~20 seconds loses to the calculator.
- Trust is asymmetric: one wrong total in front of a customer can kill adoption. Accuracy beats features.
- The diary is not just records; it is **memory and leverage** — who owes what, what sold, what to reorder.
- Low-literacy users need **audio-first** confirmation, colour, icons, and haptics, not forms.
- Budget phones and patchy networks are the norm, not the exception.

### 4.2 Interaction findings

- **Push-to-talk beats always-on wake word** in a noisy shop: fewer misfires, less battery, clearer privacy story.
- A **customer-facing total** on screen reduces disputes and makes the app feel like a real billing machine.
- **Read-back confirmation** is the single highest-trust behaviour. It must be instant and repeatable.
- **Undo** matters more than perfect recognition. Shopkeepers forgive a mistake they can reverse in two seconds.

### 4.3 Voice-agent research (free / low-cost options, checked December 2026)

> Prices are as published on vendor pages in December 2026. Treat them as order-of-magnitude and re-check before contracting.

| Option | What it is | Free allowance | Cost after free | Indic fit | Verdict |
|---|---|---|---|---|---|
| **LiveKit Agents** | Open-source realtime agent framework + cloud | **1,000 agent minutes/month**, 5 concurrent, $2.50 inference credit, free US number | $0.01/min + model costs | Bring Sarvam / Bhashini / Gemini | **Best core** |
| **Pipecat** | Open-source Python voice-agent framework (BSD-2) | Framework free; self-host | Your infra + models | First-class Sarvam, Gemini Live, Whisper, Piper, Exotel | **Strong alternative** |
| **Dograh** | Open-source self-hosted Vapi/Retell alternative (BSD-2) | Free self-host | Your infra + models | BYO providers | Fast prototype; less control for deterministic billing |
| **Gemini 4 Live** | Realtime speech-to-speech model | **Free tier input/output** | ~$0.005/min audio in, ~$0.018/min audio out | Good multilingual; verify Marathi + Hindi | **Free pilot path** |
| **Sarvam AI** | Indian ASR + TTS + LLM APIs | **₹100 free credits** | STT ₹0.49/min; TTS ₹2.00/1k chars | Best-in-class Indic + code-mix | **Production ASR/TTS** |
| **Bhashini** | Govt. of India language AI (ULCA) | Free for PoC; paid production | ~₹0.55/min ASR; ~₹0.95/1k TTS | 22+ Indic languages | **Free/low-cost fallback** |
| **Vapi** | SaaS voice-agent platform | $5 credits | $0.05/min + provider costs | Limited Indic | Prototype only |
| **Retell AI** | SaaS voice-agent platform | $10 credits | $0.07–$0.31/min | Limited Indic | Prototype only |
| **ElevenLabs Agents** | SaaS voice agents | 15 min/month | $0.08/min + LLM | 90+ languages, excellent voice | Voice-quality benchmark |
| **Whisper + Piper / IndicTTS** | Self-hosted ASR + TTS | Free software | Server cost only | Whisper good; Piper OK | Offline / zero-cost fallback |

### 4.4 Recommendation

**Build on LiveKit Agents (open source). Use Sarvam for production ASR/TTS. Use Gemini Flash free tier for parsing during development. Keep Gemini 4 Live as the zero-cost pilot path. Keep Bhashini and self-hosted Piper/IndicTTS as fallbacks.**

**Marathi note.** Both Sarvam and Bhashini support Marathi (`mr`) and Hindi (`hi`). The Phase 0 golden set must include Marathi utterances and Marathi–Hindi–English code-mixing, not just Hindi. Sarvam's TTS has Marathi voices; verify the specific voice in Phase 1.

Three lanes, one interface:

| Lane | Stack | When to use | Cost |
|---|---|---|---|
| **Free pilot** | LiveKit Cloud free (1,000 min) + Gemini 4 Live free tier + our app | Demo, 20-shop pilot, internal testing | ~₹0 (within free limits) |
| **Production** | LiveKit (self-host or Ship) + Sarvam ASR/TTS + Gemini Flash / Sarvam-M | Paying customers | ~₹0.30–₹0.50 per bill |
| **Offline / degraded** | On-device keypad billing; optional Whisper-tiny + Piper later | No network | ₹0 marginal |

**Why not Vapi/Retell as the core:** per-minute pricing (₹2–₹9 per short bill), weaker Indic support, and lock-in. They are useful for a one-week conversation prototype, not for unit economics.

**Honest caveat:** nothing is truly free at production scale. Free tiers are for the pilot. The design must abstract the provider so switching is a config change, not a rewrite.

### 4.5 Running cost (order of magnitude)

Assumptions: 8-second bill utterance, 120-character spoken reply, 40 bills/day, 26 days. This is the cost **if you move to paid APIs**; the free pilot stack is near ₹0.

| Component | Per bill | Per month, one shop |
|---|---|---|
| ASR (Sarvam ₹0.49/min) | ₹0.065 | ₹68 |
| TTS (Sarvam ₹2.00/1k chars) | ₹0.24 | ₹250 |
| LLM parse | ₹0.02 | ₹21 |
| Infra / storage | ₹0.01 | ₹10 |
| **Total** | **~₹0.34** | **~₹349** |

For self-use, start on free tiers (LiveKit Build, Gemini 4 Live free, Sarvam ₹100 credits, free Postgres). If daily use exhausts the free limits, this is the ceiling. Levers: shorter replies, cached phrases, smaller LLM, batched TTS. Future pricing (only if you sell it): ₹399/month or ₹2/bill.

### 4.6 Sources

- HumanLayer skills: https://github.com/humanlayer/skills
- Matt Pocock skills: https://github.com/mattpocock/skills
- QRSPI background: https://www.humanlayer.dev/ and https://alexlavaee.me/blog/from-rpi-to-qrspi
- LiveKit pricing: https://livekit.io/pricing
- Pipecat: https://github.com/pipecat-ai/pipecat
- Dograh: https://github.com/dograh-hq/dograh
- Sarvam pricing: https://www.sarvam.ai/api-pricing
- Bhashini: https://bhashini.gitbook.io/bhashini-apis and https://www.bhashini.ai/pricing
- Gemini API pricing: https://ai.google.dev/gemini-api/docs/pricing
- Retell/Vapi/ElevenLabs comparison: https://www.retellai.com/blog/best-voice-ai-providers

---

## 5. Design (S)

### 5.1 Personas

**Primary — Ramesh, 38, kirana owner, a Maharashtra town.**
Android phone (₹8–12k), 4G with dead spots, speaks Marathi at home and Hindi/English loanwords at the counter, reads Devanagari comfortably, types slowly. Billing is interrupted constantly. Fears a wrong bill in front of a customer. Wants speed, a correct total, and to know what he earned today.

**Primary variant — Sameer, 44, sells loose grain and oil.**
Most of his stock is loose (sugar, rice, dal, oil) with a shop-set rate per kg/litre. Only branded biscuits, soap, and cold drinks have an MRP. He speaks Marathi mixed with Hindi. He does not have GST and does not want to.

**Secondary — Sunita, 34, helps at the counter.**
Needs a simple PIN and the same one-button flow; must not see admin settings. Speaks Marathi.

**Tertiary — the customer.**
Needs to see and hear the total clearly; may want a WhatsApp bill.

### 5.2 Domain glossary (canonical language)

| Term | Meaning | Not to be confused with |
|---|---|---|
| **Shop** | One retail business | Device, user |
| **Shopkeeper** | Owner/operator, primary user | Customer |
| **Item** | A sellable good with a canonical name | Alias, brand |
| **Alias** | A spoken name mapped to an Item | Item name |
| **Unit** | kg, g, litre, ml, piece, packet, dozen, bundle | Pack |
| **Pack** | A packaged item with a pack size (e.g. 1 packet = 500 g) | Loose item |
| **Price Book** | The shop's item catalog with sell and cost prices | Bill |
| **Sell Price** | Price charged per unit | MRP, cost price |
| **Cost Price** | Purchase price per unit | Sell price |
| **MRP** | Printed maximum retail price | Sell price |
| **Line** | One item + qty + unit + unit price on a bill | Bill |
| **Bill** | A set of lines with a total | Invoice (tax) |
| **Draft Bill** | Unconfirmed bill | Committed bill |
| **Committed Bill** | Confirmed bill; immutable except void/credit note | Draft |
| **Void** | Cancel a committed bill with an audit trail | Delete |
| **Credit Note** | Return/refund document | Void |
| **Expense** | Money spent by the shop | Cost of goods sold |
| **Sale** | Revenue from a committed bill | Profit |
| **Ledger Entry** | A money movement (sale, expense, cash, receivable) | Bill |
| **Udhaar** | Credit given to a customer; a receivable | Discount |
| **Day Close** | End-of-day snapshot: sales, expenses, profit, cash | Bill |
| **Profit** | Sales − cost of goods sold − expenses | Cash in drawer |
| **Margin** | Profit ÷ sales | Markup |
| **Stock Movement** | Inventory in/out | Sale |
| **Utterance** | One spoken input | Turn |
| **Turn** | One user + agent exchange | Session |
| **Intent** | What the user wants (bill, expense, close, price update, query) | Entity |
| **Confidence** | Parser/resolver certainty | Accuracy |
| **Disambiguation** | Asking which item is meant | Correction |
| **Correction** | Modifying a line by voice | Undo |
| **Undo** | Reverting the last action | Void |
| **Fallback** | Manual keypad mode | Failure |

### 5.3 Product principles

1. **One button, one sentence, one confirmed total.**
2. **The AI never invents money.** Prices come from the price book; totals come from code.
3. **Read back every number.** Confirm before commit.
4. **Always reversible.** Undo in 30 seconds; void, never delete.
5. **Audio-first, visual-second.** Works for low-literacy users.
6. **The customer sees the total.** Trust through transparency.
7. **Graceful failure.** "Main abhi seekh raha hoon" — never silence, never a stack trace.
8. **Offline is a first-class mode.** Billing must work without AI.
9. **No new jargon.** Use the shopkeeper's words.
10. **Ship the smallest thing that earns trust.**

### 5.4 The easiest format (decision)

**A single-screen Android app with one large push-to-talk button, a live transcript, item chips, and a huge total.**

```
IDLE        [ big green mic ]        last total visible
LISTENING   [ hold / tap to speak ]  live partial transcript
CONFIRMING  [ item chips + total ]   agent reads it back
            "Haan" → save            "Nahi" → correct
```

- **Press-and-hold** is the default. No wake word in v1.
- Phone propped on the counter so the customer sees the total.
- Onboarding: language → shop name → top 20 items by voice → done, under 5 minutes.
- No email/password; phone OTP only.

**Rejected:** always-on wake word (noise, battery, misfires), WhatsApp voice notes (slow, no screen), phone-only IVR (no visual total), full POS (too complex).

### 5.5 MVP scope

**In:** **Marathi + Hindi + English loanwords**; voice billing; confirm/correct/undo; **price book with loose-rate, packed-MRP, and shop-price modes**; bill history; daily close; expenses; udhaar; big-font UI; offline keypad billing + sync; optional WhatsApp bill share.

**Out (v2+):** GST filing/tax invoices, subscription billing, inventory forecasting, multi-store, customer loyalty, card/UPI collection (display static QR only), e-commerce, distributor integrations, phone-call channel.

### 5.6 Architecture

```
┌──────────────────────────────────────────────────────────┐
│ ANDROID APP (Flutter)                                    │
│ mic → VAD → WebSocket | local SQLite | one-screen UI     │
└───────────────┬──────────────────────────────────────────┘
                │ WSS (audio up / events down)
┌───────────────▼──────────────────────────────────────────┐
│ REALTIME GATEWAY (FastAPI + WebSocket, Mumbai)           │
│ state machine: Idle→Listen→Parse→Confirm→Commit          │
└───┬───────────┬────────────┬────────────┬────────────────┘
    │           │            │            │
┌───▼───┐  ┌────▼─────┐  ┌───▼─────┐  ┌───▼─────────────┐
│ ASR   │  │ NLU (LLM)│  │ CATALOG │  │ PRICING ENGINE  │
│Sarvam │  │ strict   │  │ RESOLVER│  │ deterministic   │
│/Gemini│  │ JSON only│  │ fuzzy + │  │ integer paise   │
│/Bhash.│  │          │  │ phonetic│  │ units, GST, round│
└───────┘  └──────────┘  └─────────┘  └─────────────────┘
    │                                        │
┌───▼────────┐                    ┌──────────▼───────────┐
│ TTS        │                    │ POSTGRES             │
│Sarvam      │                    │ shops, items, bills, │
│/Gemini     │                    │ ledger, expenses     │
└────────────┘                    └──────────────────────┘
```

**Golden rule:** the LLM outputs `{intent, items[], qty, unit}` only. No prices, no totals, no profit.

### 5.7 Voice pipeline and latency budget

| Step | Budget |
|---|---|
| VAD end-of-speech | 100–200 ms |
| ASR final | 300–500 ms (streaming partials) |
| LLM parse (small model, JSON schema) | 300–600 ms |
| Catalog resolve + price calc | < 30 ms |
| TTS first audio | 200–400 ms |
| **Perceived total** | **1.2–1.7 s** |

Techniques: streaming ASR, speculative parse on partials, sentence-level TTS streaming, warm connections, Mumbai region, provider abstraction with fallback.

### 5.8 Data model (MVP)

- `shops` (id, name, language, gst_enabled, round_off_mode, created_at)
- `users` (shop_id, phone, role, pin_hash)
- `items` (shop_id, name_local, **pricing_mode**, **rate_unit**, pack_size, sell_price_paise, cost_price_paise, **mrp_paise (nullable)**, gst_rate (nullable), is_loose, active)
- `item_aliases` (item_id, alias, language, source)
- `bills` (shop_id, ts, status, subtotal, discount, tax, round_off, total, payment_mode)
- `bill_lines` (bill_id, item_id, qty, unit, unit_price_paise, line_total_paise)
- `expenses` (shop_id, category, amount_paise, note, ts, source)
- `ledger_entries` (shop_id, ts, type, ref, amount_paise)
- `udhaar` (customer_name, phone?, amount_paise, due_date, settled_at)
- `stock_movements` (item_id, qty, direction, ref, ts) — optional MVP
- `voice_events` (transcript, parse_json, confidence, corrected, audio_deleted_at)
- `audit_log` (actor, action, entity, before, after, ts)

**Pricing modes (the real kirana model):**
- `loose_rate`: shopkeeper sets ₹/kg, ₹/litre, or ₹/piece. No MRP. Covers sugar, rice, dal, oil, spices — most of the shop.
- `packed_mrp`: branded pack with a printed MRP; default sell price = MRP. Covers biscuits, soap, cold drinks, packaged coffee.
- `packed_shop_price`: packed item sold at a shop-set price (offer / below MRP).

The app **warns** if a `packed_mrp` item is sold above MRP (Legal Metrology rule); it never forces an MRP on a loose item.

Money is **integer paise**. No floats anywhere.

### 5.9 UX design

- One screen. Mic button 120dp. Total 48–64sp. High contrast for sunlight. Devanagari-capable font.
- Colour + haptic + audio confirmation.
- Item chips: name, qty, unit, line total; tap to edit; swipe to remove.
- States: listening, thinking, confirming, error, offline.
- Empty state: "Boliye: do kilo cheeni…" with a sample.
- Error state: "Samajh nahi aaya. Dobara boliye ya type karein."
- Offline state: keypad billing, "AI abhi available nahi hai."

### 5.10 Workflow design

**A. Billing**
```
tap mic → speak → live transcript → parse → resolve
  → low confidence? ask disambiguation
  → compute total (code) → read back + show
  → confirm → save → update ledger + stock
  → optional: share bill / show UPI QR
```

**B. Correction**
```
"Cheeni teen kilo karo" → replace line → recompute → re-read
"Pichla hatao" → remove last line → recompute
"Poora bill cancel" → void with audit entry
```

**C. Expense**
```
"Aaj kiraya aath hazaar diya" → category=rent, amount=8000
→ "Kiraya ₹8,000 expense add kiya. Sahi hai?" → confirm
```

**D. Day close**
```
"Aaj ka hisaab"
→ Sales ₹12,450 (38 bills)
→ Expenses ₹9,200
→ Gross profit ₹3,250 (26%)
→ Udhaar ₹1,800 (3 customers)
→ "Cash box mein ₹X hona chahiye"
→ save snapshot; read aloud; optional WhatsApp summary
```

**E. Price update**
```
"Cheeni ka rate pachaas se pachpan karo"
→ show old→new → effective date → confirm → audit log
```

**E2. Branded item / MRP check**
```
"Bisleri paani ka rate"
→ show MRP ₹20 / shop price ₹20
→ if shop price > MRP: "MRP se zyada nahi bech sakte" (warn, do not silently allow)
→ if shop price < MRP: "Offer price ₹18, MRP ₹20" (allowed)
```

**F. Offline**
```
no network → keypad billing, queue locally
→ reconnect → sync (server wins on price, client wins on bill)
```

### 5.11 Non-functional requirements

| Area | Requirement |
|---|---|
| Latency | p50 ≤ 1.5 s, p95 ≤ 2.5 s per turn |
| Availability | 99.5% for voice; 100% for local billing |
| Accuracy | ≥ 98% bill-total exact match |
| Privacy | DPDP Act 2023; consent; 30-day audio deletion; India region |
| Security | TLS, encryption at rest, phone OTP, device PIN, audit log |
| Offline | Full keypad billing; sync on reconnect |
| Device | Android 8+, 2 GB RAM, APK < 30 MB |
| Languages | Marathi (`mr`), Hindi (`hi`), English loanwords; per-utterance language detect |
| Accessibility | Audio-first; works for low-literacy users; sunlight-readable |
| Cost | ≤ ₹0.50 per bill at pilot scale |

---

## 6. Structure Outline (S)

### 6.1 Vertical slices (tracer bullets)

Each slice cuts through schema, API, agent, and UI, and is demoable on its own.

| # | Slice | Demo |
|---|---|---|
| 1 | Speak → transcript → total for 20 hardcoded items | "It bills" |
| 2 | Price book + voice onboarding (loose rate / packed MRP / shop price) | "It knows my shop and my rates" |
| 3 | Draft → confirm → save bill | "It remembers" |
| 4 | Correct / undo / void | "It forgives" |
| 5 | Expenses + day close + profit | "It tells me my day" |
| 6 | Udhaar + ledger | "It remembers who owes" |
| 7 | Offline keypad + sync | "It works without network" |
| 8 | WhatsApp bill + UPI QR | "It shares" |

### 6.2 Phase gates

| Gate | Evidence |
|---|---|
| G0 | 500-utterance dataset + baseline accuracy + signed PRD |
| G1 | 20 test bills, ≥ 90% total accuracy, p50 < 2 s |
| G2 | 5 shopkeepers onboard unaided in < 10 min |
| G3 | 50 real bills, correction rate < 15%, zero data loss |
| G4 | 7-day reconciliation with manual diary, 100% match |
| G5 | Works on ₹8k Android on 3G; 99% crash-free |
| G6 | 20 shops, ≥ 60% voice bills, ≥ 60% weekly retention |
| G7 | 200 shops, ≥ 20% paying, churn < 10%/month |

### 6.3 Module map

- **App:** onboarding, voice screen, bill review, bill history, day close, price book, settings, offline keypad.
- **Gateway:** session, auth, audio streaming, state machine, rate limits.
- **Voice:** ASR adapter, TTS adapter, VAD, turn detection, provider fallback.
- **NLU:** parser, intent classifier, JSON schema validation, language detect.
- **Catalog:** item CRUD, alias learning, fuzzy/phonetic resolver, confidence.
- **Pricing:** unit conversion, pack logic, GST, rounding, totals.
- **Billing:** draft, commit, correct, undo, void, credit note.
- **Books:** expenses, ledger, udhaar, day close, reports.
- **Sync:** local queue, conflict rules, idempotency.
- **Platform:** observability, eval harness, feature flags, admin.

---

## 7. Plan (P)

### Phase 0 — Discovery & Eval Harness (Weeks 0–2)

**Goal:** replace assumptions with evidence.
**Deliverables:** 15 shop interviews; 500-utterance golden dataset; 20 golden bills; baseline ASR/parse accuracy; PRD sign-off; channel decision.
**Acceptance:** dataset covers ≥ 50 items, ≥ 5 number formats, ≥ 3 noise conditions; baseline measured.
**Risks:** access to shops; consent; dialect spread. **Mitigation:** distributor partner; consent script; record in 2 cities if needed.

### Phase 1 — Walking Skeleton (Weeks 3–5)

**Goal:** prove the voice loop end to end.
**Deliverables:** Flutter shell; mic capture; WebSocket; LiveKit/Pipecat agent; Sarvam or Gemini Live ASR/TTS; LLM parser with JSON schema; 20-item hardcoded catalog; pricing engine; confirm + TTS.
**Acceptance:** 20 scripted bills; ≥ 90% total accuracy; p50 < 2 s; no crash on 3 devices.
**Risks:** latency; Indic ASR quality; number errors. **Mitigation:** streaming; phrase hints; read-back; keypad fallback.

### Phase 2 — Real Price Book & Onboarding (Weeks 6–7)

**Goal:** make it *his* shop.
**Deliverables:** item CRUD; voice add/update item; aliases; onboarding wizard; 20-item starter list; import from photo (stretch).
**Acceptance:** 5 shopkeepers add 20 items unaided in < 10 min; 90% alias match on their own items.
**Risks:** item naming chaos; pack vs loose. **Mitigation:** alias learning; unit prompts; starter templates by category.

### Phase 3 — Bill Lifecycle (Weeks 8–9)

**Goal:** make it trustworthy.
**Deliverables:** draft/commit; correction; undo; void; bill history; bill detail; WhatsApp share.
**Acceptance:** 50 real bills; correction rate < 15%; zero data loss; void audit works.
**Risks:** accidental commit; duplicate lines; returns. **Mitigation:** explicit confirm; merge duplicates; credit-note model.

### Phase 4 — Business Layer (Weeks 10–11)

**Goal:** replace the diary.
**Deliverables:** expenses; ledger; udhaar; day close; profit/margin; simple reports; CSV export.
**Acceptance:** 7-day reconciliation with manual diary, 100% match; day close < 5 s.
**Risks:** definition of profit; cash vs credit; missing entries. **Mitigation:** CA review; cash/credit split; "add missing" voice flow.

### Phase 5 — Robustness & Offline (Weeks 12–13)

**Goal:** survive the real shop.
**Deliverables:** noise suppression; offline keypad; sync; provider fallback; second language; budget-device tuning; crash reporting.
**Acceptance:** works on ₹8k Android on 3G; 99% crash-free; offline bill reconciles on reconnect.
**Risks:** sync conflicts; model outage; device fragmentation. **Mitigation:** conflict rules; fallback provider; device matrix.

### Phase 6 — Self-Use + Friendly Pilot (Weeks 14–17)

**Goal:** prove daily use in a real shop, starting with your own.
**Deliverables:** daily self-use for 2 weeks; 5–20 friendly shops; instrumentation; weekly field visits; top-10 failure fixes; WhatsApp support channel.
**Acceptance:** ≥ 60% of bills by voice; ≥ 60% weekly retention among pilot shops; NPS ≥ 30; unit cost ≤ ₹0.50/bill.
**Risks:** trust break; support load; churn. **Mitigation:** on-site onboarding; fast rollback; weekly review; keep the free tier.

### Phase 7 — Optional Beta & Future Monetization (Weeks 18–22)

**Goal:** only if Phase 6 proves daily value.
**Deliverables:** 20–50 shops; Play Store beta; optional subscription experiment (₹399/month, 14-day trial); support; compliance review.
**Acceptance:** ≥ 20% of invited shops say yes to a paid plan; churn < 10%/month; gross margin > 40%.
**Risks:** price resistance; payment friction; support cost. **Mitigation:** distributor bundles; UPI autopay; tiered plans; keep a free self-use tier.
**Rule:** do not start this phase until you have used the app daily for 4 weeks and at least 5 other shops have used it for 2 weeks.

### Timeline and team (solo student, low scale)

- **18–22 weeks part-time**, solo builder + AI agents. Week ranges in the phases are relative, not contractual.
- **Operating model:** the main agent owns phase decisions and integration; subagents handle research, schema, UI variants, tests, and docs in parallel. QRSPI phase gates keep each context clean. Build the pricing engine and resolver test-first.
- **Advisors (optional):** a CA for GST only if you later enable it; a senior voice-AI engineer for a one-time architecture review.
- **Budget:** target **₹0–₹3,000/month** during the pilot. Use free tiers: LiveKit Build (1,000 min), Gemini 4 Live free tier, Sarvam ₹100 credits, Neon/Supabase free, Cloudflare free. One-time: Google Play developer fee (~$25) and a domain.
- **Scope discipline:** one Maharashtra city, Marathi + Hindi, 20 shops, Android only, no phone channel, no GST, no subscription.

### Definition of Done (every phase)

- Acceptance criteria met and demoed.
- Automated tests green; no P0/P1 bugs.
- Latency and accuracy within budget.
- Privacy review passed.
- One-page retro written; next phase unblocked.

---

## 8. Risk Register (failures, errors, and fixes)

| # | Failure | Why it happens | Fix |
|---|---|---|---|
| 1 | Wrong item matched ("cheeni" → "chana") | Similar sounds, many aliases | Confidence threshold; ask "cheeni ya chana?"; chips; learn alias |
| 2 | Number misheard (2 vs 12, 80 vs 90) | Hindi acoustics, noise | Read-back for totals > ₹500; slow repeat; ASR phrase hints; keypad |
| 3 | Unit confusion (kg vs packet) | Item sold both ways | Item-level allowed units; mismatch → ask |
| 4 | LLM hallucinates price/total | LLMs are bad at math | Prices never in prompt; math in code; schema validation; reconcile |
| 5 | Background noise / crowd | Real shops are loud | Push-to-talk; RNNoise/Krisp; close mic; repeat prompt |
| 6 | Network drop mid-bill | Patchy 4G | Local draft; resume; offline queue |
| 7 | Accidental commit | Misheard "haan" | Explicit confirm word; 10 s undo; void with audit |
| 8 | Duplicate line | Repeated speech | Merge same-item lines; read back count |
| 9 | Returns / negative qty | Not modeled | Credit note; never negative bill |
| 10 | GST inclusive/exclusive wrong | Setting ambiguity | Shop-level setting; tax breakup; CA review |
| 11 | Rounding disputes | ₹0.50 arguments | Configurable round-off; show before confirm |
| 12 | Language mix unsupported | Hinglish, Marathi-English | Sarvam code-mix; per-utterance detect; expand by region |
| 13 | Low-literacy user can't read UI | Design bias | Audio-first; icons; colour; haptics; test with non-readers |
| 14 | Trust breaks in front of customer | One visible mistake | "Checking…"; never silent guess; graceful apology; instant undo |
| 15 | Privacy of customer data | Names, phones | Minimize; DPDP consent; encryption; 30-day audio deletion |
| 16 | Cost per bill too high | ASR+TTS+LLM per turn | Small models; streaming; caching; usage caps; ₹399 tier |
| 17 | Budget phone fragmentation | 2 GB RAM, old Android | Android 8+; APK < 30 MB; test Redmi/Realme/Samsung |
| 18 | No connectivity | Small towns | Offline keypad + sync; AI is enhancement, not dependency |
| 19 | Stale prices | Forgot to update | Voice price update; effective date; warning; daily check |
| 20 | Stock drift | Not tracked reliably | Don't promise inventory accuracy in MVP |
| 21 | Legal/tax exposure | Invoice rules, weights | v1 = plain bill/estimate, not a tax invoice; GST off; CA review only if enabled |
| 22 | Recording consent | Voice = personal data | Consent screen; delete raw audio; store transcripts |
| 23 | Dialect/accent gaps | Bhojpuri, Marwari, Tamil-English | Per-region eval; fine-tune; human-in-loop |
| 24 | Echo / barge-in | Speaker + mic | AEC; default half-duplex push-to-talk |
| 25 | Vendor outage | ASR/TTS down | Fallback provider; degrade to keypad + message |
| 26 | Selling a branded item above MRP | Shopkeeper sets a higher price | Warn when `sell_price > mrp` for `packed_mrp`; explain the Legal Metrology rule; allow below-MRP offers |
| 27 | Marathi / Marathi-English not covered | Golden set is Hindi-heavy | Record Marathi utterances in Phase 0; test both languages and code-mixing |

**Top three killers:** #1/#2 (misrecognition), #4 (wrong money), #14 (public embarrassment). Design everything around preventing these.

---

## 9. Metrics and Evaluation

| Metric | Target |
|---|---|
| Bill-total exact match | ≥ 98% |
| Item-name WER (in-domain) | ≤ 5% Hindi; ≤ 8% Marathi |
| p50 latency | ≤ 1.5 s |
| Correction rate per bill | ≤ 10% |
| Time per bill vs manual | < 20 s (manual ~40 s) |
| Day-close accuracy | 100% (deterministic) |
| Weekly active retention (4 weeks) | ≥ 60% |
| Cost per bill | ≤ ₹0.50 |
| Crash-free sessions | ≥ 99.5% |
| Voice-bill share in pilot | ≥ 60% |

**Eval harness:** golden audio + transcripts + expected bills; run on every prompt/model change; track WER, intent accuracy, resolver accuracy, total accuracy, latency. Every correction becomes a test case.

---

## 10. Infrastructure and Security

| Layer | Choice | Why |
|---|---|---|
| Mobile | Flutter + Drift (SQLite) | One codebase, Indic text, offline-first, small APK |
| Realtime | LiveKit Agents (or Pipecat) + FastAPI gateway | Open source, turn detection, telephony-ready |
| ASR | Sarvam Saaras/Saarika; Gemini Live; Bhashini fallback | Best Indic + code-mix; fallback |
| LLM | Gemini Flash / Sarvam-M / GPT-mini with JSON schema | Cheap, fast, structured |
| TTS | Sarvam Bulbul v4 Flash; Gemini Live; Piper fallback | Natural Indic, streaming |
| DB | Postgres (Neon/Supabase) `ap-south-1` | Managed, India residency |
| Cache/queue | Redis | Sessions, rate limits, jobs |
| Storage | S3-compatible, encrypted | Audio, 30-day retention |
| Auth | MSG91 phone OTP + device PIN | No passwords |
| Payments | Razorpay/Cashfree + UPI QR | Familiar |
| Observability | Sentry + PostHog + eval dashboard | Catch failures fast |
| CI/CD | GitHub Actions → Play Store internal track | Fast iteration |

**Solo free-tier plan:** LiveKit Build (1,000 min) + Gemini 4 Live free + Sarvam ₹100 credits + Neon/Supabase free + Cloudflare free. Move to paid only when daily use proves value.

**Security:** TLS in transit; encryption at rest; least-privilege; audit log; no card data; no raw audio after 30 days; DPDP consent and data-principal rights; India data residency.

**Compliance:** v1 issues a **bill/estimate**, not a statutory tax invoice. GST fields are a setting, validated with a CA before enabling. Do not claim legal compliance until reviewed.

---

## 11. Adoption and Future Monetization

**Now (self-use): free.** The first user is you / your family shop. Optimize for daily use, accuracy, and trust — not revenue. Do not build subscription, payments, or plan management in the MVP.

**Later (only if it works):**
- ₹399/month or ₹2/bill; annual ₹3,999.
- Distribution through local distributors/wholesalers, shopkeeper referrals, WhatsApp onboarding videos, regional-language demos.
- Retention hook: the daily-close summary, not billing. Billing is the entry; the books are the lock-in.
- Support: WhatsApp helpline + in-app "call us".
- Expansion: phone-call channel, more languages, distributor price sync, udhaar reminders.

**Decision rule:** do not monetize until you have used it daily for 4 weeks and at least 5 other shops have used it for 2 weeks.

---

## 12. Immediate Next Steps

1. Confirm the Maharashtra pilot city and the Marathi/Hindi mix.
2. Record the 500-utterance dataset (Marathi + Hindi) with consent; build the eval harness.
3. Model the price book: loose rate vs packed MRP vs shop price.
4. Build the Phase 1 walking skeleton on the free stack (LiveKit + Gemini Live / Sarvam credits).
5. Use the main agent + subagents per QRSPI phase; TDD the pricing engine and resolver.
6. Review `spec.md` and freeze the MVP contract before coding.

---

## Appendix A — Decision Log (ADRs)

| ADR | Decision | Trade-off | Reversible? |
|---|---|---|---|
| ADR-001 | Deterministic pricing; LLM never does math | Less "magic", more code | Hard |
| ADR-002 | Push-to-talk, not wake word | Not hands-free; better noise/privacy | Easy |
| ADR-003 | Integer paise everywhere | Slightly awkward; correct | Easy |
| ADR-004 | Offline-first local SQLite + sync | Sync complexity; reliability | Hard |
| ADR-005 | Voice-first with visual confirmation | Needs a screen; builds trust | Easy |
| ADR-006 | Void, never delete | More states; auditability | Easy |
| ADR-007 | Marathi + Hindi first | Narrow launch; depth | Easy |
| ADR-008 | Cloud ASR/TTS first, on-device later | Needs network; quality | Easy |
| ADR-009 | Provider abstraction for ASR/TTS/LLM | Extra interface; no lock-in | Easy |
| ADR-010 | Bill/estimate, not tax invoice, in v1 | Less "complete"; safer | Easy |
| ADR-011 | Price model: loose rate / packed MRP / shop price | Handles real kirana pricing without forcing MRP on loose goods | Easy |
| ADR-012 | Free self-use first; monetization later | Solo student, low scale; validate usefulness before price | Easy |

## Appendix B — Source Links

See §4.6. Re-verify all prices and free-tier limits before contracting; vendor terms change frequently.

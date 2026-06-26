# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
brand"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## What this is
An **ontology** is a shared definition of how your commercial org thinks about its data: the
business objects (products, prescribers, prescriptions), the metrics (TRx, market share,
gross-to-net), and the rules (which metric is governed, who sees prescriber-level data). It's
**just files** (Markdown + `.tql`) in git. Connect it to Ana and it treats the definitions as ground truth.

## Why it matters for commercial teams
- **Raw products/prescribers are unusable.** "Our oncology share" isn't one product — it's a market
  basket; a prescriber is a decile + specialty + target tier. This pre-maps them so Ana answers
  consistently.
- **Everyone gets the same number.** TRx vs NBRx, gross vs net, reach vs frequency — the ontology
  pins one governed definition so brand, field, and finance stop disagreeing.
- **Compliance is the default.** HCP privacy, small-cell suppression, sample (PDMA) and HCP-spend
  (Sunshine Act) gating, and anti-kickback guardrails are built in.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (commercial analytics / licensed Rx; read-only). Licensed Rx data
   stays in place — nothing is copied (`ontology/notes/terminology-join-pattern.md`).
   > ⚠️ Prescriber-level Rx/decile and HCP-spend are sensitive — gate by persona
   > (`ontology/notes/governance-hcp-pii.md`).
3. **(Optional) Bring documents** — brand plans, MLR-approved claims, payer contracts.

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, Rx vendor, vintages). Two cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema (ready-made prompt in `validation/dry-run-prompt.md`). Full re-point
checklist: `MIGRATION.md`.

### Start asking
> *"What's our NBRx share in the oncology basket this quarter, by region?"*
> *"Gross-to-net by channel for the cardiometabolic portfolio — where's erosion worst?"*
> *"Reach and frequency on our decile 8-10 targets; what's our decile coverage?"*
> *"Favorable formulary access for the brand, weighted by commercial lives."*

Ana names the governed definition + metric (TRx/NBRx, gross/net) + period + data vintage and shows the SQL.

## Customize by talking to Ana
- *"Define the oncology market basket as these 6 products. Update the basket and open a PR."*
- *"Add a market_access persona that sees formulary + GTN but not prescriber-level Rx."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`MIGRATION.md`** — re-point to your warehouse.
- **`DEEP_DIVE.md`** — full technical tour.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/notes/rx-metrics.md`** + **`gross-to-net.md`** — the governed metric definitions (core ideas).
- **`ontology/notes/governance-hcp-pii.md`** — the governance defaults.

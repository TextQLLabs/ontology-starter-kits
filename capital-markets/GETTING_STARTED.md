# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about the
trading book"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## Step 0: let Ana propose your North Star (do this first)
Before you connect anything else, read **[`NORTH_STAR.md`](NORTH_STAR.md)** and run the Ana-tailor
flow: connect your data and any context to a thread and paste the scoping prompt there. Ana scans
your tables, asks a few sharp questions, and drafts *what this ontology is for* and the use case that
fits — you confirm or redirect. Everything below builds toward that North Star. *Skip it and you'll
build a model nobody trusts.*

## What this is
An **ontology** is a shared definition of how the markets business thinks about its data: the
business objects (instruments, books/desks, counterparties, trades, positions, P&L, risk), the
metrics (trading volume, P&L, VaR utilization, exposure), and the rules (signed market value,
snapshot vs. window grain, VaR is point-in-time, who may see what across an information barrier).
It's **just files** (Markdown + `.tql`) in git. Connect it to Ana and it treats the definitions as
ground truth.

## Why it matters for markets teams
- **Raw instrument/counterparty/venue attributes are unusable.** "asset_class" is a flat code;
  ratings are agency-specific strings; venues are MICs. This pre-maps them (asset-class →
  super-asset-class, rating → IG/HY grade, venue → lit/dark/OTC) so Ana answers consistently.
- **Everyone gets the same number.** P&L can be read several ways (realized vs. unrealized; flow
  window vs. snapshot), exposure has a gross and a net flavor, and VaR is a point-in-time risk-date
  figure; the ontology pins one governed definition so trading, risk, and finance stop disagreeing.
- **Compliance is the default.** MNPI handling, information barriers between desks / sides of the
  house, and trade-surveillance boundaries are built in as access / persona policy — not as
  attributes anyone analyzes across a barrier.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** — an execution / trade store (for `trade`), a position/risk system
   (for `position` and `risk`), a P&L / PAA store (for `pnl`), and a counterparty / reference-data
   master (for `instrument` / `book` / `counterparty`); read-only is enough.
   > ⚠️ Markets data sits behind **information barriers**, and MNPI / trade-surveillance rules apply —
   > gate by persona, never surface restricted attributes across a barrier (`config/`).
3. **(Optional) Bring documents** — the desk P&L dashboard, risk-limit reports, dbt models, the
   spreadsheet where someone defined "the book."

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, how positions/risk snapshots are dated, how P&L is split). Two cheap
checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema against the expected-column lists in `ontology/relations/`. Usually
you only edit [`ontology/schema.tql`](ontology/schema.tql) to point the `core.*` backings at your
execution store / position-risk system / P&L store / counterparty master.

### Start asking
> *"Trading volume and P&L by desk for Q4 — split realized vs. unrealized."*
> *"What's our daily and annualized P&L volatility this year?"*
> *"VaR utilization by desk as of the risk date — are we inside limits anywhere breaching?"*
> *"Net and gross exposure, long vs. short, as of the reporting date."*
> *"Top counterparty by notional and its share — where's the credit concentration?"*

Ana names the governed definition + basis (realized vs. unrealized, gross vs. net, signed MV) + the
as-of date or window, and shows the SQL.

## Customize by talking to Ana
- *"We report DVA alongside DV01. Add the definition and open a PR."*
- *"Add a persona for the credit desk that can't see equity-desk positions across the barrier."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **[`NORTH_STAR.md`](NORTH_STAR.md)** — the most important file; let Ana tailor it to your data.
- **[`NAVIGATION.md`](NAVIGATION.md)** — the routing table Ana reads first.
- **[`ontology/schema.tql`](ontology/schema.tql)** — the one file to re-point at your warehouse.
- **[`ontology/queries/trading_pnl.tql`](ontology/queries/trading_pnl.tql)** — the governed P&L surface (the core idea).
- **[`reference/terminology/README.md`](reference/terminology/README.md)** — which market data is licensed vs. public, and how seeds join.

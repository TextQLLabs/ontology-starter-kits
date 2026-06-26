---
name: capital-markets-ontology-starter
description: Prebuilt, governed capital-markets / sell-side trading ontology to adapt instead of building from scratch — entity spine (instruments, trading books, counterparties, trades, positions, daily P&L, daily risk), FIGI/ISIN/CFI + asset-class + IG/HY-rating + MIC-venue classification, and governed metric surfaces (trading volume, trading P&L, position value, gross/net exposure, VaR utilization, DV01 exposure, counterparty exposure, P&L volatility, position concentration). Use when a bank's markets division, broker-dealer, or sell-side trading desk wants a ready-to-run ontology for execution / position / risk / P&L data in TextQL/Ana. Sell-side (markets) — NOT buy-side wealth/asset management (that is the wealth sibling) and NOT retail banking (that is the banking-and-payments sibling).
---

# Capital Markets / Sell-Side Trading Ontology Starter

When a markets / sell-side customer needs a TextQL ontology, **start here instead of a blank page.** A
governed ontology you connect, point at the trading book of record (an OMS-EMS / FIX execution store,
a position/risk system — Murex, Calypso, an in-house risk engine — a P&L/product-control store, and a
counterparty/reference master), and adapt — entity spine, governed metrics, classification,
governance, all already built. Sibling of the Wealth & Asset Management, Banking & Payments,
Insurance, Healthcare-Payer, Provider Operations, and Real Estate starters (same framework, different
spine).

## When to use this
- The customer is a **bank's markets division, broker-dealer, or sell-side trading desk** with
  execution + position + risk + P&L data — the **sell-side (markets)** side, not buy-side portfolio
  management or retail banking.
- They want governed trading metrics fast (trading volume, trading P&L, position value, gross/net
  exposure, VaR utilization, DV01, counterparty exposure, P&L volatility, position concentration).
- They want trades/positions grouped into meaningful concepts (asset class / super-asset-class, desk /
  trading business / region, IG/HY rating, lit/dark/OTC venue) without building crosswalks by hand.

Markets-focused; the same spine covers equities, rates, credit, FX, and commodities desks (see
`notes/glossary.md`). The **buy-side** side (holdings, performance attribution, mandate compliance) is
the separate Wealth & Asset Management sibling; **retail banking** is the Banking & Payments sibling.

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the trading warehouse** (OMS-EMS / FIX store + Murex/Calypso/in-house risk + product
   control + counterparty master; read-only).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql` (the only file with physical names), run `validation/validate_tql.py`
   until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `ontology/schema.tql`, `ontology/relations/` (instrument, book, counterparty,
  trade, position, pnl, risk; keys instrument_id / book_id / counterparty_id).
- **Metrics** — `ontology/queries/*.tql` (9 governed surfaces, statically validated, validated live
  against a synthetic `markets_core` warehouse).
- **Classification** — `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` (asset
  class → super-asset-class/desk grouping, rating → IG/HY + notch, venue → lit/dark/OTC + MIC region;
  licensed Bloomberg/Refinitiv/agency feeds structural only).
- **Governance** — sensitive-identifier inventory + **information-barrier / Chinese-wall** controls
  (counterparty identity, position-level holdings, per-book P&L are commercially sensitive; aggregate
  before output) (`config/org_context.md`).
- **Decision records** — `ontology/notes/` (notional vs risk, market_value sign convention, gross vs
  net, VaR utilization, DV01, P&L decomposition, counterparty exposure, glossary).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures, schema-mapping).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, resolve the instrument/book/counterparty spine and the
  desk hierarchy, confirm the `market_value` sign and position snapshot grain, decide whether total
  P&L = realized + unrealized, run the validator, tune governance (`min_cell_size`,
  information-barrier entitlements), localize the glossary, pin goldens. Confirm the `STDDEV` sample
  vs population convention per `STANDARDS.md`.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Wealth & Asset Management**, **Banking & Payments**, **Insurance**, **Healthcare-Payer**,
  **Provider Operations**, and **Real Estate** starters — same framework, different spine. The
  sell-side (markets) side here is the companion of the buy-side (asset-management) sibling.

# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against the expected-column lists in `ontology/relations/`; verify the grain before
   counting.
2. **Physical names live ONLY in [`ontology/schema.tql`](ontology/schema.tql).** Surfaces reference
   `${logical}` backings.
3. **Know the grain** — trade (one row / execution) vs. position (one row / book / instrument /
   as_of_date, a *snapshot*) vs. P&L (one row / book / pnl_date) vs. risk (one row / book /
   risk_date, a *snapshot*). Don't fan-out counts; don't mix trade notional (a flow over a window)
   with position market value (a point-in-time mark).
4. **Signed market value.** `position.market_value` is SIGNED (+ long / − short). Net MV is the
   directional figure (`SUM`); exposure / concentration is gross (`SUM(ABS(...))`). State which
   (`queries/gross_net_exposure.tql`, `queries/position_concentration.tql`).
5. **Point-in-time vs. window.** Positions and risk (VaR, DV01) are as-of the reporting / risk date
   (`${analysis_end_date}`); volume, P&L, and counterparty exposure are over a window. VaR and DV01
   are **never** summed across dates. State which.
6. **Governance.** MNPI handling, information barriers between desks / sides of the house, and
   trade-surveillance boundaries are access / persona policy — gate by persona, never surface
   restricted attributes across a barrier. See `config/`.
7. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Trading volume / flow** | [`ontology/queries/trading_volume.tql`](ontology/queries/trading_volume.tql) · `relations/trade.tql` |
| **Trading P&L / realized vs. unrealized** | [`ontology/queries/trading_pnl.tql`](ontology/queries/trading_pnl.tql) · `relations/pnl.tql` |
| **P&L volatility / earnings stability** | [`ontology/queries/pnl_volatility.tql`](ontology/queries/pnl_volatility.tql) · `relations/pnl.tql` |
| **Position value / mark-to-market** | [`ontology/queries/position_value.tql`](ontology/queries/position_value.tql) · `relations/position.tql` |
| **Long / short / gross / net exposure** | [`ontology/queries/gross_net_exposure.tql`](ontology/queries/gross_net_exposure.tql) · `relations/position.tql` |
| **VaR / limit utilization / breaches** | [`ontology/queries/var_utilization.tql`](ontology/queries/var_utilization.tql) · `relations/risk.tql` |
| **DV01 / rate sensitivity** | [`ontology/queries/dv01_exposure.tql`](ontology/queries/dv01_exposure.tql) · `relations/risk.tql` |
| **Counterparty exposure / credit concentration** | [`ontology/queries/counterparty_exposure.tql`](ontology/queries/counterparty_exposure.tql) · `relations/counterparty.tql` |
| **Single-name / position concentration** | [`ontology/queries/position_concentration.tql`](ontology/queries/position_concentration.tql) · `relations/position.tql` |
| **Asset-class / super-asset-class rollups** | [`ontology/dimensions/instrument.tql`](ontology/dimensions/instrument.tql) · `reference/terminology/` |
| **Desk / trading-business / region rollups** | [`ontology/dimensions/book.tql`](ontology/dimensions/book.tql) |
| **Rating → IG/HY grade** | [`reference/terminology/cpty_rating.csv`](reference/terminology/cpty_rating.csv) · `relations/counterparty.tql` |
| **Venue → lit/dark/OTC type** | [`reference/terminology/venue.csv`](reference/terminology/venue.csv) · `relations/trade.tql` |
| **Why a position sum nets to ~0** | `relations/position.tql` (signed MV) · [`ontology/queries/gross_net_exposure.tql`](ontology/queries/gross_net_exposure.tql) |
| **Why VaR / DV01 can't be summed over time** | `relations/risk.tql` (snapshot grain) · [`ontology/queries/var_utilization.tql`](ontology/queries/var_utilization.tql) |
| **MNPI / information barriers / surveillance** | `config/` · the warnings inline in `ontology/schema.tql` |
| **Setting up against a new warehouse / renaming tables** | [`ontology/schema.tql`](ontology/schema.tql) · [`validation/validate_tql.py`](validation/validate_tql.py) |
| **Which market data is licensed vs public** | [`reference/terminology/README.md`](reference/terminology/README.md) |
| **How terminology seeds join (federated vs materialized)** | [`reference/terminology/README.md`](reference/terminology/README.md) |

## Repo map
```
README.md                   what this is + the six layers + quick start
NORTH_STAR.md               READ FIRST — let Ana propose your North Star from your data
GETTING_STARTED.md          step-by-step: connect Ana, validate, start asking
config/                     per-deployment context, governance (MNPI / barriers / surveillance), agent instructions
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns (instrument/book/counterparty/trade/position/pnl/risk)
  dimensions/               grouping expressions (asset class / super-asset-class, desk/business/region, time)
  filters/                  reusable predicates (compare + trade/position)
  queries/                  governed query surfaces (the 9 metrics)
reference/terminology/      public classification seeds (asset class, counterparty rating, venue)
databases/markets_core/     the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py — every surface checked against live information_schema
```

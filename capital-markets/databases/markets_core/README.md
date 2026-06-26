# Database: `core` (reference model) — NOT YET VALIDATED on a customer warehouse

The reference physical model the ontology is authored against — a generic **sell-side trading** book
of record (the shape an OMS-EMS / FIX execution store plus a position/risk system — Murex, Calypso,
an in-house risk engine — a P&L/product-control store, and a counterparty/reference master land in).
⚠️ This documents the *reference* model, not your warehouse; **copy this folder shape and rewrite it
for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render) and
> **validated live against a synthetic `markets_core` warehouse** (`validation/schema-mapping.md`,
> `validation/golden-queries.md`); **not yet run against a live customer connector** — confirm
> names/values via `validation/dry-run-prompt.md`.

## Join keys
- **instrument_id** · **book_id** · **counterparty_id**
  (the trade is the execution spine; position / pnl / risk join back to `book` — and position/trade to
  `instrument`, trade to `counterparty`)

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `instrument` | 1 / instrument | instrument_id, asset_class (equity/rates/credit/fx/commodity), sector, currency, issuer |
| `book` | 1 / trading book | book_id, desk, trading_business, region |
| `counterparty` | 1 / counterparty | counterparty_id, counterparty_type (bank/hedge_fund/corporate/asset_manager), rating, country |
| `trade` | 1 / execution | trade_id, instrument_id, book_id, counterparty_id, trade_date, side (buy/sell), quantity, price, notional, venue |
| `position` | 1 / book / instrument / as_of_date · ⚠️ snapshot | book_id, instrument_id, as_of_date, quantity (SIGNED), market_value (SIGNED + long / − short), cost_basis |
| `pnl` | 1 / book / pnl_date | book_id, pnl_date, trading_pnl, realized_pnl, unrealized_pnl |
| `risk` | 1 / book / risk_date · ⚠️ snapshot | book_id, risk_date, var_95 (1-day 95% VaR), var_limit, dv01 |

## Synthetic `markets_core` validation estate (the live run)
The model was validated against a deterministic synthetic warehouse on Databricks
(`wealth_advisory_demo.markets_demo`); row counts: instrument **2,000** / book **50** / counterparty
**300** / trade **500k** / position **20k** (book × instrument pairs held @ as-of 2024-12-31) / pnl
**18,300** (50 × 366) / risk **18,300** (50 × 366). Horizon (as-of) **2024-12-31**, window
**2024-01-01 … 2024-12-31**. Mapping, generation, and modeling choices (notably positions generated
**only at the as-of date**, `pnl`/`risk` as **book × day**, the three P&L columns carried
**independently** so total ≠ realized + unrealized, and near-uniform single-name concentration) are
recorded in `validation/schema-mapping.md`; the pinned values and invariants are in
`validation/golden-queries.md`.

## Structural facts to confirm on YOUR warehouse (dry-run)
- **`market_value` sign**: is it SIGNED (+ long / − short)? If shorts are stored positive with a side
  flag, the long/short/gross/net decomposition in `gross_net_exposure` / `position_value` /
  `position_concentration` must change (`notes/gross-net-exposure.md`).
- **Position grain**: one row per book/instrument/`as_of_date` snapshot (filter to one as-of date —
  never sum across dates), or a versioned history? (`notes/position-value.md`)
- **P&L decomposition**: does `SUM(trading_pnl)` = `SUM(realized_pnl)` + `SUM(unrealized_pnl)` on your
  store? The synthetic carries them independently (it does **not**); restore the invariant if your
  store holds it (`notes/trading-pnl.md`).
- **Risk columns**: `var_95` / `var_limit` / `dv01` populated; note summing per-book VaR **overstates**
  portfolio VaR (diversification ignored) and the surface VaR is a 1-day 95% **management** figure,
  not the regulatory FRTB number (`notes/var-utilization.md`, `notes/dv01-exposure.md`, `STANDARDS.md`).
- **Asset-class / side enums**: real values for `instrument.asset_class`
  (`equity`/`rates`/`credit`/`fx`/`commodity`) and `trade.side` (`buy`/`sell`)
  (`reference/terminology/asset_class.csv`).
- **Counterparty exposure**: `counterparty_exposure` measures **traded notional** concentration, not
  SA-CCR PFE / current exposure (`notes/counterparty-exposure.md`, `STANDARDS.md`).
- **Instrument identifier**: which key is `instrument_id` (FIGI is the recommended open key; ISIN/CFI
  customer-sourced) (`STANDARDS.md`, `LICENSING.md`).
- **Dialect**: the engine (Databricks/Spark vs Snowflake/Redshift/BigQuery) — confirm the `STDDEV`
  sample vs population convention used by `pnl_volatility` per `STANDARDS.md`.
- **Sensitivity**: counterparty identity, position-level holdings, and per-book P&L are commercially
  sensitive; aggregate before output (`config/org_context.md`, information-barrier rules).

Per-table detail: add `tables/*.md` as you document the customer's real schema.

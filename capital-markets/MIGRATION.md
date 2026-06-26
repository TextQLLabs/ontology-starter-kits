# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any sell-side / markets book of record — an **execution / trade store** (an OMS-EMS, a FIX
drop-copy capture), a **position / risk system** (**Murex**, **Calypso**, an in-house risk engine), a
**P&L / product-control** store, and a **counterparty / reference-data master** (instrument + issuer
+ rating reference, often fed by Bloomberg / Refinitiv) — on any warehouse (Snowflake, Redshift,
Databricks, BigQuery). Budget: a half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories
tables/columns, the asset-class and side enums, the position grain (snapshot vs versioned) and the
`market_value` sign convention, the P&L decomposition (does total = realized + unrealized?), the
VaR/DV01 risk columns, the counterparty key, and the data horizon. A Murex datamart differs from a
Calypso extract; an in-house risk store and a FIX drop-copy trade capture differ again — discover,
don't assume.

## Step 1 — Determine your grain (before editing)
Is `market_value` **SIGNED** (+ long / − short), or are shorts stored positive with a side flag
(then the long/short/gross/net decomposition must change)? Is `position` a **point-in-time snapshot**
per `as_of_date` (so you filter to one date, never sum across dates), or a versioned history? Is
`pnl` one row per **book/day**, and does `trading_pnl` = `realized_pnl + unrealized_pnl` on your
store (the synthetic does **not** — confirm)? Is `risk` one row per **book/day** with `var_95`,
`var_limit`, `dv01`? Read `notes/position-value.md`, `notes/gross-net-exposure.md`,
`notes/trading-pnl.md`, `notes/var-utilization.md`, and `notes/dv01-exposure.md`. This shapes every
metric. Vendor notes: Murex `MX_*` datamart, Calypso `TRADE` / `POSITION` / `PL_MARKING`, an in-house
risk store, and a FIX drop-copy / execution-store trade table.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`instrument`, `book`, `counterparty`, `trade`, `position`, `pnl`, `risk`). Set
`analysis_end_date` to your reporting horizon (Step 0) — it is the as-of date, not the wall clock.

## Step 3 — Resolve joins & desk hierarchy
Confirm the spine keys (`instrument_id`, `book_id`, `counterparty_id`) and that `trade` / `position` /
`pnl` / `risk` join back to `book` (and `trade` / `position` to `instrument`, `trade` to
`counterparty`). Find the **desk hierarchy** (a book reaches a desk / trading-business / region
through `book.desk` / `book.trading_business` / `book.region`) and confirm whether your system rolls
books up by desk, legal entity, or risk hierarchy. Record verdicts in `databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.
Re-run until clean. (This is the step that catches an ETL/extract column-name mismatch — e.g. a trade
column named `face` instead of `notional`, or `mv` instead of `market_value` — before any number is
trusted.)

## Step 5 — Fix dataset-specific literals
- `asset_class` (`equity`/`rates`/`credit`/`fx`/`commodity`), `side` (`buy`/`sell`), and the
  `counterparty_type` / `rating` enumerations (dry-run) → relations + queries.
- **`market_value` sign**: keep the SIGNED (+ long / − short) convention the position surfaces depend
  on; if shorts are stored positive with a side flag, rewrite the signed `CASE`/`ABS`/`SUM` in
  `gross_net_exposure`, `position_value`, and `position_concentration` (`notes/gross-net-exposure.md`).
- **P&L decomposition**: decide whether total `trading_pnl` = `realized_pnl + unrealized_pnl` on your
  store (the synthetic carries them independently); restore that invariant in `golden-queries.md` if
  it holds (`notes/trading-pnl.md`).
- Asset-class / rating / venue classification → `reference/terminology/asset_class.csv`,
  `cpty_rating.csv`, `venue.csv` (override the desk grouping per division; the rating seed is a public
  scale, not an agency feed).

## Step 6 — Tune governance & entitlements
`config/org_context.md` CONFIG (`min_cell_size`) + the sensitive-identifier inventory (counterparty
identity, position-level holdings, and per-book P&L are commercially sensitive — aggregate before
output) + **information-barrier / Chinese-wall** guardrails (who reaches position/P&L/counterparty
detail vs desk/business-line aggregates). Market-risk reporting also has regulatory weight (Basel /
FRTB market risk, large-exposure / SA-CCR counterparty limits) — define **persona entitlements** in
`ana.md` / `behaviors/<role>/`. Risk control / compliance signs off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: notional (gross traded vs risk-weighted), `market_value` sign convention,
gross vs net exposure, VaR (1-day 95% here vs 10-day 99% / regulatory), DV01 (signed parallel-shift
sensitivity), P&L (realized vs unrealized vs total; PAA decomposition), counterparty exposure
(traded notional vs SA-CCR / PFE). Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a business owner (trading desk head / market-risk / product control /
credit-risk), pin in `validation/golden-queries.md` (`unverified` → `verified`). Re-run on every
schema/seed change; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **`market_value` sign is load-bearing.** The entire long/short/gross/net decomposition assumes
   SIGNED `market_value` (+ long / − short). If shorts arrive positive with a side flag, every
   position surface silently reports gross as net. Confirm the sign in the dry run before trusting
   `gross_net_exposure`. → `notes/gross-net-exposure.md`, `notes/position-value.md`.
2. **Positions are a point-in-time snapshot, not additive over dates.** Summing `market_value` across
   multiple `as_of_date` snapshots double-counts a held position once per day. Filter to one as-of
   date (`analysis_end_date`). → `notes/position-value.md`.
3. **Total P&L is not always realized + unrealized.** On a real product-control store the
   decomposition usually holds (or follows a defined PAA / clean-vs-dirty split); in the synthetic the
   three columns are independent and do **not** sum. Confirm the definition, don't assume. →
   `notes/trading-pnl.md`.
4. **Summed per-book VaR overstates portfolio VaR.** VaR is **not additive** — diversification across
   books reduces it. `var_utilization` sums per-book VaR and limit as a limit-headroom proxy; do not
   read it as portfolio VaR. → `notes/var-utilization.md`.
5. **Notional is gross activity, not risk.** `trading_volume` and `counterparty_exposure` sum raw
   notional across asset classes ($1 FX + $1 equity = $2). It is a flow/activity count, not a
   risk-weighted or netted exposure, and counterparty notional is **not** SA-CCR / PFE credit
   exposure. → `notes/counterparty-exposure.md`, `STANDARDS.md`.
6. **Validate mechanically, not by stakeholder.** `information_schema` + a compile test catch the
   structural bugs (a trade column named `face` instead of `notional`, a missing `var_limit`) before
   anyone debates a number. → `validation/validate_tql.py`, Step 4 mandatory.
7. **Dialect risk is low but real for stats.** `STDDEV`/`SQRT` are broadly portable, but bare `STDDEV`
   aliases to sample on some engines and population on others — switch to `STDDEV_SAMP` to match and
   re-pin the volatility golden. → `STANDARDS.md`.

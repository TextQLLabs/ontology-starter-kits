# Schema mapping — validated against a synthetic `markets_core` warehouse

The capital-markets / sell-side trading ontology was validated **2026-06-24** against a **synthetic
sell-side trading warehouse** on Databricks (`wealth_advisory_demo.markets_demo`), generated
server-side with deterministic SQL (hash-based pseudo-random). This records the mapping + generation
so the run is reproducible. The shipped `ontology/schema.tql` keeps the generic `core.*` template;
this is the validation overlay.

## Backing mapping
Column names were designed to match the ontology contract exactly, so the overlay is a pure
schema-prefix swap (no renaming subqueries):

| Logical backing (`schema.tql`) | Physical (`wealth_advisory_demo.markets_demo`) |
|---|---|
| `instrument` | `instrument` (2,000; instrument_id, asset_class equity/rates/credit/fx/commodity, sector, currency, issuer) |
| `book` | `book` (50; book_id, desk, trading_business, region) |
| `counterparty` | `counterparty` (300; counterparty_id, counterparty_type, rating, country) |
| `trade` | `trade` (500k; trade_id, instrument_id, book_id, counterparty_id, trade_date, side buy/sell, quantity, price, notional, venue) |
| `position` | `position` (20k; 1 / book / instrument @ **as_of_date 2024-12-31** only; quantity, market_value SIGNED, cost_basis) |
| `pnl` | `pnl` (18,300; 1 / book / pnl_date = 50 × 366; trading_pnl, realized_pnl, unrealized_pnl — independent columns) |
| `risk` | `risk` (18,300; 1 / book / risk_date = 50 × 366; var_95, var_limit, dv01) |
| `analysis_end_date` | `DATE '2024-12-31'` |
| `asset_class_ref` / `cpty_rating_ref` / `venue_ref` | federated from `reference/terminology/*.csv` (zero warehouse writes) |

Row counts: instrument **2,000** / book **50** / counterparty **300** / trade **500k** / position
**20k** (book × instrument subset at a single as-of) / pnl **18,300** (50 books × 366 days) / risk
**18,300** (50 books × 366 days). Horizon (as-of) **2024-12-31**, window **2024-01-01 …
2024-12-31**. The synthetic schema is left in place as a reusable capital-markets validation target
(sibling of `wealth_advisory_demo`).

## Notable modeling choices in the synthetic estate
- **`position` is generated only at the as-of date (2024-12-31)** — one snapshot, not a daily history.
  All position surfaces (`position_value`, `gross_net_exposure`, `position_concentration`) filter
  `as_of_date = ${analysis_end_date}`, so there is exactly one snapshot to read; **20,000** rows =
  the book × instrument pairs held at that date (not 50 × 2,000, because not every book holds every
  instrument). On a live warehouse with a position history, the `as_of_date` filter still pins it to
  one point in time — do **not** sum across snapshot dates (`notes/position-value.md`).
- **`pnl` and `risk` are book × day** — 50 books × 366 days (2024 is a leap year) = **18,300** rows
  each, one row per book per calendar day. P&L surfaces (`trading_pnl`, `pnl_volatility`) window on
  `pnl_date`; risk surfaces (`var_utilization`, `dv01_exposure`) read the snapshot at `risk_date =
  ${analysis_end_date}`.
- **`market_value` is SIGNED** (+ long / − short) on the position row, so long/short/gross/net
  decompose directly with `CASE` / `ABS` / signed `SUM` — no separate side flag. The synthetic mixes
  longs and shorts so `gross_net_exposure` is non-trivial (long $61.2B, short −$40.6B).
- **The three P&L columns are independent** in the generator — `trading_pnl`, `realized_pnl`, and
  `unrealized_pnl` are drawn separately, so `SUM(trading_pnl) ≠ SUM(realized_pnl) +
  SUM(unrealized_pnl)`. The golden file therefore does **not** assert that identity
  (`golden-queries.md`, `notes/trading-pnl.md`).
- **Concentration is near-uniform** — trades spread across 300 counterparties and positions across
  2,000 instruments roughly evenly, so the top single-name shares sit just above the uniform floor
  (counterparty 0.349%, instrument 0.0854%). A synthetic artifact, not a realistic book
  (`golden-queries.md`).

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values and the invariants held (long + short = net;
|long| + |short| = gross; `position_value` net/gross agree with `gross_net_exposure`;
`trading_volume.notional` = `counterparty_exposure.total_notional`; `var_utilization` =
var_95/var_limit; concentration shares ∈ [0,1]). The one identity that does NOT hold (total P&L =
realized + unrealized) is documented as a synthetic-generation choice, not a bug.

## Dialect notes confirmed during validation
- **`pnl_volatility`** uses `STDDEV(...)` (sample stdev) and `* SQRT(252)` for annualization — both
  native on Databricks/Spark and broadly portable (Snowflake, Redshift, BigQuery all expose `STDDEV` /
  `STDDEV_SAMP` and `SQRT`). When re-pointing, confirm whether bare `STDDEV` maps to sample or
  population stdev on the target engine and switch to `STDDEV_SAMP` if needed, then re-pin
  (`STANDARDS.md`).
- All other surfaces use ANSI-portable `SUM` / `COUNT` / `AVG` / `ABS` / `NULLIF` / `MAX`, `DATE '…'`
  literals, and `BETWEEN` — no dialect-specific idioms.

## Validator note (Unity Catalog 3-part names)
`validate_tql.py`'s column manifest / `--check-sql` parses 2-part `schema.table` names; it does not
build a manifest for 3-part `catalog.schema.table` Databricks names (static `${ref}` resolution still
passes). The live run via the SQL API was used to validate columns/compilation here. The static
validator reports **15 column refs across 4 tables** (`trade`, `position`, `pnl`, `risk`) — the
reference-data tables (`instrument`, `book`, `counterparty`) are referenced only inside optional
`desk`/`asset_class` join fragments, which render empty under default params.

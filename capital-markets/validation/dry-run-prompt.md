# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the asset-class and side enums, the position grain (snapshot vs versioned), the
`market_value` sign convention (+ long / − short), the P&L decomposition (does total = realized +
unrealized?), the VaR/DV01 risk columns, the counterparty key, and the reporting horizon, then
re-point `ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list to your sell-side book of record (an execution/trade store, a position/risk
system — Murex, Calypso, an in-house risk engine — a P&L/product-control store, and a
counterparty/reference master). Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).
Counts and aggregates only.

0) Data horizon (the reporting "as-of" date — NOT the wall clock):
   SELECT MAX(as_of_date) FROM <SCHEMA>.position;  -- or MAX(risk_date) FROM <SCHEMA>.risk

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('instrument','book','counterparty','trade','position','pnl','risk')
   ORDER BY table_name, ordinal_position;

3) Instrument asset-class enum (surfaces cut by asset_class / desk):
   SELECT asset_class, COUNT(*) FROM <SCHEMA>.instrument GROUP BY asset_class;  -- expect equity/rates/credit/fx/commodity

4) Trade grain + side enum + notional present (the flow spine):
   SELECT COUNT(*) rows, COUNT(notional) has_notional, COUNT(quantity) has_qty,
          COUNT(DISTINCT counterparty_id) cptys, MIN(trade_date) lo, MAX(trade_date) hi
   FROM <SCHEMA>.trade;
   SELECT side, COUNT(*) FROM <SCHEMA>.trade GROUP BY side;  -- expect buy/sell

5) Position grain + market_value SIGN convention (long/short decomposition depends on this):
   SELECT COUNT(*) rows, COUNT(DISTINCT as_of_date) snapshot_dates,
          COUNT(DISTINCT book_id) books, COUNT(DISTINCT instrument_id) instruments,
          SUM(CASE WHEN market_value > 0 THEN 1 ELSE 0 END) longs,
          SUM(CASE WHEN market_value < 0 THEN 1 ELSE 0 END) shorts
   FROM <SCHEMA>.position;
   -- CONFIRM: is market_value SIGNED (+ long / − short)? If shorts are stored positive with a
   -- separate side flag, gross_net_exposure / position_value / position_concentration must change.

6) P&L grain + decomposition (does total = realized + unrealized?):
   SELECT COUNT(*) rows, COUNT(DISTINCT book_id) books, COUNT(DISTINCT pnl_date) days,
          SUM(trading_pnl) total, SUM(realized_pnl) realized, SUM(unrealized_pnl) unrealized
   FROM <SCHEMA>.pnl;
   -- CONFIRM whether SUM(trading_pnl) = SUM(realized_pnl) + SUM(unrealized_pnl) on YOUR store.

7) Risk grain + VaR / limit / DV01 present (var_utilization + dv01_exposure):
   SELECT COUNT(*) rows, COUNT(DISTINCT book_id) books, COUNT(DISTINCT risk_date) days,
          COUNT(var_95) has_var, COUNT(var_limit) has_limit, COUNT(dv01) has_dv01,
          MAX(risk_date) latest FROM <SCHEMA>.risk;

8) Counterparty key + reference attributes (concentration + credit cuts):
   SELECT COUNT(*) rows, COUNT(rating) has_rating, COUNT(counterparty_type) has_type
   FROM <SCHEMA>.counterparty;

9) Dialect for stdev + sqrt (informs pnl_volatility):
   -- Confirm the warehouse engine (Databricks/Spark, Snowflake, Redshift, BigQuery) and whether
   -- bare STDDEV is sample or population, so STDDEV vs STDDEV_SAMP can be swapped per STANDARDS.md.
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs in `relations/*.tql` |
| 3 | asset-class enum | adjust `'equity'/'rates'/'credit'/'fx'/'commodity'` literals; tune `reference/terminology/asset_class.csv` |
| 4 | trade grain + side enum | adjust `'buy'`/`'sell'` literals in `filters/trade.tql` / `relations/trade.tql`; confirm `notional` is stored (not derived from price × qty) |
| 5 | position grain + **market_value sign** | if shorts are positive with a side flag, rewrite the signed CASE in `gross_net_exposure` / `position_value` / `position_concentration`; confirm snapshot-per-as_of grain (`notes/position-value.md`) |
| 6 | P&L decomposition | if total = realized + unrealized on your store, restore that invariant in `golden-queries.md` (the synthetic does NOT hold it) (`notes/trading-pnl.md`) |
| 7 | risk columns | repoint `var_95`/`var_limit`/`dv01`; note summing per-book VaR overstates portfolio VaR (`notes/var-utilization.md`, `notes/dv01-exposure.md`) |
| 8 | counterparty key + attributes | map `rating` to `reference/terminology/cpty_rating.csv`; concentration is traded notional, not SA-CCR exposure (`STANDARDS.md`) |
| 9 | stdev convention + engine | swap `STDDEV` ↔ `STDDEV_SAMP`/`STDDEV_POP` and confirm the √252 day count per `STANDARDS.md`, then re-pin |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`).
4. Assert the invariants there (long + short = net; |long| + |short| = gross; position vs
   gross/net agree; trading_volume notional = counterparty total notional; var_util = var_95/limit;
   shares ∈ [0,1]). Decide whether total P&L = realized + unrealized on your store.

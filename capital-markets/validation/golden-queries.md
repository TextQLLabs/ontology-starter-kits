# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated end-to-end (synthetic `markets_core` warehouse on Databricks, 2026-06-24).**
> All 9 surfaces ran live; the **exact** values below are locked from that run and the invariants
> hold. Mapping + deterministic generation in `schema-mapping.md`; horizon (as-of) **2024-12-31**,
> window **2024-01-01 … 2024-12-31**. The shipped `schema.tql` stays on the generic `core.*` template
> (it was repointed to `wealth_advisory_demo.markets_demo.*` only for the run, then reverted).
>
> **These values are exact for the deterministic demo estate** (instrument 2,000 / book 50 /
> counterparty 300 / trade 500k / position 20k @ as-of 2024-12-31 / pnl 18,300 book-days / risk
> 18,300 book-days) and exist to catch drift — **re-pin against your warehouse**; they assert nothing
> about a real trading book.

| # | Surface | Call (params) | Expected (synthetic `markets_core` warehouse) | Status |
|---|---|---|---|---|
| 1 | `trading_volume` | window 2024 | notional **$6,628,253,057,656** (~$6.63T) · trades **500,000** · quantity **25,534,176,308** | ✅ verified |
| 2 | `trading_pnl` | window 2024 | trading P&L **$3,631,901,239** · realized **$4,550,980,265** · unrealized **$4,631,672,710** | ✅ verified |
| 3 | `position_value` | as-of 2024-12-31 | net MV **$20,584,279,954** · gross MV **$101,772,663,244** · positions **20,000** | ✅ verified |
| 4 | `gross_net_exposure` | as-of 2024-12-31 | long **$61,178,471,599** · short **−$40,594,191,645** · gross **$101,772,663,244** · net **$20,584,279,954** | ✅ verified |
| 5 | `var_utilization` | as-of 2024-12-31 | VaR95 **$160,604,886** / limit **$215,612,819** = **0.7449** | ✅ verified |
| 6 | `dv01_exposure` | as-of 2024-12-31 | DV01 **$5,785,497** across **50** books | ✅ verified |
| 7 | `counterparty_exposure` | window 2024 | total notional **$6,628,253,057,656** · **300** counterparties · top **$23,129,116,514** = **0.00349** share | ✅ verified |
| 8 | `pnl_volatility` | window 2024 | daily P&L σ **$1,150,985** · avg daily P&L **$198,465** · annualized vol **$18,271,316** | ✅ verified |
| 9 | `position_concentration` | as-of 2024-12-31 | **2,000** instruments · top instrument gross MV **$86,874,932** = **0.000854** share | ✅ verified |

## What each surface measures (and the governed definition it relies on)

1. **`trading_volume` — executed flow.** `SUM(notional)`, `COUNT(*)` trades, and `SUM(quantity)` over
   executions in the window, with optional `asset_class` / `desk` cuts. The headline flow metric off
   the execution store. Caveat: windows on `trade_date` and sums **raw notional** across asset classes
   — a $1 of FX notional and $1 of equity notional are added together, so the figure is a gross
   activity count, not a risk-weighted or netted number. Relies on the execution grain in
   `relations/trade.tql` (one row per execution). Pinned notional **$6,628,253,057,656**, **500,000**
   trades, quantity **25,534,176,308**.
2. **`trading_pnl` — desk P&L.** `SUM(trading_pnl)` over the daily P&L store in the window, split into
   `SUM(realized_pnl)` and `SUM(unrealized_pnl)` components, with an optional `desk` cut. The
   product-control headline. Caveat: in this synthetic estate `trading_pnl`, `realized_pnl`, and
   `unrealized_pnl` are **independent generated columns** — they do **not** add up (see invariants);
   on a real product-control store confirm whether total P&L is defined as realized + unrealized or
   carried separately (`notes/trading-pnl.md`). Pinned total **$3,631,901,239**, realized
   **$4,550,980,265**, unrealized **$4,631,672,710**.
3. **`position_value` — mark-to-market book value.** `SUM(market_value)` (net, signed) and
   `SUM(ABS(market_value))` (gross) over the position snapshot at the as-of date, plus position
   count, with an optional `asset_class` cut. The balance-sheet snapshot. Caveat: `market_value` is
   **SIGNED** (+ long / − short) and this is a **point-in-time snapshot** (`as_of_date =
   analysis_end_date`), not additive over dates — summing across multiple snapshot dates double-counts
   (`notes/position-value.md`). Pinned net **$20,584,279,954**, gross **$101,772,663,244**, **20,000**
   positions.
4. **`gross_net_exposure` — book shape.** Long MV (sum of positive `market_value`), short MV (sum of
   negative), gross (sum of `ABS`), and net (signed sum) at the as-of date — directional bias (net) vs.
   balance-sheet usage (gross). The book-shape metric. Caveat: same SIGNED-snapshot grain as
   `position_value`; long + short = net and |long| + |short| = gross by construction
   (`notes/gross-net-exposure.md`). Pinned long **$61,178,471,599**, short **−$40,594,191,645**, gross
   **$101,772,663,244**, net **$20,584,279,954**.
5. **`var_utilization` — risk-limit headroom.** `SUM(var_95) / SUM(var_limit)` over the risk snapshot
   at the as-of date — VaR used vs. approved limit, with an optional `desk` cut. > 1.0 means the limit
   is breached. The market-risk governance signal. Caveat: summing per-book VaR **overstates**
   portfolio VaR (diversification is ignored — VaR is not additive); the limit is also summed, so the
   ratio is a limit-headroom proxy, not portfolio VaR (`notes/var-utilization.md`). Pinned VaR95
   **$160,604,886**, limit **$215,612,819**, utilization **0.7449**.
6. **`dv01_exposure` — rates sensitivity.** `SUM(dv01)` over the risk snapshot at the as-of date —
   dollar P&L impact of a 1bp parallel rate move, summed across books, with an optional `desk` cut.
   The first-order rates-risk number. Caveat: a **signed parallel-shift** sensitivity; summing across
   books with offsetting directional positions can net to a small number that hides large gross
   exposure — pair with a gross/by-desk cut (`notes/dv01-exposure.md`). Pinned DV01 **$5,785,497**
   across **50** books.
7. **`counterparty_exposure` — single-name concentration.** `SUM(notional)` traded in the window,
   distinct counterparties, and the single-name concentration (largest counterparty's notional and its
   share of the total). The credit/concentration signal off traded flow. Caveat: this is **traded
   notional**, not current mark-to-market or potential-future exposure (PFE / SA-CCR) — it measures
   activity concentration, not credit exposure (`notes/counterparty-exposure.md`, `STANDARDS.md`
   ISDA/SA-CCR). The low top share (**0.00349**) is a synthetic artifact — see the note below. Pinned
   total **$6,628,253,057,656**, **300** counterparties, top **$23,129,116,514**, share **0.00349**.
8. **`pnl_volatility` — earnings stability.** `STDDEV(trading_pnl)` of daily P&L over the window,
   `AVG(trading_pnl)`, and the annualized figure (× √252 trading days), with an optional `desk` cut.
   The earnings-stability / risk-adjusted-return input. Caveat: annualization assumes **252** trading
   days and i.i.d. daily P&L; STDDEV is the sample stdev across **book-days** in the window (not a
   single book's daily series unless filtered by `desk`) (`notes/pnl-volatility.md`). Pinned daily σ
   **$1,150,985**, avg daily P&L **$198,465**, annualized vol **$18,271,316**.
9. **`position_concentration` — single-instrument concentration.** Distinct instruments held at the
   as-of date, the largest single instrument's gross MV, and its share of total gross MV.
   `market_value` is SIGNED — concentration uses `ABS`. The position-concentration signal. Caveat:
   same SIGNED-snapshot grain; share is of **gross** MV. The low top share (**0.000854**) is a
   synthetic artifact — see the note below. Pinned **2,000** instruments, top gross MV
   **$86,874,932**, share **0.000854**.

## Invariants asserted
These hold by construction on the position snapshot and across the flow surfaces:
- **`gross_net_exposure`: long + short = net** → $61,178,471,599 + (−$40,594,191,645) =
  **$20,584,279,954** ✅ (signed `market_value` decomposes into the positive and negative legs).
- **`gross_net_exposure`: |long| + |short| = gross** → $61,178,471,599 + $40,594,191,645 =
  **$101,772,663,244** ✅ (gross is the sum of absolute values).
- **`position_value` net/gross = `gross_net_exposure` net/gross** → net **$20,584,279,954** and gross
  **$101,772,663,244** agree across both surfaces ✅ (same `${position}` snapshot, same as-of date).
- **`trading_volume.notional` = `counterparty_exposure.total_notional`** → both **$6,628,253,057,656**
  ✅ (same `${trade}` window, same `SUM(notional)` over the same rows).
- **`var_utilization` = var_95 / var_limit** → $160,604,886 / $215,612,819 = **0.7449** ✅ (the ratio
  is the summed numerator over the summed denominator by construction).
- **Concentration shares ∈ [0, 1]** → `counterparty_exposure.top_counterparty_share` 0.00349 ✅;
  `position_concentration.top_instrument_share` 0.000854 ✅.

### Invariant that does NOT hold (by design)
- **`trading_pnl` ≠ realized + unrealized.** $3,631,901,239 ≠ $4,550,980,265 + $4,631,672,710
  ($9,182,652,975). In this synthetic estate the three P&L columns are **independent** generated
  values, so **do not assert** total = realized + unrealized. On a real product-control store this
  identity (or a defined PAA/clean-vs-dirty decomposition) usually *does* hold — confirm the
  definition in the dry run and re-pin (`notes/trading-pnl.md`).

### Synthetic-artifact caveat (concentration is unrealistically low)
The synthetic generator spreads trades across **300 counterparties** and positions across **2,000
instruments** roughly evenly, so the largest single-name shares come out near the uniform floor
(~1/300 ≈ 0.33% for counterparty, ~1/2,000 ≈ 0.05% for instrument; the pinned 0.349% / 0.0854% are
just above those floors). A real sell-side book is **far more concentrated** (a handful of
counterparties and issuers dominate). These low shares validate the *mechanics* of the concentration
surfaces, not a realistic risk profile — expect much higher shares on a live book, and re-pin.

## Dialect-sensitive spots (pinned on Spark/Databricks)
The statistical surface uses `STDDEV(...)` and `SQRT(...)`; the pinned values were produced with them.
Both are **broadly cross-dialect** (`STDDEV`/`STDDEV_SAMP` and `SQRT` exist on Snowflake, Redshift,
Databricks, and BigQuery), so portability is low-risk here — but confirm the **sample vs population**
stdev convention when re-pinning, since `STDDEV` aliases differ (`STDDEV_SAMP` vs `STDDEV_POP`) across
engines (`STANDARDS.md`):
- **`pnl_volatility`** uses `STDDEV(p.trading_pnl)` (sample stdev) and `* SQRT(252)` for annualization.
  On engines where bare `STDDEV` maps to population stdev, switch to `STDDEV_SAMP` to match, then
  re-pin. The √252 trading-day convention is a modeling choice — adjust if your calendar differs.

The date idioms (`DATE '…'` literals, `BETWEEN`) and aggregates (`SUM`, `COUNT`, `AVG`, `ABS`,
`NULLIF`, `MAX`) used by the other eight surfaces are ANSI-portable.

## How to re-pin against your warehouse
Run `validation/dry-run-prompt.md`, repoint `schema.tql`, then `python3 validation/validate_tql.py
--check-sql` into Ana (or `--dsn … --explain`). Run each surface with the pinned params against your
data, confirm with a business owner (trading desk head / market-risk / product control / credit-risk),
and replace the synthetic values above (`verified` → re-pinned on your estate). Re-run on every
schema/seed change; alert on drift.

> A real execution / OMS-EMS trade store (e.g. a FIX drop-copy capture), a position/risk system
> (Murex, Calypso, an in-house risk engine), a P&L / product-control store, and a counterparty /
> reference-data master — with true single-name concentration, a defined P&L attribution, and
> diversified portfolio VaR — remain the target. This synthetic run validates the governed surfaces
> end-to-end.

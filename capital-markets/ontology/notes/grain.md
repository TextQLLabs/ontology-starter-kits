# Grain — instrument vs. book vs. trade vs. position vs. P&L vs. risk

**Status:** Adopted · **Read before any volume, P&L, position, exposure, VaR, or concentration number**

Sell-side markets data has several grains that do **not** reduce to one another. The central trap of
this vertical is the **snapshot-vs-window** confusion — a trade is a *flow event over a window*, a
position is a *point-in-time stock*, and P&L/risk are *daily series* — compounded by the fact that
**trade notional and position market value are different quantities in different units of meaning.**
This is the markets analog of the real-estate property/unit/lease/ledger fan-out and the
provider-ops encounter/census/charge trap. Every governed surface anchors on exactly one grain and
reaches the others only through declared keys (`notes/identity-resolution.md`).

| Backing (`schema.tql`) | Grain | Count / sum this for… |
|---|---|---|
| `instrument` | 1 / instrument | asset-class / sector / issuer / currency cuts — a **dimension**, never a fact to count as activity |
| `book` | 1 / trading book | desk / trading-business / region cuts — a **dimension**, the "who traded it" bridge |
| `counterparty` | 1 / counterparty | credit-exposure / concentration cuts — a **dimension** |
| `trade` | 1 / execution (a fill) | trading **volume**, **counterparty exposure** — flow over a window, summed on `trade_date`. **The activity spine** |
| `position` | 1 / book / instrument / **as_of_date** (a SNAPSHOT) | position **market value**, **gross/net exposure**, **concentration** — point-in-time, signed MV. **NOT additive across dates** |
| `pnl` | 1 / book / `pnl_date` (a daily series) | trading **P&L** (sum over window), **P&L volatility** (STDDEV over window) |
| `risk` | 1 / book / `risk_date` (a daily snapshot series) | **VaR utilization**, **DV01** — read as-of a single `risk_date`, not summed across dates |

## The traps

- **Snapshot vs. window — the #1 trap.** `position` and `risk` are **point-in-time snapshots**: one
  row per book (×instrument) *per date*. You filter them to a single date (`pos.as_of_date =
  ${analysis_end_date}`, `r.risk_date = ${analysis_end_date}`) and read that day's state. **Summing a
  snapshot column across dates is meaningless** — adding Monday's and Tuesday's market value does not
  give "two days of value," it double-counts the same holdings. By contrast `trade` and `pnl` are
  **flows**: you sum them over `[window_start, window_end]`. Volume and P&L accumulate over a window;
  position value and VaR are read *as of* a date. Mixing the two models is the most common markets
  discrepancy.

- **Trade notional ≠ position market value.** A trade's `notional` is the face/consideration of an
  *execution* (quantity × price, the size of the activity). A position's `market_value` is the
  *mark-to-market* of a *holding* at the snapshot date, and it is **signed** (+ long / − short).
  Notional is an unsigned flow magnitude; market value is a signed stock. **`SUM(notional)` is not
  exposure and `SUM(market_value)` is not volume.** Volume reads `trade`; exposure reads `position`
  (`notes/trading-volume.md`, `notes/position-value.md`, `notes/gross-net-exposure.md`).

- **Signed market value — gross is not net.** `position.market_value` carries direction in its sign.
  `SUM(market_value)` is the **net** (directional) MV; `SUM(ABS(market_value))` is the **gross**
  (balance-sheet) MV. They are different numbers answering different questions and the surfaces keep
  both (`notes/gross-net-exposure.md`, `notes/position-concentration.md`). Forgetting the sign — or
  the `ABS` — silently turns one into the other.

- **`trading_pnl` is its own column, not a derived sum.** `pnl` carries `trading_pnl`, `realized_pnl`,
  and `unrealized_pnl` as **three independent source columns**. Do **not** assume
  `trading_pnl = realized_pnl + unrealized_pnl` as an invariant — the decomposition, fees,
  carry/funding, and adjustments are source-system-specific (`notes/trading-pnl.md`). Read the column
  you mean; don't reconstruct it.

- **One book, many days; one position, one as-of.** A book has many `pnl_date`/`risk_date` rows and a
  position has many `as_of_date` snapshots. To get a book's P&L over a quarter you sum its daily
  `pnl` rows; to get its VaR you read a single `risk_date`. Never `COUNT(*)` a snapshot table and call
  it a count of books or instruments — it counts *book-days* / *book-instrument-days*.

## Why these live apart

Executed notional (`trade`), marked value (`position`), daily P&L (`pnl`), and VaR/DV01 (`risk`) are
four different denominators for four different questions. They reconcile through
`instrument_id`/`book_id`/`counterparty_id` (`notes/identity-resolution.md`) but are never
interchangeable — the governed surfaces keep snapshot reads and window sums in separate queries, and
never sum a snapshot across dates.

## On re-point
Confirm `position` and `risk` are genuinely one row per (book[×instrument]) per date and that
`${analysis_end_date}` exists in both (a stale as-of date returns zero rows — dry-run finds it).
Confirm `trade.notional` is the convention you expect (consideration vs. contract notional vs.
DV01-equivalent for rates) and that `pnl`'s three columns mean what the desk's P&L explain calls
them. Dry-run before trusting against the desk's own blotter / risk report.

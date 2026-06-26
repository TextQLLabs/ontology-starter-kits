# Position value — the governed definition (signed market value; net vs. gross; as-of snapshot)

**Status:** Adopted · **Surfaces:** `position_value.tql`

What the book is worth, marked to market, **as of the reporting date**. Reads the **position** grain
(one row per book × instrument × `as_of_date`, a SNAPSHOT — `notes/grain.md`), filtered to a single
`as_of_date` (`${analysis_end_date}`), optionally cut by asset class (join `instrument`).

## Position value = net (signed) and gross (absolute) market value as of one date

- **Source = `position`, filtered to `pos.as_of_date = ${analysis_end_date}`.** `position_value.tql`
  returns `net_market_value = SUM(pos.market_value)`, `gross_market_value = SUM(ABS(pos.market_value))`,
  and `positions = COUNT(*)`.
- **`market_value` is SIGNED: + long / − short.** A long position carries a positive mark; a short
  carries a negative mark. This single sign convention drives every exposure number in the kit
  (`notes/gross-net-exposure.md`, `notes/position-concentration.md`).
- **Net = `SUM(market_value)`** — the directional, sign-aware value: longs minus shorts. It is the
  book's net economic exposure / net asset value of the trading positions.
- **Gross = `SUM(ABS(market_value))`** — the balance-sheet footprint: longs **plus** shorts, ignoring
  direction. Gross ≥ |net| always; for a market-neutral book net ≈ 0 while gross is large.
- **Point-in-time, not additive over time.** This is a snapshot read of one `as_of_date`. **Never sum
  market value across dates** — that double-counts the same holdings (`notes/grain.md`). Volume is the
  flow that accumulates; position value is the stock you read as-of.

A reported position value without "net (signed) vs. gross (absolute) market value, as of date X,
scope Y" stated is unfooted — say which and the as-of.

## Rejected / alternative definitions (name which you mean)

- **Net vs. gross market value.** The two headline numbers, and they answer different questions: net =
  directional bias / NAV of positions; gross = capital/balance-sheet usage. Don't report net when
  gross was meant (a market-neutral book looks empty on net and huge on gross), or vice versa.
- **Market value vs. notional vs. cost basis.** `market_value` is the mark-to-market stock; trade
  `notional` is execution flow (`notes/trading-volume.md`); `cost_basis` is what the position was put
  on at (the denominator for unrealized P&L). Three different numbers — name which.
- **Position MV vs. trade notional as "exposure."** Exposure reads `position.market_value`
  (signed, marked), **not** `SUM(trade.notional)` (unsigned, executed). Notional accumulated over a
  window is volume, not a holding (`notes/grain.md`).
- **As-of snapshot vs. period-average value.** The governed value is point-in-time at
  `${analysis_end_date}`. An average daily MV over a window is a different metric (and requires summing
  across snapshots correctly, not naively). Name which.
- **Clean vs. dirty mark / which valuation source.** Whether `market_value` is the official end-of-day
  mark, a model mark, or includes accrued interest is a source convention — confirm on re-point.

## On re-point
Confirm `market_value` is genuinely signed (longs +, shorts −) and is the mark you expect (official
EOD vs. model). Confirm `position` is one row per book × instrument × date and that
`${analysis_end_date}` exists as an `as_of_date` (a stale date returns zero rows). Dry-run against the
desk's position/risk report.

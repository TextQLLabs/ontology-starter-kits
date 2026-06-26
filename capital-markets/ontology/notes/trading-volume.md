# Trading volume — the governed definition

**Status:** Adopted · **Surfaces:** `trading_volume.tql`

The headline flow metric: how much the desk executed over a window. Reads the **trade** grain
(one row per execution, `notes/grain.md`), summed on `trade_date` over `[window_start, window_end]`,
optionally cut by asset class (join `instrument`) or desk (join `book`).

## Volume = SUM(notional), COUNT(*) trades, SUM(quantity) over executions in the window

- **Source = `trade`, windowed on `trade_date`.** `trading_volume.tql` returns
  `notional = SUM(t.notional)`, `trades = COUNT(*)`, and `quantity = SUM(t.quantity)` over executions
  where `trade_date BETWEEN window_start AND window_end`.
- **Three complementary measures, not interchangeable.** `notional` is the money-weighted size (the
  usual headline). `trades` is the execution count (activity/throughput). `quantity` is the
  unit-weighted size (shares/contracts/par). Which one is "volume" depends on the question — name it.
- **The asset-class / desk cuts are optional joins.** `asset_class` joins `instrument` on
  `instrument_id` and filters `i.asset_class`; `desk` joins `book` on `book_id` and filters `b.desk`.
  With neither param the surface runs against `trade` alone, zero join dependency.

A reported volume without "summed notional / trade count / quantity, over executions in period X,
scope Y" stated is unfooted — say which measure and the window.

## Rejected / alternative definitions (name which you mean)

- **Notional vs. quantity vs. trade count.** Three different "volumes." A rates desk thinks in DV01 or
  par notional; an equities desk in shares and trade count; a flow business in notional. Don't report
  `SUM(notional)` when "how many trades" was asked, or trade count when "how much risk we moved" was
  asked. The surface returns all three so you can name the one used.
- **Gross notional vs. net (buys − sells).** The governed volume is **gross** (every execution counts,
  both sides). Net flow (buys minus sells, the directional/inventory view) is a different question —
  use the `side` filter (`filters/trade.tql` `of_side`, or `relations/trade.tql` `is_buy`/`is_sell`)
  and difference the two sides; never silently report net when gross was meant.
- **Trade notional vs. position market value.** Volume is a **flow** off `trade` (`notes/grain.md`);
  it is **not** `SUM(position.market_value)`. Notional is unsigned execution size; market value is a
  signed mark-to-market stock. They are different units of meaning — keep them apart
  (`notes/position-value.md`).
- **Execution count vs. order/parent count.** `COUNT(*)` on `trade` counts **fills/executions**. If
  the source splits a parent order into many child fills, the count is inflated relative to "orders."
  This model has no order grain; confirm whether `trade` is fills or orders on re-point.
- **Booking date vs. trade date vs. settle date.** Volume windows on `trade_date` (execution). If the
  desk reports on booking or settlement date, the window population shifts at period boundaries — name
  the date basis.

## On re-point
Confirm `trade` is one row per execution and `notional` is the convention you expect (consideration
vs. contract notional vs. par). Confirm `side` domain (`'buy'`/`'sell'`) if net flow is needed, and
that `trade_date` is the execution date you intend to window on. Dry-run against the desk's blotter.

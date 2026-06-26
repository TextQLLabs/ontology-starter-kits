# Grain — snapshots, series, and the #1 AUM bug

**Status:** Adopted · **Read before any AUM / allocation / concentration query**

Wealth data mixes two time shapes, and mixing them up corrupts the headline number.

## Positions are a SNAPSHOT (one row per account × security × as_of_date)

`position` is restated every valuation date. **Always filter to ONE `as_of_date`** (the analysis
horizon, or `MAX(as_of_date)` per account) before summing `market_value`. Summing across
snapshots multiplies AUM by the number of dates — the most common allocation/holdings bug, the
direct analog of the claims header/line trap in the healthcare starter.

```sql
-- WRONG: sums every snapshot ever taken
SELECT SUM(market_value) FROM custody.position;
-- RIGHT: one snapshot
SELECT SUM(market_value) FROM custody.position WHERE as_of_date = DATE '2024-12-31';
```

## account_value is a SERIES (one row per account × valuation date)

Used deliberately *across* dates — for AUM trends and for the per-period returns that
time-weighted return links. Here multiple dates are the point. The discipline is the opposite of
positions: don't collapse it to one date when a return needs the whole path.

## Decide AUM's measure once

AUM can come from `account_value.market_value` (portfolio-level, the default) or from
`SUM(position.market_value)` at a snapshot (security-level). They should reconcile; if they don't,
that's a data-quality finding (unpriced positions, cash not in positions, FX). Pick the
portfolio-level series as the governed AUM and use positions for *composition*, not the total.

## Multi-currency

Market values may be in instrument currency or account base currency. Summing across currencies
without converting overstates/understates AUM. Confirm the column is in a single reporting
currency (or convert via `price`/FX) before aggregating — note which in `databases/<schema>/`.

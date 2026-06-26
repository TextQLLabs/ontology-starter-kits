# Trading P&L — the governed definition (realized vs. unrealized vs. total; sign conventions)

**Status:** Adopted · **Surfaces:** `trading_pnl.tql`

The desk's earnings over a window. Reads the **pnl** grain (one row per book per `pnl_date`,
`notes/grain.md`), summed over `[window_start, window_end]`, optionally cut by desk (join `book`).

## Trading P&L = SUM of daily P&L over the window; three independent components

- **Source = `pnl`, windowed on `pnl_date`.** `trading_pnl.tql` returns
  `trading_pnl = SUM(p.trading_pnl)`, `realized_pnl = SUM(p.realized_pnl)`, and
  `unrealized_pnl = SUM(p.unrealized_pnl)` over `pnl_date BETWEEN window_start AND window_end`,
  optionally filtered to a `desk`.
- **`trading_pnl` is the total trading result for the day — read directly, do not reconstruct.** It is
  its own source column, summed across the window. P&L is a **flow** (additive over time), unlike the
  position snapshot — summing across dates is correct here.
- **Realized vs. unrealized are point-of-view splits of the result.** *Realized* P&L is locked in by
  closing/flattening (sells against cost, crystallized gains/losses). *Unrealized* (a.k.a.
  mark-to-market) P&L is the change in value of still-open positions — paper P&L that reverses if the
  mark moves back. Both are summed over the window from their own columns.

### ⚠️ Do NOT assert `trading_pnl = realized + unrealized` as an invariant
In this model the three are **independent source columns**, not a closed identity. Real desk P&L
includes fees/commissions, financing/carry, new-trade P&L, reserves, and rebooking/amendment
adjustments whose attribution between "realized," "unrealized," and "total" is **source- and
desk-specific**. Treat any near-equality as an *empirical* property of a given feed to be **verified
on re-point**, never as a guaranteed reconciliation. Read the column you mean; if a user wants the
decomposition to tie, dry-run it and state the residual — don't silently impute one component from
the other two.

A reported P&L without "summed daily trading P&L (or realized / unrealized), for period X, scope Y"
stated is unfooted — say which component and the window.

## Sign conventions

- **P&L is signed: positive = profit, negative = loss.** `SUM` preserves sign; a desk that lost money
  returns a negative `trading_pnl`. Don't `ABS` it.
- **Net across desks can mask offsetting books.** Summing `trading_pnl` across desks nets winners
  against losers — a flat total can hide a big winner and a big loser. For who-made-what, group by
  `desk` (`dimensions/book.tql` `by_desk`); the firm total is the signed sum.

## Rejected / alternative definitions (name which you mean)

- **Trading P&L vs. realized vs. unrealized.** Three answers to "how did we do." Total trading P&L is
  the governed headline; realized is cash-locked; unrealized is open-position mark. Don't report total
  when "realized" (or "mark-to-market") was asked.
- **Gross vs. net of fees/funding.** Whether `trading_pnl` is gross of commissions/financing or net is
  a source convention — state it; it changes the number materially for high-turnover books.
- **P&L vs. P&L attribution (PAA / P&L explain).** This surface gives the *total and the realized/
  unrealized split*, not a risk-factor attribution (delta/gamma/vega/carry/new-trade). PAA is a
  separate, model-heavy decomposition — don't represent this as factor attribution.
- **Clean vs. dirty / flash vs. official P&L.** Intraday flash, T+0 clean, and signed-off official P&L
  differ. The surface reads whatever `pnl` holds — confirm which on re-point.

## On re-point
Confirm `pnl` is one row per book per day and that `trading_pnl`/`realized_pnl`/`unrealized_pnl` mean
what the desk's P&L explain calls them (gross/net of fees, what's in "unrealized"). **Empirically
check whether the three tie** and document the residual. Dry-run against the official P&L.

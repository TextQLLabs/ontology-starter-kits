# P&L volatility — the governed definition (STDDEV of daily P&L; annualized × √252; Sharpe basis)

**Status:** Adopted · **Surfaces:** `pnl_volatility.tql`

The earnings-stability metric: how variable the desk's daily P&L is. Reads the **pnl** grain (one row
per book per `pnl_date`, `notes/grain.md`) over `[window_start, window_end]`, optionally cut by desk
(join `book`). The basis for Sharpe-style risk-adjusted return.

## P&L volatility = STDDEV of daily trading P&L; annualized = × √252

- **Source = `pnl`, windowed on `pnl_date`.** `pnl_volatility.tql` returns
  `daily_pnl_stddev = STDDEV(p.trading_pnl)`, `avg_daily_pnl = AVG(p.trading_pnl)`, and
  `annualized_pnl_vol = STDDEV(p.trading_pnl) * SQRT(252)`.
- **The unit is currency, not percent.** This is the standard deviation of the **daily P&L amount**
  (dollars/EUR/…), not a return percentage — the model has no per-day capital base to divide by. It
  measures absolute earnings dispersion.
- **Annualization = × √252.** 252 ≈ trading days per year; volatility scales with the square root of
  time under the i.i.d. assumption, so the annualized figure is the daily STDDEV × √252. (If the
  desk uses a different day count — 250, 260, 365 for a 24×7 book — change it consistently.)
- **Each row is one book-day; the STDDEV is across days.** Over a 1-book window it is the dispersion of
  that book's daily P&L. Across multiple books it is the dispersion of the *summed-into-rows* series as
  stored — see the multi-book caveat below.

A reported P&L volatility without "STDDEV of daily trading P&L over window X (annualized × √252),
scope Y" stated is unfooted — say the window and whether annualized.

## ⚠️ Multi-book aggregation caveat (and the Sharpe note)

`STDDEV(p.trading_pnl)` over rows from several books treats each **book-day** as an observation. That
is the volatility of the *pooled* daily-P&L distribution — **not** the volatility of the firm's total
daily P&L (which would require first summing `trading_pnl` to one number per `pnl_date`, then taking
the STDDEV across dates). The two differ because of cross-book diversification (offsetting books
reduce total-P&L volatility). For a firm-level Sharpe, build the daily total series first, then
STDDEV. For a single book the surface is exact. **State which you computed.**

**Sharpe basis.** A Sharpe-style ratio uses `avg_daily_pnl / daily_pnl_stddev` (annualized by × √252
on the numerator-vs-denominator convention you choose). The surface returns both the mean and the
STDDEV so the ratio can be formed; it does **not** itself subtract a risk-free rate (P&L is already an
excess-of-funding amount in most desk conventions — confirm). Name the convention.

## Rejected / alternative definitions (name which you mean)

- **Population vs. sample STDDEV.** Engines differ on whether `STDDEV` is sample (n−1) or population
  (n) (`STDDEV_SAMP` vs `STDDEV_POP`). For short windows the difference is non-trivial — pin the
  function on re-point.
- **Volatility of P&L amount vs. of returns.** This is the STDDEV of the daily **P&L amount**. A return
  volatility needs a capital/NAV base per day, which the model lacks — don't present this as a return
  vol.
- **Pooled book-day STDDEV vs. total-P&L-series STDDEV.** See the caveat — the dominant multi-book
  trap.
- **√252 vs. other annualizers.** Day count is a convention; a 24×7 crypto/FX book may use 365. Keep
  it consistent with how the desk annualizes.

## On re-point
Confirm `STDDEV` semantics (sample vs. population) on the engine, the trading-day count for
annualization, and whether `trading_pnl` is gross/net of fees (`notes/trading-pnl.md`). For firm-level
vol/Sharpe, aggregate to the daily total series first. Dry-run against the desk's reported vol/Sharpe.

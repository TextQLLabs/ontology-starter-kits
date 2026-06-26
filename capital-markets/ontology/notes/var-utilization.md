# VaR utilization — the governed definition (1-day 95% VaR vs. limit; point-in-time)

**Status:** Adopted · **Surfaces:** `var_utilization.tql`

How much of the approved risk limit the book is using, **as of the risk date**. Reads the **risk**
snapshot grain (one row per book per `risk_date`, `notes/grain.md`) filtered to a single `risk_date`
(`${analysis_end_date}`), optionally cut by desk (join `book`).

## VaR utilization = VaR used / VaR limit, point-in-time

- **Source = `risk`, filtered to `r.risk_date = ${analysis_end_date}`.** `var_utilization.tql`
  returns `var_95 = SUM(r.var_95)`, `var_limit = SUM(r.var_limit)`, and
  `var_utilization = SUM(r.var_95) / NULLIF(SUM(r.var_limit), 0)`.
- **`var_95` is the 1-day 95% Value-at-Risk** — the loss the book is not expected to exceed on 95% of
  days over a 1-day horizon (i.e., a loss this large or larger is expected ~1 day in 20). **Confirm
  horizon and confidence on re-point** — 1-day vs. 10-day and 95% vs. 99% are different numbers and
  *do not scale linearly* between conventions.
- **`var_utilization` > 1.0 means the limit is breached** — VaR used exceeds the approved limit, a
  governance/escalation event (`notes/governance-mnpi.md`). At 1.0 the book is at the limit.
- **Point-in-time, not summed across dates.** This is a snapshot read of one `risk_date`. Never sum
  `var_95` across dates — VaR is a risk *state* read as-of, not a flow (`notes/grain.md`).

A reported utilization without "1-day 95% VaR vs. approved limit, as of risk date X, scope Y" stated
is unfooted — say the horizon, confidence, and as-of.

## ⚠️ VaR does not add — summing across books is a simplification

The surface computes `SUM(var_95) / SUM(var_limit)` across the in-scope books. **VaR is sub-additive:
the true VaR of a set of books is generally *less* than the sum of their VaRs** because of
diversification (offsetting risks net out). `SUM(var_95)` therefore **overstates** the true portfolio
VaR, and the ratio of sums is an *undiversified* utilization. For a single book, or where the desk
reports a standalone diversified portfolio VaR, read that figure directly. Always state whether the
number is **diversified (portfolio) VaR** or **summed standalone VaR** — they differ materially, and
limits are usually set against one specific basis.

## Rejected / alternative definitions (name which you mean)

- **1-day vs. 10-day; 95% vs. 99%.** Regulatory (Basel/FRTB) reporting often uses 10-day 99%; internal
  limits often use 1-day 95% or 99%. They are not interchangeable and don't scale by √10 or a simple
  z-ratio across conventions. Name the basis.
- **Historical vs. parametric vs. Monte-Carlo VaR.** The methodology behind `var_95` is a source
  property; results differ by method. Don't represent the number as method-agnostic.
- **Summed standalone VaR vs. diversified portfolio VaR.** See above — the dominant trap at the
  desk/firm level. The surface's ratio-of-sums is undiversified.
- **VaR vs. stressed VaR / expected shortfall (CVaR).** VaR is a quantile, not the average tail loss.
  ES/CVaR and sVaR are separate measures the model does not carry — don't conflate.
- **VaR utilization vs. DV01 / sensitivity limits.** VaR is a statistical loss measure; DV01 is a
  point sensitivity (`notes/dv01-exposure.md`). Different limit frameworks — name which limit.

## On re-point
Confirm the **horizon and confidence** of `var_95` and that `var_limit` is set on the same basis.
Confirm whether `var_95` is standalone-per-book or already a diversified figure. Confirm
`${analysis_end_date}` exists as a `risk_date` (a stale date returns zero rows). Dry-run against the
market-risk team's official VaR report.

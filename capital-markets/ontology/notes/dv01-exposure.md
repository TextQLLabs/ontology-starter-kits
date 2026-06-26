# DV01 exposure — the governed definition (rates sensitivity; dollar value of a 01)

**Status:** Adopted · **Surfaces:** `dv01_exposure.tql`

The rates-risk point sensitivity: the P&L impact of a 1 basis-point parallel move in rates,
**as of the risk date**. Reads the **risk** snapshot grain (one row per book per `risk_date`,
`notes/grain.md`) filtered to `${analysis_end_date}`, optionally cut by desk (join `book`).

## DV01 = SUM of per-book dollar-value-of-a-01 as of one date

- **Source = `risk`, filtered to `r.risk_date = ${analysis_end_date}`.** `dv01_exposure.tql` returns
  `dv01 = SUM(r.dv01)` and `books = COUNT(*)`.
- **DV01 (dollar value of a 01) = the change in book value for a 1bp parallel rate move.** It is a
  *sensitivity*, in currency units per basis point — the linear (first-order) rate risk. A DV01 of
  $50,000 means a 1bp rate move shifts the book's value by ~$50,000.
- **Signed.** DV01 carries a sign: a long-duration (receive-fixed / long-bond) book gains when rates
  fall (one sign convention) and a short-duration book the other way. **Confirm the source's sign
  convention** (does +DV01 mean "gains as rates fall" or "gains as rates rise"?) — it varies by system.
- **Point-in-time.** Snapshot read of one `risk_date`; never summed across dates (`notes/grain.md`).

A reported DV01 without "dollar value of a 1bp parallel move, as of risk date X, scope Y" stated is
unfooted — say the as-of and the sign convention.

## ⚠️ Summing DV01 across books is a parallel-shift approximation

`SUM(r.dv01)` aggregates point sensitivities and is **only** the true portfolio DV01 under a single
**parallel** shift of the curve, treating all books' rate risk as additive on the same factor. It
does **not** capture curve/key-rate risk (steepeners/flatteners net to a small parallel DV01 while
carrying real curve risk), cross-currency rate risk, or convexity (DV01 is first-order — large moves
need gamma/convexity). For anything beyond a parallel-shift headline, read the desk's key-rate /
bucketed DV01s. State that the summed figure is a parallel-shift sensitivity.

## Rejected / alternative definitions (name which you mean)

- **DV01 vs. VaR.** DV01 is a *deterministic point sensitivity* to a defined move; VaR is a
  *statistical loss quantile* (`notes/var-utilization.md`). Different risk frameworks and different
  limits — name which.
- **Parallel DV01 vs. key-rate / bucketed DV01.** The summed figure is parallel-shift. Curve risk lives
  in the buckets, which this model does not carry — don't present parallel DV01 as full rate risk.
- **DV01 vs. duration vs. PV01/BPV.** DV01 (dollar) vs. modified duration (percent) vs. PV01/BPV
  (often used interchangeably with DV01 but occasionally defined slightly differently). Confirm the
  source's exact definition and units.
- **Scope = rates books only.** DV01 is meaningful for rate-sensitive instruments; an equities-only
  book may carry null/zero DV01. Don't aggregate it across books where it isn't defined as if it were
  a firm-wide number.

## On re-point
Confirm the **sign convention** of `dv01`, its units (currency per bp), and whether it is parallel-only
or part of a key-rate set. Confirm `${analysis_end_date}` exists as a `risk_date`. Dry-run against the
market-risk team's rates report.

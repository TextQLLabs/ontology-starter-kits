# Decision: One Governed Delinquency Rate

**Status:** Adopted · **Owner:** Credit Risk + Finance · **Surface:** `queries/delinquency_rate.tql`

## Context
"Delinquency rate" is computed several ways and the numbers diverge:
- **Dollar-weighted** — delinquent *balance* / total balance.
- **Account-count** — delinquent *accounts* / total accounts.
- And by **DPD threshold** — 30+, 60+, or 90+ days past due.

## Decision
Governed default = **dollar-weighted, 30+ DPD** (`basis="dollar"`, `dpd_threshold="30"`). Rationale:
dollar-weighted reflects financial exposure and aligns with most regulatory/board reporting; 30+ is
the standard early-delinquency line. Account-count and 60/90 thresholds are exposed as params so the
two views can't be silently swapped.

## Guardrails
- Exclude `paid_off` and `charged_off` loans from the denominator (they're not "current book").
- **DPD buckets** are fixed: current / 1–29 / 30–59 / 60–89 / 90–119 / 120+ (`relations/loan.tql`).
- Confirm `days_past_due` is maintained and as-of the reporting date on the dry run.

## Validation
Pin the dollar-weighted 30+ rate for a known month once verified; alert on drift.

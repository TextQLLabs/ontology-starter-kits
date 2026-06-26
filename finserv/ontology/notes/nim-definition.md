# Definition: Net Interest Margin (NIM)

**Status:** Adopted · **Surface:** `queries/net_interest_margin.tql` · **Owner:** Finance/Treasury

## Metric
```
NIM = (interest income - interest expense) / average earning assets   [annualized]
```

## Decisions
- **Earning assets** = loans by default. Add investments/securities when that table exists (expand
  the `ea` CTE). Document what's included — it materially moves the denominator.
- **Annualized** to a yearly rate via 365 / days-in-period.
- **Interest income/expense** come from accrual tables (`loan_interest` / `deposit_interest` here —
  assumptions). If no accrual table exists, approximate as balance × rate and note the approximation.

## Guardrails
- Use *average* earning assets over the period, not a point-in-time balance.
- Be consistent: gross vs. net of fees should match the customer's reporting convention — confirm.

## Validation
Pin NIM for a known quarter once the income/expense source is confirmed; alert on drift.

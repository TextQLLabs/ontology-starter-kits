# Table: `core.loan` (assumed)

One row per loan account. Backing for `relations/loan.tql`. Drives delinquency, charge-offs,
balances, and credit-risk groupings.

| Column | Notes |
|---|---|
| `loan_id` / `account_id` | keys |
| `customer_id` | FK → customer |
| `current_balance` | outstanding balance (delinquency denominator) |
| `principal_amount` | original principal |
| `interest_rate` | APR / note rate |
| `origination_date` / `maturity_date` | |
| `days_past_due` | **DPD** → delinquency buckets + CECL stage. Must be as-of the reporting date. |
| `status` | current / delinquent / default / charged_off / paid_off |
| `charge_off_amount` / `charge_off_date` | net charge-offs (confirm net-of-recoveries) |
| `risk_rating` | internal grade or agency scale (agency scale = licensed → structural) |

## Gotchas
- Exclude `paid_off` / `charged_off` from the active-book delinquency denominator.
- Buckets are fixed (current / 1–29 / 30–59 / 60–89 / 90–119 / 120+) — `relations/loan.tql`.
- CECL stage = 1/2/3 from DPD + rating — confirm the customer's staging rules and adjust.

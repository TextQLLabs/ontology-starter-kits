# Definition: Deposit Balance

**Status:** Adopted · **Surface:** `queries/deposit_balance.tql` · **Owner:** Finance/Treasury

## Decisions
- **Basis** = **average daily balance (ADB)** by default (`basis="average_daily"`) — the standard for
  deposit reporting and interest accrual. Point-in-time `current_balance` snapshot is exposed via
  `basis="point_in_time"` for as-of views.
- Scope = open **deposit** accounts (`product_type = 'deposit'`, `close_date IS NULL`).

## Guardrails
- ADB requires a maintained `average_balance`; if absent, derive from a daily-balance history table
  and document it. Don't approximate ADB from a single snapshot.
- Multi-currency: convert to a reporting currency (ISO 4217) before summing, or report per currency.

## Validation
Pin total ADB deposits for a known month-end once verified; alert on drift.

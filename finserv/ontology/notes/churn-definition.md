# Decision: One Governed Customer Attrition (Churn) Rate

**Status:** Adopted · **Owner:** Marketing/Analytics + Finance · **Surface:** `queries/customer_attrition.tql`

## Context
"Churn" is computed two ways:
- **Closed (hard attrition)** — the customer relationship was closed in the period.
- **Inactive (soft/behavioral)** — no posted activity in a trailing window (e.g. 90 days), even if
  the account is technically open.

## Decision
Governed default = **closed** (`basis="closed"`) — unambiguous and tied to a real event. The
**inactive** basis is exposed (with an `inactivity_days` param) for early-warning / engagement
analysis, never silently substituted for the reported attrition number.

## Guardrails
- Base = customers present at period start (`open_date <= period_start`).
- "inactive" needs a maintained `last_activity_date` (or derive from `MAX(txn_date)`).
- Decide customer- vs account-level churn up front; this surface is **customer-level**.

## Validation
Pin the closed-basis rate for a known period once verified; alert on drift.

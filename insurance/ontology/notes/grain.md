# Grain — policy vs. coverage vs. claim vs. transaction

**Status:** Adopted · **Read before any policy/premium/claim count**

Insurance data has several grains that fan out into each other; joining across them without care
multiplies counts. The analog of the healthcare claim header/line trap.

| Table | Grain | Count this for… |
|---|---|---|
| `policy` | 1 / policy | policies in force, retention, new business |
| `coverage` | 1 / coverage line (many per policy) | peril/limit exposure — NOT policy counts |
| `premium_earned` | 1 / policy / month | earned premium (sum the series over the window) |
| `claim` | 1 / claim | frequency, severity, loss ratio, reserves |
| `claim_transaction` | 1 / payment or reserve move | loss development only |

## The traps
- **Joining `coverage` to count policies** multiplies a policy by its coverage count. Anchor on
  `policy` for policy counts; use `coverage` only for peril/limit analysis.
- **Summing `premium_earned` across months for "the premium"** is correct (it's a series — earned
  recognizes over time). But summing it joined to claims fans out — keep premium and claims in
  **separate scalar subqueries** (as the ratio surfaces do), not one joined SELECT.
- **Counting `claim_transaction` rows as claims** overcounts — a claim has many transactions. Count
  distinct `claim_id`, or use the `claim` snapshot.
- **Accident date vs. report/calendar date** — filter claims by `loss_date` for accident-year views
  (`notes/loss-ratio-definition.md`); mixing bases double-states development.

## Premium ≠ Σ coverage limits
Limits are exposure (max payable), not revenue. Don't sum `coverage_limit` as if it were premium.

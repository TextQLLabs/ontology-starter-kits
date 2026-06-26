# Database: `core` (core banking) — assumed model

The default model this starter is authored against: a generic core-banking + payments + lending
schema. **This is a starting assumption** — confirm exact names against the customer's warehouse on
the first dry run (`validation/dry-run-prompt.md`) and repoint `ontology/schema.tql`.

Join keys: **`customer_id`** (party) and **`account_id`** (account).

## Tables (assumed)
| Table | Grain | Key columns |
|---|---|---|
| `customer` | 1 / customer | customer_id, customer_type, open_date, close_date, status, region, naics |
| `account` | 1 / account | account_id, customer_id, product_id, current_balance, average_balance, currency, open/close_date, status |
| `product` | 1 / product | product_id, product_type (deposit/loan/card), name |
| `transaction` | 1 / posting | transaction_id, account_id, txn_date, amount, direction, mcc, merchant_id, channel, status, fraud_flag |
| `loan` | 1 / loan | loan_id, account_id, customer_id, current_balance, interest_rate, days_past_due, status, charge_off_amount/date, risk_rating |
| `card` | 1 / card | card_id, account_id, card_type, pan_last4, status |
| `payment` | 1 / payment | rail, amount, status, debtor/creditor |
| `merchant` | 1 / merchant | merchant_id, name, mcc, naics |
| `counterparty` | 1 / counterparty | name, lei, naics |

## Gotchas
- **PII/PCI**: `card.pan_last4` only (never full PAN); mask account numbers; no SSN/TIN in outputs.
- **Balances** carry a sign convention by product (assets positive, deposits as liabilities) —
  confirm and document.
- **Delinquency** needs `days_past_due` maintained as-of the reporting date.
- **NIM** needs an interest-accrual source (assumed `loan_interest` / `deposit_interest`) — confirm
  or derive from balance × rate.

Per-table detail: `tables/*.md`.

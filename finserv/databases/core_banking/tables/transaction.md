# Table: `core.transaction` (assumed)

One row per posting. Backing for `relations/transaction.tql`. Drives transaction/payment volume,
spend by category (MCC), interchange, and fraud.

| Column | Notes |
|---|---|
| `transaction_id` | PK |
| `account_id` | FK → account |
| `txn_date` | posting date |
| `amount` | signed or magnitude + `direction` |
| `direction` | 'debit' / 'credit' |
| `mcc` | merchant category code → `dimensions/merchant.tql` (normalize to 4 chars) |
| `merchant_id` | FK → merchant |
| `channel` | branch / online / mobile / atm / card |
| `status` | posted / pending / declined / reversed |
| `fraud_flag` | 1 = confirmed fraud (or a `fraud_score`) |
| `currency` | ISO 4217 |

## Gotchas
- Filter `status = 'posted'` for volume/spend (exclude pending/declined) — fraud_rate includes
  reversed.
- `mcc` may be stored as int or string — normalize with `LPAD(CAST(mcc AS VARCHAR),4,'0')`.
- Large table — filter by date early; no `SELECT *`.
- Card-linked rows: join via `account_id`; never via a full PAN.

# Schema mapping — assumed model vs. actual warehouse

**Source of truth:** fde-workbench MCP `list_sources` + `introspect_schema` (incl. distinct-values
profiling), 2026-06-12, against the synthetic core-banking warehouse (`demo_finance`, DuckDB, on
AWS Bedrock AgentCore Runtime). Assumed model = `databases/core_banking/tables/*.md` +
`ontology/relations/*.tql` + `ontology/schema.tql` (pre-repoint).

**Stats:** tables — 7/7 core entities **exact**; 9 assumed backings **missing**
(payment, counterparty, branch, loan_interest, deposit_interest, terminology.{mcc_codes,
naics_codes, iso_4217, iso_3166}). Columns — 55 assumed: **31 exact / 13 renamed / 11 missing**,
plus 6 actual-only columns the model didn't assume.

## Tables

| Assumed table | Actual table | Status |
|---|---|---|
| core.customer | core.customer (2,000 rows) | exact |
| core.account | core.account (4,200) | exact |
| core.product | core.product (8) | exact |
| core.transaction | core.transaction (60,000) | exact |
| core.loan | core.loan (1,546) | exact |
| core.card | core.card (510) | exact |
| core.merchant | core.merchant (400) | exact |
| core.payment | — | missing |
| core.counterparty | — | missing |
| core.branch | — | missing |
| core.loan_interest (NIM assumption) | — (use account.interest_accrued_ytd) | missing |
| core.deposit_interest (NIM assumption) | — (use account.interest_accrued_ytd) | missing |
| terminology.* (4 crosswalks) | — (not loaded; Ana-sandbox join pattern) | missing |

## Columns

| Assumed | Actual | Status |
|---|---|---|
| **customer** | | |
| customer_id | customer_id | exact |
| customer_type ('retail'/'commercial') | segment ('retail'/'premier'/'small_business') | renamed + revalued |
| open_date | onboarded_date | renamed |
| close_date | churned_date (NULL = active) | renamed |
| status | — | missing |
| region / country | state (US state) | renamed |
| naics | — | missing |
| — | full_name, date_of_birth, email (PII) | actual (matches PII expectations) |
| **account** | | |
| account_id / customer_id / product_id | same | exact |
| open_date / close_date | opened_date / closed_date | renamed |
| status | status ('open'/'closed' only; ⇔ closed_date NULL) | exact |
| current_balance / average_balance / currency | same | exact |
| account_number (PII) | — | missing (by design — good) |
| — | interest_accrued_ytd | actual-only (the NIM source) |
| **product** | | |
| product_id | product_id | exact |
| product_type ('deposit'/'loan'/'card') | product_type ('checking'/'savings'/'time_deposit'/'loan'/'card') | exact name, **revalued** (no 'deposit') |
| name | product_name | renamed |
| — | base_rate | actual-only |
| **transaction** | | |
| transaction_id / account_id / txn_date / amount / direction / merchant_id / channel | same | exact |
| mcc (int or string) | mcc (VARCHAR, 4-char) | exact (string) |
| fraud_flag (0/1) | fraud_flag (BOOLEAN) | exact name, retyped |
| status ('posted'/…) | — | missing (all rows posted) |
| currency | — | missing |
| — | customer_id | actual-only (denormalized) |
| **loan** | | |
| loan_id / account_id / customer_id | same | exact |
| principal_amount | original_principal | renamed |
| current_balance | outstanding_principal | renamed |
| interest_rate / origination_date / days_past_due | same | exact |
| status (enum incl. 'charged_off'/'paid_off') | charged_off_flag (BOOLEAN) | renamed + retyped |
| charge_off_amount / charge_off_date | same (⚠️ future dates exist, max 2027-03-27) | exact |
| maturity_date | — | missing |
| risk_rating | — | missing |
| **card** | | |
| card_id / account_id | same | exact |
| card_type | — | missing |
| pan_last4 | — | missing (no PAN data at all) |
| status | card_status | renamed |
| issue_date | issued_date | renamed |
| expiry_date | — | missing |
| — | customer_id, credit_limit | actual-only |
| **merchant** | | |
| merchant_id / mcc | same | exact |
| name | merchant_name | renamed |
| naics | — | missing |
| — | state | actual-only |

## Critical-field profiles (introspect_schema distinct-values mode, 2026-06-12)

| Field | Profile |
|---|---|
| loan.days_past_due | 0 for 1,318/1,546 loans; long tail of 1–100+ DPD values |
| loan.charged_off_flag | FALSE 1,532 / TRUE 14 |
| transaction.mcc | 10 distinct VARCHAR codes (4814, 5311, 5999, 5541, 4511, 5812, 4111, 7011, 5912, 5411) |
| transaction.fraud_flag | FALSE 59,749 / TRUE 251 |
| account.average_balance | continuous, signed (negative for loan/card accounts) |
| account.interest_accrued_ytd | continuous, ≥ 0 (YTD accrual) |
| product.product_type | loan ×3, savings ×2, time_deposit, checking, card |
| customer.segment | retail 701 / premier 652 / small_business 647 |
| customer.churned_date | NULL 1,847 / 153 dated 2020-11-24 … 2026-05-11 |

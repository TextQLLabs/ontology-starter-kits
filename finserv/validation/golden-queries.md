# Golden queries — pinned values & drift alerts

Each governed metric gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated (synthetic core-banking warehouse via fde-workbench MCP, 2026-06-12).**
> All 8 governed metrics executed agent-only in a single `run_eval_set` call (8/8 passed), pinned,
> re-executed, and regression-checked with `diff_vs_target` (tolerance 0.0001): **8/8 MATCH, all
> deltas 0.0**. ⚠️ These are **demo-warehouse values** — they pin the *loop*, not a customer's
> numbers. Per-customer revalidation still uses `validation/dry-run-prompt.md`.

**Pinned period** (where a period applies): `2025-06-01 → 2026-05-31` — the warehouse's full
transaction window (trailing 12 months, exactly 365 days, so the annualization factor = 1.0).

## Pinned golden values (run 2026-06-12, agent-only via fde-workbench `run_eval_set`)

| # | Surface | Call (params) | Pinned value | Caveat |
|---|---|---|---|---|
| 1 | `deposit_balance` | `basis="average_daily"` (ADB) | **total_deposits = 16,682,448.34** (2,008 open accounts; avg 8,307.99) | deposits = `product_type IN ('checking','savings','time_deposit')` — warehouse has no generic `'deposit'` type |
| 2 | `net_interest_margin` | YTD accrual basis | **0.0009540877745513383** | ⚠️ **accrual-basis caveat**: no accrual tables exist; computed from `account.interest_accrued_ytd` (YTD, NOT annualized); earning assets = snapshot active loan book (186,702,664.84), not a period average; card accrual (355,114.32) excluded per loans-only decision |
| 3 | `delinquency_rate` | `basis="dollar"`, `dpd="30"` | **0.0696877286735571** (13,010,884.65 / 186,702,664.84) | active book = `NOT charged_off_flag` (no status enum) |
| 4 | `charge_off_rate` | T12M 2025-06-01..2026-05-31, annualized | **0.0013397489543834826** (net COs 250,134.70) | denominator = snapshot active book (no daily history); ⚠️ demo data has future-dated `charge_off_date` (max 2027-03-27) — period bound is load-bearing |
| 5 | `customer_attrition` | `basis="closed"`, T12M window | **0.016018306636155607** (28 / 1,748) | base = active at period start (onboarded ≤ 2025-06-01, not yet churned); trailing-12-month window |
| 6 | `products_per_customer` | all, open accounts | **1.6013071895424837** (1,683 customers; 51.75% multi-product) | families: checking/savings/time_deposit→Deposits, loan→Lending, card→Cards |
| 7 | `transaction_volume` | `category="all"`, T12M | **txn_count = 60,000** ($3,642,928.23; avg ticket 60.72) | no `status` column — every row counts as posted; matches direct `COUNT(*)` (discovery query, same value) |
| 8 | `fraud_rate` | `basis="count"`, T12M | **0.004183333333333333** (251 / 60,000 = 41.83 bps) | count basis is the governed default; **dollar-basis variant = 0.004214645205898004** (computed same run) |

Param variants from the v1 plan (point-in-time deposits, 90-DPD delinquency, `category="dining"`
volume) remain unpinned — pin them on the first customer dry run.

## Exact SQL (as executed by `run_eval_set`, ids = metric names, run 2026-06-12)

```sql
-- deposit_balance
SELECT COUNT(*) AS deposit_accounts, SUM(a.average_balance) AS total_deposits,
       AVG(a.average_balance) AS avg_balance_per_account
FROM core.account a JOIN core.product p ON p.product_id = a.product_id
WHERE p.product_type IN ('checking', 'savings', 'time_deposit') AND a.closed_date IS NULL;

-- net_interest_margin (YTD accrual basis — see caveat above)
WITH ii AS (SELECT SUM(a.interest_accrued_ytd) AS interest_income
            FROM core.account a JOIN core.product p ON p.product_id = a.product_id
            WHERE p.product_type = 'loan'),
     ie AS (SELECT SUM(a.interest_accrued_ytd) AS interest_expense
            FROM core.account a JOIN core.product p ON p.product_id = a.product_id
            WHERE p.product_type IN ('checking', 'savings', 'time_deposit')),
     ea AS (SELECT SUM(l.outstanding_principal) AS avg_earning_assets
            FROM core.loan l WHERE NOT l.charged_off_flag)
SELECT ii.interest_income, ie.interest_expense, ea.avg_earning_assets,
       (ii.interest_income - ie.interest_expense) / NULLIF(ea.avg_earning_assets, 0) AS net_interest_margin
FROM ii, ie, ea;

-- delinquency_rate (dollar, 30+ DPD)
SELECT SUM(CASE WHEN l.days_past_due >= 30 THEN l.outstanding_principal ELSE 0 END) AS delinquent,
       SUM(l.outstanding_principal) AS total,
       SUM(CASE WHEN l.days_past_due >= 30 THEN l.outstanding_principal ELSE 0 END)
         / NULLIF(SUM(l.outstanding_principal), 0) AS delinquency_rate
FROM core.loan l WHERE NOT l.charged_off_flag;

-- charge_off_rate (annualized, T12M)
SELECT SUM(CASE WHEN l.charge_off_date BETWEEN DATE '2025-06-01' AND DATE '2026-05-31'
                THEN l.charge_off_amount ELSE 0 END) AS net_charge_offs,
       SUM(CASE WHEN NOT l.charged_off_flag THEN l.outstanding_principal ELSE 0 END) AS avg_loan_balance,
       SUM(CASE WHEN l.charge_off_date BETWEEN DATE '2025-06-01' AND DATE '2026-05-31'
                THEN l.charge_off_amount ELSE 0 END)
         / NULLIF(SUM(CASE WHEN NOT l.charged_off_flag THEN l.outstanding_principal ELSE 0 END), 0)
         * (365.0 / NULLIF(DATEDIFF('day', DATE '2025-06-01', DATE '2026-05-31') + 1, 0)) AS charge_off_rate_annualized
FROM core.loan l;

-- customer_attrition (closed basis, T12M, base = active at period start)
SELECT SUM(CASE WHEN c.churned_date BETWEEN DATE '2025-06-01' AND DATE '2026-05-31' THEN 1 ELSE 0 END) AS attrited_customers,
       COUNT(*) AS base_customers,
       SUM(CASE WHEN c.churned_date BETWEEN DATE '2025-06-01' AND DATE '2026-05-31' THEN 1 ELSE 0 END) * 1.0
         / NULLIF(COUNT(*), 0) AS attrition_rate
FROM core.customer c
WHERE c.onboarded_date <= DATE '2025-06-01'
  AND (c.churned_date IS NULL OR c.churned_date >= DATE '2025-06-01');

-- products_per_customer
WITH per_customer AS (
  SELECT a.customer_id,
         COUNT(DISTINCT CASE WHEN p.product_type IN ('checking', 'savings', 'time_deposit') THEN 'Deposits'
                             WHEN p.product_type = 'loan' THEN 'Lending'
                             WHEN p.product_type = 'card' THEN 'Cards'
                             ELSE 'Other' END) AS product_families
  FROM core.account a
  JOIN core.product p ON p.product_id = a.product_id
  JOIN core.customer c ON c.customer_id = a.customer_id
  WHERE a.closed_date IS NULL
  GROUP BY a.customer_id)
SELECT COUNT(*) AS customers, AVG(product_families) AS avg_products_per_customer,
       SUM(CASE WHEN product_families >= 2 THEN 1 ELSE 0 END) * 1.0 / NULLIF(COUNT(*), 0) AS pct_multi_product
FROM per_customer;

-- transaction_volume (all, T12M; no status column — all rows are posted)
SELECT COUNT(*) AS txn_count, SUM(ABS(t.amount)) AS txn_dollar_volume, AVG(ABS(t.amount)) AS avg_ticket
FROM core.transaction t
WHERE t.txn_date BETWEEN DATE '2025-06-01' AND DATE '2026-05-31';

-- fraud_rate (count basis; dollar variant in the same run)
SELECT SUM(CASE WHEN t.fraud_flag THEN 1 ELSE 0 END) AS fraud, COUNT(*) AS total,
       SUM(CASE WHEN t.fraud_flag THEN 1 ELSE 0 END) * 1.0 / NULLIF(COUNT(*), 0) AS fraud_rate,
       SUM(CASE WHEN t.fraud_flag THEN 1 ELSE 0 END) * 10000.0 / NULLIF(COUNT(*), 0) AS fraud_bps,
       SUM(CASE WHEN t.fraud_flag THEN ABS(t.amount) ELSE 0 END) / NULLIF(SUM(ABS(t.amount)), 0) AS fraud_rate_dollar_variant
FROM core.transaction t
WHERE t.txn_date BETWEEN DATE '2025-06-01' AND DATE '2026-05-31';
```

## Invariants — asserted 2026-06-12, ALL PASS

- ✅ All rates ∈ [0, 1]: NIM 0.00095, delinquency 0.06969, charge-off 0.00134, attrition 0.01602,
  fraud 0.00418 (fraud_bps 41.83 ∈ [0, 10000]).
- ✅ `delinquency_rate (0.0696877) >= charge_off_rate (0.0013397)`.
- ✅ `deposit_balance` total 16,682,448.34 > 0; avg 8,307.99 = total / 2,008 accounts.
- ✅ `avg_products_per_customer` 1.6013 >= 1 (customers with ≥1 open account).
- ✅ `transaction_volume` txn_count 60,000 = direct `COUNT(*)` of `core.transaction`
  (independent discovery query, same MCP session).

## Re-runnability regression — 2026-06-12, PASS

The full 8-query set was re-executed (`run_eval_set`, identical SQL) and the second run was diffed
against the pinned values with `diff_vs_target(tolerance=0.0001)`:
**components 8 / compared 8 / matched 8 / mismatched 0 / pass: true** — every delta exactly 0.0.

## Per-customer dry-run checklist (unchanged — repeat per real connector)

1. Pull `information_schema`; confirm names vs `databases/core_banking/tables/*.md`.
2. Repoint `ontology/schema.tql` backings to the customer's tables.
3. Confirm: `days_past_due` (delinquency), interest-accrual source (NIM), `average_balance` (ADB),
   `mcc` type, `fraud_flag`, PII columns to mask.
4. Compile each `.tql`; run the set; pin Expected; assert invariants; re-run + `diff_vs_target`.

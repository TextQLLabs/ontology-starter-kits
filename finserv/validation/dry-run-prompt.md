# Dry-run validation prompt (per customer)

Paste into a TextQL/Ana thread with the customer's connector set. Replace `core` with their schema
and adjust the table list. Then paste the output back to your FDE or into `golden-queries.md`.

```
Run each query against the <SCHEMA> connector and paste the raw result rows as text
(no charts, no report). Treat the current date as <LAST_DATE_IN_DATA>.

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Column inventory for the core entities:
   SELECT table_name, column_name, data_type
   FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('customer','account','product','transaction','loan','card')
   ORDER BY table_name, ordinal_position;

3) Delinquency grain exists:  SELECT MIN(days_past_due), MAX(days_past_due) FROM <SCHEMA>.loan;

4) Balance basis available:
   SELECT COUNT(*) rows, COUNT(current_balance) has_current, COUNT(average_balance) has_adb
   FROM <SCHEMA>.account;

5) MCC format + coverage:
   SELECT mcc, COUNT(*) FROM <SCHEMA>.transaction GROUP BY mcc ORDER BY COUNT(*) DESC LIMIT 10;

6) Interest-accrual source for NIM (does a table exist?):
   SELECT table_name FROM information_schema.tables
   WHERE table_schema='<SCHEMA>' AND table_name ILIKE '%interest%';
```

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 1–2 | the 6 core tables + real columns | repoint `ontology/schema.tql`; fix column refs in relations/queries |
| 3 | `days_past_due` populated | delinquency/CECL logic in `relations/loan.tql` |
| 4 | ADB vs point-in-time availability | set the `deposit_balance` basis default (`notes/balance-definition.md`) |
| 5 | `mcc` type + values | normalize in `dimensions/merchant.tql`; tune the seed-free spend sets |
| 6 | NIM income/expense source | repoint `net_interest_margin.tql` or switch to balance×rate |

## After the dry run
Apply the fixes as a PR, run the golden queries, record values in `golden-queries.md`, and flip the
statuses from `unverified` → `verified`.

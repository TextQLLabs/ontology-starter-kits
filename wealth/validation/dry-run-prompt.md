# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the snapshot cadence, the flow column, and identity, then re-point
`ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list to what step 1 returns. Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana

```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).

0) Data horizon (sets analysis_end_date in ontology/schema.tql):
   SELECT MAX(as_of_date) FROM <SCHEMA>.account_value;

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Column inventory for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('client','account','account_value','position','security',
                        'transaction','advisor','benchmark','benchmark_return','fee')
   ORDER BY table_name, ordinal_position;

3) Snapshot cadence (daily vs month-end — affects returns + AUM):
   SELECT as_of_date, COUNT(*) FROM <SCHEMA>.position GROUP BY as_of_date ORDER BY as_of_date DESC LIMIT 12;

4) Flow column isolates client flows? (returns depend on this)
   SELECT COUNT(*) rows, COUNT(net_external_flow) has_flow,
          MIN(net_external_flow), MAX(net_external_flow) FROM <SCHEMA>.account_value;

5) Currency consistency (is market_value one reporting currency?):
   SELECT base_currency, COUNT(*) FROM <SCHEMA>.account GROUP BY base_currency ORDER BY 2 DESC;

6) Identifiers present on security (FIGI public; CUSIP/GICS licensed):
   SELECT COUNT(*) rows, COUNT(figi) has_figi, COUNT(cusip) has_cusip,
          COUNT(gics_sector) has_gics FROM <SCHEMA>.security;

7) Identity / household resolution exists?
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>'
     AND (table_name ILIKE '%household%' OR table_name ILIKE '%relationship%'
       OR table_name ILIKE '%master%'   OR table_name ILIKE '%crosswalk%');

8) Transaction flow typing (external vs internal — net flows depend on it):
   SELECT txn_type, flow_type, COUNT(*) FROM <SCHEMA>.transaction GROUP BY 1,2 ORDER BY 3 DESC LIMIT 20;
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | analysis horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs in relations/queries |
| 3 | snapshot cadence | align return/AUM window logic; set horizon to a real snapshot date |
| 4 | clean `net_external_flow` | if absent, derive from `transaction.flow_type` (`return-definition.md`) |
| 5 | single reporting currency | add FX conversion before summing market_value (`notes/grain.md`) |
| 6 | FIGI present (public join key) | if only CUSIP/ISIN, join on those; confirm GICS mapping source |
| 7 | household/identity layer | point `household_grain`; collapse before counting (`identity-resolution.md`) |
| 8 | external-flow classification | tune `is_external_flow` in `relations/transaction.tql` |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain` for a live compile test. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (flip `unverified` → `verified`).
4. Assert the invariants there (weights ∈ [0,1]; active = portfolio − benchmark; etc.).

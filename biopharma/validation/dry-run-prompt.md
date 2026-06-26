# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the Rx vendor + vintage, gross/net fields, and the horizon, then re-point
`ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list. Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).

0) Data horizon:
   SELECT MAX(period_month) FROM <SCHEMA>.rx_fact;

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('product','market','hcp','hco','payer_plan','territory','rep',
                        'rx_fact','sales_fact','call_activity','formulary')
   ORDER BY table_name, ordinal_position;

3) Rx metrics present? (TRx/NRx/NBRx)
   SELECT COUNT(*) rows, COUNT(trx) has_trx, COUNT(nrx) has_nrx, COUNT(nbrx) has_nbrx
   FROM <SCHEMA>.rx_fact;

4) Sales gross AND net? (revenue must be net)
   SELECT COUNT(*) rows, COUNT(gross_sales) has_gross, COUNT(net_sales) has_net FROM <SCHEMA>.sales_fact;

5) Enums the surfaces depend on:
   SELECT is_own, COUNT(*) FROM <SCHEMA>.product GROUP BY is_own;
   SELECT market_id, COUNT(*) FROM <SCHEMA>.product GROUP BY market_id ORDER BY 2 DESC LIMIT 20;
   SELECT target_tier, COUNT(*) FROM <SCHEMA>.hcp GROUP BY target_tier;
   SELECT access_status, COUNT(*) FROM <SCHEMA>.formulary GROUP BY access_status;

6) Prescriber decile distribution (targeting surfaces):
   SELECT decile, COUNT(*) FROM <SCHEMA>.hcp GROUP BY decile ORDER BY decile;

7) HCP identity / vendor crosswalk?
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>'
     AND (table_name ILIKE '%hcp%master%' OR table_name ILIKE '%npi%' OR table_name ILIKE '%xwalk%'
       OR table_name ILIKE '%alignment%');

8) Rx data vintage / restatement (ask the data owner): which vendor (IQVIA/Symphony), what projection
   + alignment vintage, and how often is history restated?
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs |
| 3 | TRx/NRx/NBRx availability | note which metrics exist; adjust `rx_volume`/`market_share` |
| 4 | gross AND net | revenue surfaces require net; if only gross, flag (`gross-to-net.md`) |
| 5 | is_own / market_id / target_tier / access_status enums | tune relations + filters + the market basket |
| 6 | decile scale | adjust `decile_coverage` `min_decile` |
| 7 | HCP identity layer | resolve before counting prescribers (`identity-resolution.md`) |
| 8 | Rx vintage | pin the vintage in goldens; expect history to restate (`grain.md`) |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`) **with the
   data vintage**.
4. Assert the invariants there (share ∈ [0,1]; net ≤ gross; reach ∈ [0,1]; etc.).

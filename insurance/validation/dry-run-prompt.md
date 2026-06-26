# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, premium earning, claim/reserve fields, and the horizon, then re-point
`ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list. Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).

0) Data horizon:
   SELECT MAX(as_of_month) FROM <SCHEMA>.premium_earned;  -- or MAX(loss_date) FROM <SCHEMA>.claim

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('policyholder','policy','coverage','premium_earned','claim',
                        'claim_transaction','producer')
   ORDER BY table_name, ordinal_position;

3) Premium: earned series or written-only? (ratios need earned)
   SELECT COUNT(*) rows, COUNT(earned_premium) has_earned, COUNT(written_premium) has_written
   FROM <SCHEMA>.premium_earned;

4) Incurred available? (paid + case reserve)
   SELECT COUNT(*) rows, COUNT(paid_loss) has_paid, COUNT(case_reserve) has_reserve FROM <SCHEMA>.claim;

5) Status / renewal enums (surfaces hard-code these):
   SELECT status, COUNT(*) FROM <SCHEMA>.policy GROUP BY status;
   SELECT renewal_status, COUNT(*) FROM <SCHEMA>.policy GROUP BY renewal_status;
   SELECT status, COUNT(*) FROM <SCHEMA>.claim GROUP BY status;

6) Line of business + cause-of-loss values (classification):
   SELECT line_of_business, COUNT(*) FROM <SCHEMA>.policy GROUP BY line_of_business ORDER BY 2 DESC;
   SELECT cause_of_loss, COUNT(*) FROM <SCHEMA>.claim GROUP BY cause_of_loss ORDER BY 2 DESC LIMIT 20;

7) Accident vs report date populated?
   SELECT COUNT(*) rows, COUNT(loss_date) has_loss, COUNT(report_date) has_report FROM <SCHEMA>.claim;

8) Identity / party master exists?
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>'
     AND (table_name ILIKE '%party%' OR table_name ILIKE '%household%' OR table_name ILIKE '%master%');
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs |
| 3 | earned premium exists | if written-only, add a pro-rata earning derivation (`premium-definition.md`) |
| 4 | incurred computable | if no case reserve, loss ratio is paid-only — flag it (`reserve-definition.md`) |
| 5 | status/renewal enums | adjust literals in `policy.tql`, `retention_rate.tql`, `reserve_position.tql` |
| 6 | LOB + cause values | tune `dimensions/line_of_business.tql`, `dimensions/peril.tql`, seeds |
| 7 | accident vs calendar basis | set `loss_date` usage (`loss-ratio-definition.md`) |
| 8 | identity layer | resolve insureds before counting (`identity-resolution.md`) |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`).
4. Assert the invariants there (combined = loss + expense; incurred ≥ paid; etc.).

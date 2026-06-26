# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the rent basis (contractual vs market), the billed/paid ledger fields, the
status/renewal enums, and the reporting horizon, then re-point `ontology/schema.tql`. Run once per
connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list to your property-management book of record (Yardi/MRI/RealPage/Entrata).
Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).

0) Data horizon (the reporting "as-of" date — NOT the wall clock):
   SELECT MAX(period_month) FROM <SCHEMA>.property_financial;  -- or MAX(period_month) FROM <SCHEMA>.lease_ledger

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('property','unit','lease','tenant','lease_ledger',
                        'property_financial','work_order','owner')
   ORDER BY table_name, ordinal_position;

3) Rent basis: contractual in-place rent vs market/asking rent?
   SELECT COUNT(*) rows, COUNT(monthly_rent) has_contractual FROM <SCHEMA>.lease;
   SELECT COUNT(*) rows, COUNT(market_rent) has_market FROM <SCHEMA>.unit;

4) Ledger fields: billed + paid present? (collections/delinquency need both + due_date)
   SELECT COUNT(*) rows, COUNT(amount_billed) has_billed, COUNT(amount_paid) has_paid,
          COUNT(due_date) has_due FROM <SCHEMA>.lease_ledger;

5) Status / renewal enums (surfaces hard-code these):
   SELECT status, COUNT(*) FROM <SCHEMA>.unit GROUP BY status;        -- expect occupied/vacant/down
   SELECT status, COUNT(*) FROM <SCHEMA>.lease GROUP BY status;       -- expect active/expired/terminated/pending
   SELECT renewal_status, COUNT(*) FROM <SCHEMA>.lease GROUP BY renewal_status;
   SELECT status, COUNT(*) FROM <SCHEMA>.work_order GROUP BY status;

6) Property type + market values (classification):
   SELECT property_type, COUNT(*) FROM <SCHEMA>.property GROUP BY property_type ORDER BY 2 DESC;
   SELECT market, COUNT(*) FROM <SCHEMA>.property GROUP BY market ORDER BY 2 DESC LIMIT 20;

7) NOI inputs present? (rental + other income, operating expense — NOT debt/capex)
   SELECT COUNT(*) rows, COUNT(rental_income) has_rental, COUNT(other_income) has_other,
          COUNT(operating_expense) has_opex FROM <SCHEMA>.property_financial;

8) Ownership / fund segregation master exists? (multi-owner managers segregate by this)
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>'
     AND (table_name ILIKE '%owner%' OR table_name ILIKE '%fund%' OR table_name ILIKE '%entity%');
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs |
| 3 | rent basis | rent_roll is **contractual** `lease.monthly_rent`; market/asking is `unit.market_rent` — keep them distinct (`notes/occupancy-rent.md`) |
| 4 | ledger billed/paid/due | if billed-only or paid-only, collections/delinquency are partial — flag it (`notes/collections.md`) |
| 5 | status/renewal enums | adjust literals in `unit.tql`, `lease.tql`, `renewal_rate.tql`, `occupancy_rate.tql`, `work_order_resolution.tql` |
| 6 | property type + market values | tune `dimensions/property.tql`, `dimensions/geography.tql`, seeds |
| 7 | NOI inputs | if income/opex split differs, adapt `relations/property_financial.tql` (`notes/noi-definition.md`); keep debt/capex below the line |
| 8 | ownership layer | segregate by owner/fund before aggregating across managed portfolios (`notes/governance-pii-fairhousing.md`) |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`).
4. Assert the invariants there (opex_ratio + noi_margin ≈ 1; rates ∈ [0,1]; expiring ⊆ in-force; etc.).

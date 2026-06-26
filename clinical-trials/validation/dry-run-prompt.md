# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the SDTM mapping, the MedDRA version, and the data-cut, then re-point
`ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list. Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).

0) Data-cut date:
   SELECT MAX(visit_date) FROM <SCHEMA>.visit;   -- or the documented snapshot/cut date

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names / SDTM domains to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('study','site','subject','visit','adverse_event','protocol_deviation','edc_query')
   ORDER BY table_name, ordinal_position;

3) "Enrolled" semantics — is enrollment_date populated, and what does it mean?
   SELECT COUNT(*) subjects, COUNT(screen_date) screened, COUNT(enrollment_date) enrolled FROM <SCHEMA>.subject;

4) Subject status enum:
   SELECT status, COUNT(*) FROM <SCHEMA>.subject GROUP BY status;

5) AE severity + seriousness representation:
   SELECT severity, COUNT(*) FROM <SCHEMA>.adverse_event GROUP BY severity ORDER BY severity;
   SELECT serious, COUNT(*) FROM <SCHEMA>.adverse_event GROUP BY serious;

6) MedDRA / CTCAE versions (ask the data owner or check a metadata table):
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>'
     AND (table_name ILIKE '%meddra%' OR table_name ILIKE '%dict%version%');

7) ⚠️ Treatment arm — confirm it exists and how it is GATED (blinded):
   SELECT COUNT(DISTINCT arm) arms FROM <SCHEMA>.subject;   -- do NOT expose arm-level metrics by default

8) Query store + open ages:
   SELECT status, COUNT(*) FROM <SCHEMA>.edc_query GROUP BY status;
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | data-cut | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns (SDTM mapping) | repoint backings in `schema.tql`; fix column refs |
| 3 | "enrolled" definition | confirm `enrollment_date` semantics (`notes/enrollment.md`) |
| 4 | subject status enum | adjust literals in subject/discontinuation/screen-fail surfaces |
| 5 | severity scale + serious flag | align `ae.severity` (CTCAE) + `ae.serious` (`notes/safety.md`) |
| 6 | MedDRA/CTCAE version | pin the version in goldens (`notes/coding-tuple.md`) |
| 7 | arm column + gating | ensure arm is blinded/gated — never default-group (`governance-blinding-pii.md`) |
| 8 | query store | adjust `edc_query.status` literals |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`) **with the
   data-cut + MedDRA version**.
4. Assert the invariants there (rates ∈ [0,1]; SAE ≤ AE; enrolled ≤ screened; etc.).

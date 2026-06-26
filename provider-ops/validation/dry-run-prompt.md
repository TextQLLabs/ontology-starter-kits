# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the encounter-type and disposition enums, the LOS basis (precomputed vs derived),
the OR block-minutes grain, the denial flag, the appointment status enum, and the reporting horizon,
then re-point `ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list to your delivery book of record (Epic Clarity/Caboodle, Oracle
Health/Cerner, MEDITECH, plus the ADT / scheduling / OR / revenue-cycle warehouse). Paste output back
into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).
Do NOT output patient identifiers (MRN, name, DOB) — counts and aggregates only.

0) Data horizon (the reporting "as-of" date — NOT the wall clock):
   SELECT MAX(CAST(discharge_ts AS DATE)) FROM <SCHEMA>.encounter;  -- or MAX(census_date) FROM <SCHEMA>.bed_census

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('patient','provider','facility','department','encounter',
                        'bed_census','or_case','appointment','charge')
   ORDER BY table_name, ordinal_position;

3) Encounter-type + LOS basis (the spine; surfaces hard-code 'inpatient' / 'ed'):
   SELECT encounter_type, COUNT(*) FROM <SCHEMA>.encounter GROUP BY encounter_type;   -- expect inpatient/ed/outpatient/observation
   SELECT COUNT(*) rows, COUNT(los_days) has_los, COUNT(drg_weight) has_drg_wt,
          COUNT(discharge_ts) has_discharge FROM <SCHEMA>.encounter;

4) Discharge disposition enum (LWBS + death exclusion depend on these literals):
   SELECT discharge_disposition, COUNT(*) FROM <SCHEMA>.encounter GROUP BY discharge_disposition ORDER BY 2 DESC;
   -- expect home/snf/rehab/transfer/ama/expired/lwbs/… ; confirm 'lwbs' (ED) and 'expired' (death) spellings

5) Bed census grain (occupancy needs occupied + available, one row / facility / day):
   SELECT COUNT(*) rows, COUNT(DISTINCT facility_id) facilities, COUNT(DISTINCT census_date) days,
          COUNT(occupied_beds) has_occ, COUNT(available_beds) has_avail FROM <SCHEMA>.bed_census;

6) OR block-minutes grain (utilization denominator — per case, or per room/day?):
   SELECT COUNT(*) rows, COUNT(actual_minutes) has_actual, COUNT(block_minutes) has_block,
          COUNT(DISTINCT or_room) rooms FROM <SCHEMA>.or_case;

7) Appointment status enum (no-show / cancellation depend on these literals):
   SELECT status, COUNT(*) FROM <SCHEMA>.appointment GROUP BY status;   -- expect arrived/no_show/cancelled/bumped

8) Revenue-cycle denial flag present? (denial rate needs billed + a denial flag/status)
   SELECT COUNT(*) rows, COUNT(billed_amount) has_billed, COUNT(paid_amount) has_paid,
          SUM(CASE WHEN denial_flag THEN 1 ELSE 0 END) denied, COUNT(payer_type) has_payer
   FROM <SCHEMA>.charge;

9) ED LOS timestamp precision (sub-day; drives the dialect choice — Q below):
   SELECT MIN(admit_ts), MIN(discharge_ts) FROM <SCHEMA>.encounter WHERE encounter_type='ed';

10) Dialect for sub-day diff + date math (informs ed_throughput / readmission_rate):
    -- Confirm the warehouse engine (Databricks/Spark, Snowflake, Redshift, BigQuery) so the
    -- unix_timestamp(...) and date_add(...) idioms can be swapped per STANDARDS.md.
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | horizon | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs in `relations/*.tql` |
| 3 | encounter-type enum + LOS basis | adjust `'inpatient'`/`'ed'` literals; if `los_days` is derived (not stored), compute from admit/discharge (`notes/los-definition.md`) |
| 4 | disposition enum | adjust `'lwbs'` (ED, `ed_throughput`) and `'expired'` (death exclusion, `readmission_rate`) literals; tune `reference/terminology/discharge_disposition.csv` |
| 5 | bed-census grain | occupancy is bed-days from the midnight snapshot — if census is hourly or per-unit, aggregate to facility/day first (`notes/capacity-definition.md`) |
| 6 | OR block grain | the synthetic models `block_minutes` **per case**; a real system allocates per room/day — re-base the denominator (`notes/or-utilization.md`) |
| 7 | appointment status enum | adjust literals in `appointment_no_show_rate.tql` (`'no_show'`, `'cancelled'`); decide how `'bumped'` (clinic-cancelled) is treated (`notes/access-definition.md`) |
| 8 | denial flag | if denial is a status code (not a boolean), map it to `denial_flag` in `relations/charge.tql` (`notes/denial-definition.md`) |
| 9–10 | timestamp precision + engine | swap `unix_timestamp(...)` (ED LOS) and `date_add(...)` (readmission) per `STANDARDS.md` and re-pin |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`).
4. Assert the invariants there (rates ∈ [0,1]; the three inpatient surfaces agree on the discharge
   count; occupied ≤ available bed-days; etc.).

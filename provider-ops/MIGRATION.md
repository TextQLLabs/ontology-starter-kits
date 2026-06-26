# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any delivery / health-system book of record — **Epic Clarity / Caboodle**, **Oracle Health
/ Cerner**, **MEDITECH**, plus the **ADT / scheduling / OR / revenue-cycle** warehouse that feeds
operations reporting — on any warehouse (Snowflake, Redshift, Databricks, BigQuery). Budget: a
half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, the encounter-type and disposition enums, the LOS basis (precomputed vs derived), the
bed-census grain, the OR block-minutes grain, the appointment status enum, the denial flag, and the
data horizon. Epic Clarity (transactional, `PAT_ENC`-style) differs from Caboodle (Kimball-modeled,
`*Fact`/`*Dim`); Cerner/Oracle Health (`ENCOUNTER`, `CLINICAL_EVENT`, or a CCL/HealtheIntent extract)
and MEDITECH (DR / NPR) differ again — discover, don't assume.

## Step 1 — Determine your grain (before editing)
Is `los_days` **precomputed** on the encounter, or must it be derived from admit/discharge? Is the
**bed census** one row per facility/day (so occupied/available sum cleanly to bed-days), or hourly /
per-unit? Is OR `block_minutes` allocated **per room/day** (real) or carried per case (synthetic
default)? Is the **charge** one row per rev-cycle line with a denial flag, or is denial a status code
on a claim header? Read `notes/los-definition.md`, `notes/capacity-definition.md`,
`notes/or-utilization.md`, and `notes/denial-definition.md`. This shapes every metric. Vendor notes:
Epic Clarity `PAT_ENC_HSP` / `CLARITY_ADT` / `OR_LOG`, Caboodle `EncounterFact` / `BedCensusFact`,
Cerner `ENCOUNTER` / `SURGICAL_CASE`, MEDITECH abstract/billing tables.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`patient`, `provider`, `facility`, `department`, `encounter`, `bed_census`,
`or_case`, `appointment`, `charge`). Set `analysis_end_date` to your reporting horizon (Step 0) — it
is the as-of date, not the wall clock.

## Step 3 — Resolve joins & service lines
Confirm the spine keys (`patient_id`, `encounter_id`, `provider_id`, `facility_id`, `department_id`)
and that `bed_census` / `or_case` / `appointment` / `charge` join back to facility/encounter. Find
the **service-line** mapping (encounters reach a service line through `department.service_line`) and
confirm whether your system uses department, specialty, or DRG-MDC to define service lines. Record
verdicts in `databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.
Re-run until clean. (This is the step that catches an ETL/extract column-name mismatch — e.g. a
charge column named `billed` instead of `billed_amount`, or `los` instead of `los_days` — before any
number is trusted.)

## Step 5 — Fix dataset-specific literals
- `encounter_type` (`inpatient`/`ed`/`outpatient`/`observation`), `discharge_disposition`
  (especially `lwbs` for ED and `expired` for the readmission death-exclusion), `appointment.status`
  (`arrived`/`no_show`/`cancelled`/`bumped`), and `denial_flag` enumerations (dry-run) → relations +
  queries.
- LOS basis: keep **inpatient** `los_days` (calendar days) distinct from **ED** LOS (sub-day, derived
  from timestamps) — `notes/los-definition.md`, `notes/ed-throughput.md`.
- OR utilization denominator: re-base `block_minutes` to your **room/day** allocation if it is not
  carried per case (`notes/or-utilization.md`).
- Disposition / DRG / service-line classification → `reference/terminology/discharge_disposition.csv`,
  `ms_drg.csv`, `service_line.csv` (pin the MS-DRG **fiscal year** — weights re-base annually).

## Step 6 — Tune governance & entitlements
`config/org_context.md` CONFIG (`min_cell_size`) + the PHI identifier inventory
(`notes/governance-phi.md`: `patient_id`/`mrn` join-key-only, `birth_date` → age/age-band only,
`zip3` de-identified) + **HIPAA** minimum-necessary and Safe-Harbor guardrails (never output patient
identifiers; small-cell suppression on patient-level cuts). Define **persona entitlements** (who
reaches patient/encounter-level detail vs facility/service-line aggregates) in `ana.md` /
`behaviors/<role>/`. Compliance / the privacy officer signs off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: LOS basis (inpatient calendar days vs ED hours), occupancy basis (midnight
census bed-days), CMI (MS-DRG fiscal year), readmission (operational 30-day vs the CMS risk-adjusted
measure), denial (dollar-weighted vs line-count), access (no-show vs cancellation vs bumped). Keep
the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a business owner (operations / decision support / patient access /
revenue integrity), pin in `validation/golden-queries.md` (`unverified` → `verified`). Re-run on
every schema/seed change; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **Inpatient LOS and ED LOS are different metrics.** Inpatient LOS is **calendar days** (often
   precomputed `los_days`); ED LOS is **sub-day**, derived from the admit→discharge timestamp. Mixing
   them, or running ED through the day-grain path, distorts both. → `notes/los-definition.md`,
   `notes/ed-throughput.md`.
2. **Bed occupancy is bed-days from the midnight census, not a row per patient.** Summing a hourly or
   per-unit census without aggregating to facility/day double-counts. Occupied ≤ available by
   construction. → `notes/capacity-definition.md`.
3. **OR utilization is only as good as the block denominator.** Dividing actual minutes by a
   per-case minute instead of true **room/day prime-time block** flatters or distorts utilization.
   → `notes/or-utilization.md`.
4. **Operational readmission ≠ the CMS risk-adjusted measure.** This surface is a plain 30-day
   all-cause operational rate (death-excluded index); the risk-adjusted, condition-specific CMS
   measure lives in the healthcare-payer sibling. Don't compare them. → `notes/readmission-operational.md`.
5. **CMI re-bases every fiscal year.** MS-DRG relative weights change annually; pin the fiscal year
   or CMI drifts against published benchmarks. → `reference/terminology/ms_drg.csv`,
   `notes/case-mix-index.md`.
6. **Validate mechanically, not by stakeholder.** `information_schema` + a compile test catch the
   structural bugs (a charge column named `billed` instead of `billed_amount`, a missing `drg_weight`)
   before anyone debates a number. → `validation/validate_tql.py`, Step 4 mandatory.
7. **Dialect idioms are isolated.** `unix_timestamp(...)` (ED LOS) and `date_add(...)` (readmission)
   are Spark/Databricks; swap them per `STANDARDS.md` when re-pointing and re-pin the goldens.

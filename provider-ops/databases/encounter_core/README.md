# Database: `core` (reference model) — NOT YET VALIDATED on a customer warehouse

The reference physical model the ontology is authored against — a generic **acute-care
operations** book of record (the shape an Epic Clarity/Caboodle, Oracle Health/Cerner, or MEDITECH
extract plus an ADT / scheduling / OR / revenue-cycle warehouse lands in). ⚠️ This documents the
*reference* model, not your warehouse; **copy this folder shape and rewrite it for yours** during the
dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render) and
> **validated live against a synthetic `encounter_core` warehouse** (`validation/schema-mapping.md`,
> `validation/golden-queries.md`); **not yet run against a live customer connector** — confirm
> names/values via `validation/dry-run-prompt.md`.

## Join keys
- **patient_id** · **encounter_id** · **provider_id** · **facility_id** · **department_id**
  (the encounter is the spine; bed census / OR case / appointment / charge join back to it and to
  facility)

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `patient` | 1 / patient | patient_id, mrn, birth_date, sex, zip3, deceased_flag · ⚠️ PHI |
| `provider` | 1 / provider | provider_id, npi, specialty, provider_type (attending/operating/referring) |
| `facility` | 1 / facility (hospital/campus) | facility_id, name, region, staffed_beds |
| `department` | 1 / department/unit | department_id, facility_id, dept_type (ip/ed/or/clinic), service_line, cost_center |
| `encounter` | 1 / encounter (visit/stay) | encounter_id, patient_id, facility_id, department_id, attending_provider_id, encounter_type (inpatient/ed/outpatient/observation), admit_ts, discharge_ts, los_days, drg_code, drg_weight, discharge_disposition, is_planned_admission |
| `bed_census` | 1 / facility / census date | facility_id, census_date, available_beds, occupied_beds |
| `or_case` | 1 / surgical case | or_case_id, encounter_id, facility_id, or_room, case_date, scheduled_minutes, actual_minutes, block_minutes |
| `appointment` | 1 / scheduled appointment | appointment_id, patient_id, provider_id, department_id, scheduled_ts, status (arrived/no_show/cancelled/bumped) |
| `charge` | 1 / charge or rev-cycle line | encounter_id, post_date, billed_amount, paid_amount, payer_type, denial_flag |

## Synthetic `encounter_core` validation estate (the live run)
The model was validated against a deterministic synthetic warehouse on Databricks
(`wealth_advisory_demo.provider_demo`); row counts: facility **10** / department **50** / provider
**500** / patient **100k** / encounter **200k** / bed_census **3,660** (10 × 366) / or_case **30k** /
appointment **300k** / charge **500k**. Horizon **2024-12-31**, window **2024-01-01 … 2024-12-31**.
Mapping, generation, and modeling choices (notably OR `block_minutes` carried **per case** in the
synthetic vs. per room/day in reality) are recorded in `validation/schema-mapping.md`; the pinned
values and invariants are in `validation/golden-queries.md`.

## Structural facts to confirm on YOUR warehouse (dry-run)
- **LOS basis**: is `los_days` precomputed (calendar days, inpatient) or derived? ED LOS is **sub-day**
  and derived from `admit_ts`/`discharge_ts` (`notes/los-definition.md`, `notes/ed-throughput.md`).
- **Bed census**: one row per facility/day, with `occupied_beds` + `available_beds`? Occupancy is
  bed-days from the **midnight snapshot**, not a row per patient (`notes/capacity-definition.md`).
- **OR block-minutes**: allocated per **room/day** (real) or carried per case (synthetic default)?
  Re-base the `or_utilization` denominator accordingly (`notes/or-utilization.md`).
- **Disposition enum**: real values for `discharge_disposition`, especially `lwbs` (ED) and `expired`
  (the readmission death-exclusion) — NUBC FL17 (`reference/terminology/discharge_disposition.csv`).
- **DRG weights**: is `drg_weight` populated, and on which **MS-DRG fiscal year**? (CMI re-bases
  annually — `reference/terminology/ms_drg.csv`, `notes/case-mix-index.md`)
- **Appointment status**: real values (`arrived`/`no_show`/`cancelled`/`bumped`) and how `bumped`
  (clinic-cancelled) is treated (`notes/access-definition.md`).
- **Denial**: is `denial_flag` a boolean line flag, or a status code on a claim header?
  (`notes/denial-definition.md`)
- **Dialect**: the engine (Databricks/Spark vs Snowflake/Redshift/BigQuery) — swap `unix_timestamp`
  (ED LOS) and `date_add` (readmission) per `STANDARDS.md`.
- **PHI**: `patient_id`/`mrn` are join-key-only; never output identifiers (`notes/governance-phi.md`).

Per-table detail: add `tables/*.md` as you document the customer's real schema.

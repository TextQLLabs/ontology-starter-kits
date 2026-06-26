# Schema mapping — validated against a synthetic `encounter_core` warehouse

The provider / health-system operations ontology was validated **2026-06-24** against a **synthetic
acute-care operations warehouse** on Databricks (`wealth_advisory_demo.provider_demo`), generated
server-side with deterministic SQL (hash-based pseudo-random). This records the mapping + generation
so the run is reproducible. The shipped `ontology/schema.tql` keeps the generic `core.*` template;
this is the validation overlay.

## Backing mapping
Column names were designed to match the ontology contract exactly, so the overlay is a pure
schema-prefix swap (no renaming subqueries):

| Logical backing (`schema.tql`) | Physical (`wealth_advisory_demo.provider_demo`) |
|---|---|
| `patient` | `patient` (100k; mrn, birth_date, sex, zip3, deceased_flag — PHI) |
| `provider` | `provider` (500; specialty, provider_type, npi) |
| `facility` | `facility` (10; region, staffed_beds) |
| `department` | `department` (50; facility_id, dept_type ip/ed/or/clinic, service_line, cost_center) |
| `encounter` | `encounter` (200k; encounter_type, admit_ts/discharge_ts, los_days, drg_code, drg_weight, discharge_disposition, is_planned_admission) |
| `bed_census` | `bed_census` (3,660; 1 / facility / day = 10 × 366; available_beds, occupied_beds) |
| `or_case` | `or_case` (30k; or_room, case_date, scheduled_minutes, actual_minutes, block_minutes) |
| `appointment` | `appointment` (300k; scheduled_ts, status arrived/no_show/cancelled/bumped) |
| `charge` | `charge` (500k; post_date, billed_amount, paid_amount, payer_type, denial_flag) |
| `analysis_end_date` | `DATE '2024-12-31'` |
| `drg_ref` / `service_line_ref` / `disposition_ref` | federated from `reference/terminology/*.csv` (zero warehouse writes) |

Generation script: `/tmp/gen_provider.py` (deterministic; rerun to rebuild identically). The
synthetic schema is left in place as a reusable provider-operations validation target (sibling of
`wealth_advisory_demo`).

## Notable modeling choice in the synthetic estate
- **OR `block_minutes` is modeled per case.** A real OR system allocates a prime-time block per
  **room/day** and divides actual in-room minutes by that allocation. The synthetic generator carries
  `block_minutes` on the `or_case` row, so `or_utilization`'s
  `SUM(actual_minutes)/SUM(block_minutes)` (0.7748) approximates utilization at the case level rather
  than against true room/day block. On a live warehouse, confirm the block grain in the dry run and
  re-base the denominator if it is per room/day (`notes/or-utilization.md`).
- **`bed_census` is 10 facilities × 366 days = 3,660 rows** (2024 is a leap year), one midnight
  snapshot per facility/day — the bed-days basis for `bed_occupancy`.
- **`los_days` is precomputed** on the encounter (calendar days), so `length_of_stay` reads it
  directly; ED LOS, which is sub-day, is derived from the `admit_ts`/`discharge_ts` timestamps in
  `ed_throughput` instead.

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values and the invariants held (all rates ∈ [0,1]; the three
inpatient surfaces agree on 78,572 discharges; occupied bed-days ≤ available bed-days; the
readmission index is the death-excluded subset of inpatient discharges).

## Dialect notes confirmed during validation
- **`ed_throughput`** uses Spark/Databricks `unix_timestamp(...)` for sub-day ED LOS in hours —
  native on this warehouse; swap on Redshift/BigQuery per `STANDARDS.md`.
- **`readmission_rate`** uses Spark/Databricks `date_add(date, n)` for the 30-day lookahead — native
  here. The readmit lookahead extends ~30 days past the window's right edge; the synthetic data runs
  into early 2025 so the rate is not edge-truncated.

## Validator note (Unity Catalog 3-part names)
`validate_tql.py`'s column manifest / `--check-sql` parses 2-part `schema.table` names; it does not
build a manifest for 3-part `catalog.schema.table` Databricks names (static `${ref}` resolution still
passes). The live run via the SQL API was used to validate columns/compilation here.

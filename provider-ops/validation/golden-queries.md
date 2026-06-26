# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated end-to-end (synthetic `encounter_core` warehouse on Databricks, 2026-06-24).**
> All 9 surfaces ran live; the **exact** values below are locked from that run and the invariants
> hold. Mapping + deterministic generation in `schema-mapping.md`; horizon **2024-12-31**, window
> **2024-01-01 … 2024-12-31**. The shipped `schema.tql` stays on the generic `core.*` template (it
> was repointed to `wealth_advisory_demo.provider_demo.*` only for the run, then reverted).
>
> **These values are exact for the deterministic demo estate** (facility 10 / department 50 /
> provider 500 / patient 100k / encounter 200k / bed_census 3,660 / or_case 30k / appointment 300k /
> charge 500k) and exist to catch drift — **re-pin against your warehouse**; they assert nothing
> about a real health system's operations.

| # | Surface | Call (params) | Expected (synthetic `encounter_core` warehouse) | Status |
|---|---|---|---|---|
| 1 | `length_of_stay` | `encounter_type="inpatient"`, window 2024 | 78,572 discharges · avg LOS **5.4814** days · total patient-days **430,685** | ✅ verified |
| 2 | `bed_occupancy` | window 2024 | occupied 1,059,049 / available 1,267,458 = **0.8356** | ✅ verified |
| 3 | `ed_throughput` | window 2024 | 60,187 ED encounters · avg ED LOS **5.49** h · LWBS 2,461 = **0.0409** | ✅ verified |
| 4 | `or_utilization` | window 2024 | 30,000 cases · used 3,470,358 / block 4,479,280 = **0.7748** | ✅ verified |
| 5 | `case_mix_index` | inpatient, window 2024 | 78,572 discharges · CMI **1.7427** · total DRG weight **136,923.61** | ✅ verified |
| 6 | `readmission_rate` | `days=30`, window 2024 | index 76,223 · readmits 2,410 = **0.0316** | ✅ verified |
| 7 | `discharge_volume` | inpatient, window 2024 | **78,572** discharges · **63,141** distinct patients | ✅ verified |
| 8 | `denial_rate` | window 2024 | denied $212,254,869 / billed $2,349,518,459 = **0.0903**; 45,032 / 500,000 charges | ✅ verified |
| 9 | `appointment_no_show_rate` | window 2024 | 36,327 / 300,000 = **0.1211** no-show; **0.0596** cancellation | ✅ verified |

## What each surface measures (and the governed definition it relies on)

1. **`length_of_stay` — average length of stay (ALOS).** `AVG(los_days)` over discharged encounters
   of a type (default `inpatient`) in the window, plus the discharge count and total patient-days
   (`SUM(los_days)`). The headline throughput/capacity metric. Caveat: counts on **discharge** date
   (not admit), and uses the precomputed `los_days` (confirm it is calendar days, midnight-to-
   midnight, not an hours-derived field). Relies on the discharged-encounter definition in
   `notes/los-definition.md` (`relations/encounter.tql` `is_discharged`). Pinned avg **5.4814** days
   across 78,572 discharges (total patient-days **430,685**).
2. **`bed_occupancy` — inpatient capacity utilization.** `SUM(occupied_beds) / SUM(available_beds)`
   over the daily midnight census in the window — occupied bed-days over available bed-days. The
   capacity-utilization metric. Caveat: built from the **midnight census snapshot** summed to
   bed-days, not a per-patient row; a census taken at a different hour shifts it. Relies on
   `notes/capacity-definition.md` (`relations/bed_census.tql`). Pinned **0.8356** (1,059,049 /
   1,267,458 bed-days).
3. **`ed_throughput` — emergency-department flow / access.** ED encounter volume, average ED length
   of stay in **hours** (sub-day, from the admit→discharge timestamp difference), and the
   left-without-being-seen (LWBS) rate over an **arrival** window. The ED flow signal. Caveat: LOS is
   computed with a timestamp difference (`unix_timestamp` — Spark/Databricks; see dialect note below)
   and windows on `admit_ts`, not discharge. Relies on `notes/ed-throughput.md`. Pinned **5.49** h
   avg LOS, LWBS rate **0.0409** (2,461 of 60,187 ED encounters).
4. **`or_utilization` — operating-room prime-time utilization.** `SUM(actual_minutes) /
   SUM(block_minutes)` over surgical cases in the window — actual in-room (wheels-in to wheels-out)
   minutes over allocated prime-time block minutes. The surgical-capacity metric. Caveat: in this
   synthetic estate `block_minutes` is modeled **per case** (so summing across cases approximates
   block time); a real OR system allocates block per **room/day** — confirm the denominator grain on
   your warehouse (`notes/or-utilization.md`). Pinned **0.7748** (3,470,358 / 4,479,280 minutes
   across 30,000 cases).
5. **`case_mix_index` — acuity / resource intensity.** `AVG(drg_weight)` across inpatient discharges
   in the window — the MS-DRG relative-weight average that normalizes volume and underlies most
   peer comparisons. Caveat: requires a populated `drg_weight`; pin the **MS-DRG fiscal year** (CMS
   re-bases the weights annually — `reference/terminology/ms_drg.csv`, `notes/case-mix-index.md`).
   Pinned CMI **1.7427** across 78,572 discharges (total DRG weight **136,923.61**).
6. **`readmission_rate` — 30-day all-cause readmission (operational).** Of inpatient discharges in
   the window (the index, excluding deaths, `discharge_disposition <> 'expired'`), the share followed
   by ANOTHER inpatient admission for the same patient within `days` (default 30). The
   operational definition — **NOT** the payer/CMS risk-adjusted measure (that lives in the
   healthcare-payer sibling). Caveat: the readmit lookahead can reach past the window's right edge
   (`admit_ts <= discharge_date + days`); data must extend ~30 days beyond `window_end` or the rate
   is understated. Relies on `notes/readmission-operational.md`. Pinned **0.0316** (2,410 readmits of
   76,223 index discharges).
7. **`discharge_volume` — throughput counter.** Count of discharged encounters of a type (default
   `inpatient`) over the window, plus distinct patients — the raw counter that pairs with ALOS and
   CMI. Caveat: discharges ≥ distinct patients (a patient can have multiple discharges). Relies on
   the same discharged-encounter definition as `length_of_stay` (`notes/los-definition.md`). Pinned
   **78,572** discharges across **63,141** distinct patients.
8. **`denial_rate` — revenue-cycle / clean-claim health.** `SUM(billed_amount WHERE denial_flag) /
   SUM(billed_amount)` over the post-date window, with the charge-count complement
   (`denied_charges / charges`). The rev-cycle health signal. Caveat: windows on `post_date`; a
   dollar-weighted rate differs from the line-count rate (both are pinned). Relies on
   `notes/denial-definition.md`. Pinned **0.0903** dollar-weighted ($212,254,869 denied of
   $2,349,518,459 billed; 45,032 of 500,000 charges denied).
9. **`appointment_no_show_rate` — ambulatory access.** No-show and cancellation rates over scheduled
   appointments in the window. The clinic access / utilization signal. Caveat: windows on
   `scheduled_ts` and depends on the status enum (`'arrived'|'no_show'|'cancelled'|'bumped'`) — a
   `bumped` (clinic-cancelled) slot is neither a no-show nor a patient cancellation, confirm the
   convention (`notes/access-definition.md`). Pinned no-show **0.1211** (36,327 of 300,000),
   cancellation **0.0596**.

## Invariants asserted
- All rates ∈ [0, 1]: `bed_occupancy` 0.8356 ✅; `ed_throughput.lwbs_rate` 0.0409 ✅;
  `or_utilization` 0.7748 ✅; `readmission_rate` 0.0316 ✅; `denial_rate` 0.0903 ✅;
  `appointment_no_show_rate.no_show_rate` 0.1211 ✅; `cancellation_rate` 0.0596 ✅.
- **Inpatient discharge count is identical across the three inpatient surfaces** that share the same
  discharged-encounter definition: `discharge_volume.discharges` = `length_of_stay.discharges` =
  `case_mix_index.discharges` = **78,572** ✅ (same `${encounter}` window, same
  `encounter_type='inpatient' AND discharge_ts IS NOT NULL` predicate).
- `occupied_bed_days ≤ available_bed_days` → 1,059,049 ≤ 1,267,458 ✅ (occupancy cannot exceed
  capacity; the ratio is therefore ≤ 1).
- `readmission_rate` index (76,223) ≤ `length_of_stay`/`discharge_volume` discharges (78,572) ✅ —
  the index set is the inpatient discharges **minus deaths** (`disposition <> 'expired'`), so it is a
  strict subset.
- `case_mix_index.total_drg_weight / case_mix_index.discharges = CMI` → 136,923.61 / 78,572 =
  **1.7427** ✅ (the mean is the sum over the count by construction).
- `length_of_stay.total_patient_days / length_of_stay.discharges = avg_los_days` → 430,685 / 78,572 =
  **5.4814** ✅.
- `denied_charges ≤ charges` → 45,032 ≤ 500,000 ✅; `denied_billed ≤ billed` ✅.
- `no_shows ≤ scheduled_appointments` → 36,327 ≤ 300,000 ✅.

## Dialect-sensitive spots (pinned on Spark/Databricks)
Two surfaces use Spark/Databricks-specific functions; the pinned values were produced with them.
When you re-point to another warehouse, swap these (and re-pin) — they are flagged in-line in the
`.tql` and in `STANDARDS.md`:
- **`ed_throughput`** uses `unix_timestamp(...)` to get sub-day ED LOS in hours. On Redshift use
  `DATEDIFF(second, admit_ts, discharge_ts)/3600.0`; on BigQuery
  `TIMESTAMP_DIFF(discharge_ts, admit_ts, SECOND)/3600.0`.
- **`readmission_rate`** uses `date_add(date, n)` for the 30-day lookahead. On Redshift use
  `DATEADD(day, ${days}, …)`; on BigQuery `DATE_ADD(d, INTERVAL ${days} DAY)`.

## How to re-pin against your warehouse
Run `validation/dry-run-prompt.md`, repoint `schema.tql`, then `python3 validation/validate_tql.py
--check-sql` into Ana (or `--dsn … --explain`). Run each surface with the pinned params against your
data, confirm with a business owner (operations / decision support / patient access / revenue
integrity), and replace the synthetic values above (`verified` → re-pinned on your estate). Re-run on
every schema/seed change; alert on drift.

> A real ADT / scheduling / OR / revenue-cycle book of record (Epic Clarity/Caboodle, Oracle
> Health/Cerner, MEDITECH) with true per-room/day OR block allocation, full MS-DRG grouping, and
> risk-adjusted quality measures remains the target for the acuity and quality extensions. This
> synthetic run validates the governed surfaces end-to-end.

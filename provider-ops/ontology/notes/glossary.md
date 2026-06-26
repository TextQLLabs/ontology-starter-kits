# Glossary — canonical health-system operations terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Your definition* to your
system's reality and keep the structure. The durable asset is the pattern: one term → one governed
definition → one place it resolves. The **variance** column matters: the same word is defined
differently across CMS, the Joint Commission, your EHR build, and your finance team — name which.

| Term | Starter definition | Resolves via | Where definitions vary |
|---|---|---|---|
| **Encounter** | A single visit or stay; grain `encounter_id`. The operational spine. | `relations/encounter.tql` · `notes/grain.md` | EHRs differ on whether a transfer-heavy stay is one encounter or several; ED→inpatient may be one or two. |
| **Inpatient** | Admitted stay, `encounter_type = 'inpatient'`; counts for ALOS/CMI/readmission. | `dimensions/encounter.tql` | The "two-midnight" rule and admit-vs-observation status drive whether a stay counts as inpatient. |
| **ED (emergency)** | `encounter_type = 'ed'`; sub-day, timestamp-based LOS. | `ed_throughput.tql` · `notes/ed-throughput.md` | Some systems split ED-treat-and-release from ED-then-admitted. |
| **Observation** | Outpatient bedded status, `encounter_type = 'observation'`. **Excluded from inpatient metrics.** | `notes/grain.md` | An *outpatient* status that occupies a bed — the inpatient/observation line is the #1 volume discrepancy. |
| **Outpatient** | `encounter_type = 'outpatient'`; clinic/procedure without admission. | `dimensions/encounter.tql` | Ambulatory access is tracked on `appointment`, not always on `encounter`. |
| **LOS (length of stay)** | Days from admit to discharge; `los_days` (inpatient/observation, precomputed). | `length_of_stay.tql` · `notes/los-definition.md` | Day-count conventions differ (admit-day +1? discharge day counted?); ED LOS is hours, not `los_days`. |
| **ALOS (average LOS)** | `AVG(los_days)` over discharged inpatient encounters in the window. | `length_of_stay.tql` · `notes/los-definition.md` | Mean vs. median; observation in/out; transfers in/out. |
| **GMLOS (geometric mean LOS)** | The CMS DRG-level benchmark LOS (`geometric_mean_los`). | `reference/terminology/ms_drg.csv` · `notes/los-definition.md` | A *DRG benchmark*, not your ALOS — used as the comparison, re-bases each fiscal year. |
| **Census / ADC** | Patients in beds at the midnight snapshot; ADC = average daily census = occupied bed-days / days. | `relations/bed_census.tql` · `notes/capacity-definition.md` | Midnight census vs. peak/rolling census; staffed vs. licensed beds in the denominator. |
| **Bed-day** | One occupied (or available) bed for one day; the unit you **sum** the census into. | `bed_occupancy.tql` · `notes/grain.md` | Occupied vs. available bed-days; which bed types are in scope. |
| **Bed occupancy** | Occupied bed-days / available bed-days over the window (from the midnight census). | `bed_occupancy.tql` · `notes/capacity-definition.md` | Staffed-bed vs. licensed-bed denominator changes the rate materially. |
| **CMI (case mix index)** | `AVG(drg_weight)` across inpatient discharges — acuity/resource intensity. | `case_mix_index.tql` · `notes/case-mix-index.md` | Which DRG system (MS-DRG vs APR-DRG) and which **fiscal-year** weight set; transfer-adjusted or not. |
| **DRG / MS-DRG** | Diagnosis-Related Group classifying an inpatient stay (`drg_code`). | `reference/terminology/ms_drg.csv` | MS-DRG (CMS/Medicare) vs APR-DRG (3M, all-payer) — different codes and weights; name which. |
| **Relative weight** | The DRG's CMS resource weight (`drg_weight` / `ms_drg.weight`); drives CMI. | `reference/terminology/ms_drg.csv` · `notes/case-mix-index.md` | Re-bases annually; encounter-stamped weight vs. current-table weight diverge across years. |
| **LWBS** | Left Without Being Seen — ED patients who leave before evaluation (`disposition = 'lwbs'`). | `ed_throughput.tql` · `notes/ed-throughput.md` | Some systems separate LWBS from LBTC (left before treatment complete) / eloped / AMA. |
| **OR prime-time** | The staffed, allocated surgical-block window (the `block_minutes` denominator). | `or_utilization.tql` · `notes/or-utilization.md` | Prime-time hours (e.g. 7a–3p / 7a–5p) are a local policy; off-hours and add-on cases differ. |
| **OR block utilization** | Actual in-room minutes / allocated block minutes (prime-time). | `or_utilization.tql` · `notes/or-utilization.md` | "Utilization" can mean in-room/block, scheduled/block, or raw room time/available time — name which. |
| **Discharge disposition** | Where the patient went after discharge (`discharge_disposition`). | `reference/terminology/discharge_disposition.csv` | UB-04 codes vs. EHR free-text categories; AMA/expired/transfer handling drives metric exclusions. |
| **Discharge volume** | Count of discharged encounters of a type in the window. | `discharge_volume.tql` · `notes/los-definition.md` | Discharges vs. admissions vs. patient-days — different counters for the same period. |
| **Readmission (operational)** | All-cause inpatient readmit within 30 days of an index inpatient discharge. | `readmission_rate.tql` · `notes/readmission-operational.md` | **NOT** the CMS risk-adjusted/planned-excluded measure — see the note. |
| **Denial rate** | Denied billed dollars / total billed (`denial_flag`); clean-claim is the complement. | `denial_rate.tql` · `notes/denial-definition.md` | Initial vs. final denials; gross vs. net; dollar-weighted vs. claim-count. |
| **Clean-claim rate** | Share of claims paid without denial — the complement of the denial rate. | `denial_rate.tql` · `notes/denial-definition.md` | "First-pass" clean-claim vs. eventual-resolution; line vs. claim grain. |
| **No-show** | A scheduled appointment the patient did not attend (`status = 'no_show'`). | `appointment_no_show_rate.tql` · `notes/access-definition.md` | No-show vs. cancellation vs. bump (clinic-cancelled); same-day vs. advance cancellation. |
| **Service line** | Clinical rollup of department/specialty (cardiology→Cardiovascular, …). | `reference/terminology/service_line.csv` · `notes/service-line.md` | Every system's service-line map is bespoke — override the seed. |

> **Scope note (from `schema.tql`):** this is the *acute-care health-system operations* vertical
> (the provider/delivery side: throughput, capacity, quality, access, revenue cycle). Payer claims,
> risk adjustment, and member analytics are the **healthcare-payer** sibling — don't stretch these
> terms onto it.

## How to override
1. Edit the row (or add one) with your system's definition; reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.

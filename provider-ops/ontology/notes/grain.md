# Grain — encounter vs. bed census vs. OR case vs. charge vs. appointment

**Status:** Adopted · **Read before any LOS, occupancy, throughput, CMI, denial, or volume count**

Health-system operations data has several grains that fan out into each other; joining across them
without care multiplies counts and double-states activity. This is the central trap of the
provider-operations vertical — the analog of the real-estate property/unit/lease/ledger fan-out and
the payer claim header/line trap. Every governed surface anchors on exactly one grain and reaches
the others only through declared keys.

| Backing (`schema.tql`) | Grain | Count / sum this for… |
|---|---|---|
| `patient` | 1 / patient | distinct-patient counts, segmentation — NOT visit volume (encounters are). ⚠️ PHI |
| `encounter` | 1 / encounter (a visit/stay) | discharge volume, ALOS, CMI, readmission, ED throughput — **the spine** |
| `bed_census` | 1 / facility / census_date (a midnight snapshot) | bed-days → occupancy. **NOT one row per patient** |
| `or_case` | 1 / surgical case | OR volume, in-room minutes, block utilization |
| `charge` | 1 / charge or rev-cycle line (many per encounter) | billed/denied dollars, clean-claim — NOT encounter counts |
| `appointment` | 1 / scheduled appointment | no-show / cancellation / access — NOT encounters |
| `department` | 1 / department/unit | the service-line bridge (`notes/service-line.md`); a dimension, never a fact to count |

## The traps

- **Census snapshot vs. bed-days.** `bed_census` is one row *per facility per day* holding the
  midnight count of `occupied_beds` and `available_beds`. It is **not** one row per patient and not a
  stay record. To get occupancy over a window you **sum** the daily snapshots into occupied bed-days
  and available bed-days, then divide (`bed_occupancy.tql`, `notes/capacity-definition.md`). Treating
  one census row as "a patient" or averaging the daily ratios instead of summing the numerator and
  denominator both give wrong numbers. The census is a *capacity* series; the encounter is a *stay*.

- **Counting charges as encounters.** `charge` is one row per rev-cycle line, and an encounter
  generates many lines. `COUNT(*)` on `charge` is a line count, never a visit count — for volume use
  `encounter`. To attribute dollars to a visit, `SUM` the charge lines grouped by `encounter_id`;
  never `COUNT(DISTINCT encounter_id)` off `charge` and call it discharges (it silently drops
  encounters with no posted charges and is the wrong grain regardless).

- **Observation vs. inpatient boundary.** `encounter_type` distinguishes `inpatient`, `observation`,
  `ed`, and `outpatient`. Observation is an *outpatient* status even though the patient occupies a
  bed, and it is excluded from inpatient ALOS, CMI, and the inpatient readmission index by the
  `encounter_type = 'inpatient'` filter. Whether observation patients consume beds counted in
  `bed_census` is a source-system question — confirm on re-point. Sliding observation into inpatient
  counts (or vice-versa) is the most common volume/ALOS discrepancy against a hospital's own reports.

- **ED LOS needs timestamps, not `los_days`.** `los_days` is a whole-day measure built for inpatient
  stays; an ED visit is hours, so `los_days` is null/zero/meaningless for it. ED LOS must be computed
  from `admit_ts`/`discharge_ts` as a sub-day timestamp difference (`ed_throughput.tql`,
  `notes/ed-throughput.md`). Using `los_days` for ED throughput silently reports zeros.

- **One encounter, many service lines?** An encounter rolls up to **one** owning/discharging
  `department_id` → one service line (`notes/service-line.md`). Transfers between units within a stay
  are not modeled as multiple encounters here; the encounter carries its final owning department.
  Confirm the source's transfer handling on re-point if unit-level throughput is needed.

## Why these live apart

Discharge volume (`encounter`), occupied bed-days (`bed_census`), surgical minutes (`or_case`),
billed dollars (`charge`), and scheduled slots (`appointment`) are five different denominators for
five different questions. They reconcile through `encounter_id`/`facility_id`/`department_id` but are
never interchangeable counts — keep them in separate scalar subqueries rather than one joined SELECT,
exactly as the governed surfaces do.

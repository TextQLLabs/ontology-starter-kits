# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against `databases/encounter_core/`; verify the grain before counting.
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **Know the grain** — patient vs. encounter vs. charge (line) vs. bed census (facility × day) vs.
   OR case vs. appointment. Don't fan-out counts; the midnight census is a point-in-time snapshot
   summed to bed-days, **not** a row per patient (`relations/bed_census.tql`).
4. **Encounter type is load-bearing.** `inpatient` / `ed` / `outpatient` / `observation` are
   different worlds — observation counted as inpatient skews ALOS, CMI, and volume
   (`relations/encounter.tql`). State which type a number covers.
5. **Point-in-time vs. window.** Bed occupancy is summed from daily census over the window; LOS, CMI,
   volume, denials, no-shows, and readmission are over a window keyed on the right date (discharge,
   post, scheduled, admit). State the window and its key.
6. **Readmission here is OPERATIONAL** — 30-day all-cause, same patient, next inpatient admission. It
   is **not** the CMS risk-adjusted measure (that's the `healthcare-payer` sibling)
   (`queries/readmission_rate.tql`).
7. **Governance.** `patient_id` / `mrn` are identifiers — join keys only, never analyzed or output;
   emit age / age-band, never raw birth_date; small-cell suppression (`relations/patient.tql`).
8. **Dialect.** ED LOS uses a timestamp diff and readmission uses `date_add` — both are dialect-specific
   and flagged inline; swap per engine when re-pointing.
9. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Length of stay / ALOS / patient-days** | `queries/length_of_stay.tql` · `relations/encounter.tql` |
| **Bed occupancy / census / capacity** | `queries/bed_occupancy.tql` · `relations/bed_census.tql` |
| **ED throughput / ED LOS / LWBS** | `queries/ed_throughput.tql` · `relations/encounter.tql` |
| **OR utilization / block time / surgical capacity** | `queries/or_utilization.tql` · `relations/or_case.tql` |
| **Case mix index / acuity** | `queries/case_mix_index.tql` · `reference/terminology/ms_drg.csv` |
| **Readmission (operational, 30-day all-cause)** | `queries/readmission_rate.tql` |
| **Discharge / encounter volume** | `queries/discharge_volume.tql` · `relations/encounter.tql` |
| **Denials / clean-claim / rev-cycle health** | `queries/denial_rate.tql` · `relations/charge.tql` |
| **No-shows / cancellations / clinic access** | `queries/appointment_no_show_rate.tql` · `relations/appointment.tql` |
| **Service-line rollups** | `dimensions/encounter.tql` (`service_line`) · `reference/terminology/service_line.csv` |
| **DRG → description / MDC / weight** | `reference/terminology/ms_drg.csv` · `dimensions/encounter.tql` (`drg`) |
| **Discharge-disposition groupings** | `reference/terminology/discharge_disposition.csv` · `relations/encounter.tql` |
| **Facility / region / multi-site cuts** | `dimensions/geography.tql` · `relations/facility.tql` |
| **Encounter-type / window / payer predicates** | `filters/encounter.tql` · `filters/compare.tql` |
| **What a business term means (census vs bed-days, observation vs inpatient…)** | `relations/encounter.tql` · `relations/bed_census.tql` |
| **Why an encounter / bed count looks doubled** | grain rules above · `relations/bed_census.tql` |
| **Patient PHI / minimum-necessary** | `relations/patient.tql` |
| **Setting up against a new warehouse / renaming tables** | `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which clinical data is licensed vs public** | `reference/terminology/README.md` |
| **How terminology seeds join (federated vs materialized)** | `reference/terminology/README.md` |

## Repo map
```
README.md                   what this is + the six layers + quick start
NORTH_STAR.md               READ FIRST — let Ana propose your North Star from your data
GETTING_STARTED.md          step-by-step: connect Ana, validate, start asking
config/                     per-deployment context, governance, agent instructions
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns (the 9 entities)
  dimensions/               grouping expressions (encounter/service-line, facility/geography, time)
  filters/                  reusable predicates (compare + encounter/charge/appointment)
  queries/                  governed query surfaces (the 9 metrics)
  notes/                    decision records: LOS, capacity, ED, OR, CMI, readmission, denial, access
reference/terminology/      public classification seeds (MS-DRG, service line, discharge disposition)
databases/encounter_core/   the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · golden-query fixtures
```

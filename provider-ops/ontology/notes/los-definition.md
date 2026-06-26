# Length of stay & discharge volume — the governed definition

**Status:** Adopted · **Surfaces:** `length_of_stay.tql`, `discharge_volume.tql`

The core throughput pair: how long discharged patients stayed (ALOS) and how many there were
(volume). Both read the **encounter** grain (`notes/grain.md`) joined to `department` for the
service-line cut (`notes/service-line.md`). The recurring trap is the denominator population — *which*
encounters, scoped *by what date*.

## ALOS = AVG(los_days) over discharged inpatient encounters in the window

- **Source = `encounter`, scoped to discharged encounters of a type** (default `inpatient`).
  `length_of_stay.tql` returns `discharges = COUNT(*)`, `avg_los_days = AVG(e.los_days)`, and
  `total_patient_days = SUM(e.los_days)` over encounters where `discharge_ts IS NOT NULL` and the
  discharge date falls in `[window_start, window_end]`.
- **The cohort is *discharged* encounters, windowed on the discharge date** (`CAST(discharge_ts AS
  DATE) BETWEEN …`). LOS is only defined for a completed stay — an open encounter has no LOS yet.
  Windowing on discharge (not admit) means a patient admitted in December and discharged in January
  counts in January, which is the standard "discharged-patient" view hospitals report.
- **`total_patient_days = SUM(los_days)`** is the patient-day volume (the LOS analog of bed-days) and
  is the correct base for cost-per-day and staffing analysis.

A reported ALOS without "average LOS over discharged inpatient encounters, windowed on discharge
date, for period X" stated is unfooted — say the basis.

## Discharge volume = COUNT of discharged encounters of a type in the window

- **Source = `encounter`.** `discharge_volume.tql` returns `discharges = COUNT(*)` and
  `distinct_patients = COUNT(DISTINCT patient_id)` over the same discharged-and-windowed cohort,
  optionally by service line. The pair to ALOS and CMI: same population, three different summaries.

## Rejected / alternative definitions (name which you mean)

- **Mean vs. median LOS.** The governed ALOS is the **mean** (`AVG`). LOS is right-skewed — a few very
  long stays pull the mean above the typical stay. Many clinical-ops teams prefer the **median** or
  the **GMLOS** (geometric mean, the CMS DRG benchmark in `ms_drg.geometric_mean_los`). Offer median /
  GMLOS as a comparison; don't silently report the mean when "typical LOS" was asked.
- **Discharges vs. admissions vs. patient-days.** Three counters for the same period. Discharges
  (windowed on `discharge_ts`) is the governed volume; admissions (windowed on `admit_ts`) is a
  different cohort; patient-days (`SUM(los_days)`) is the occupancy-equivalent. Name which.
- **Observation in or out.** The default `encounter_type = 'inpatient'` **excludes** observation
  (an outpatient bedded status, `notes/grain.md`). Pass `encounter_type = 'observation'` for that
  cohort, but never blend the two into "inpatient ALOS" — it's the most common discrepancy vs. a
  hospital's own report.
- **`los_days` precomputed vs. derived from timestamps.** ALOS uses the precomputed `los_days`. If
  `los_days` is null or you need an exact day-count convention (does discharge day count? admit-day
  +1?), derive from `admit_ts`/`discharge_ts` — and note the convention, because hospitals differ.
  **ED LOS is hours, never `los_days`** — use `ed_throughput.tql` (`notes/ed-throughput.md`).
- **Transfer / leave-of-absence days.** Whether transfer-out, acute-to-acute, and leave days are
  included in `los_days` is a source-system question. Confirm on re-point; CMS LOS conventions exclude
  some of these.

## On re-point
Verify `los_days` is populated and its day-count convention; confirm `discharge_ts` is reliably set
on completed stays (open stays must be NULL, not a default date); confirm `encounter_type` domain and
the inpatient/observation split; and confirm `department.service_line` for the service-line cut
(`notes/service-line.md`). Dry-run before trusting against published numbers.

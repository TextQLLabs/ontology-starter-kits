# Bed occupancy & capacity — the governed definition

**Status:** Adopted · **Surface:** `bed_occupancy.tql`

The inpatient capacity-utilization metric, built from the **bed census** grain (1 row / facility /
census_date — the midnight snapshot, `notes/grain.md`). The central trap is the difference between a
*snapshot* and a *bed-day sum*.

## Bed occupancy = occupied bed-days / available bed-days over the window

- **Source = `bed_census`, summed across the window.** `bed_occupancy.tql` returns
  `occupied_bed_days = SUM(occupied_beds)`, `available_bed_days = SUM(available_beds)`, and
  `bed_occupancy = SUM(occupied_beds) / SUM(available_beds)` over `census_date` in
  `[window_start, window_end]`, optionally for one facility.
- **It is built by summing the daily midnight snapshots into bed-days, then dividing the sums.** Each
  census row is one facility-day; summing `occupied_beds` over the window gives occupied bed-days,
  summing `available_beds` gives available bed-days. Dividing the *summed* numerator by the *summed*
  denominator correctly weights every day equally regardless of how the denominator varies day to day.
- **Average daily census (ADC)** = `occupied_bed_days / number_of_days` — the same numerator over the
  day count rather than over available bed-days. Both come from the same census sum.

A reported occupancy without "occupied bed-days / available bed-days from the midnight census, for
period X, staffed-bed denominator" stated is unfooted.

## Rejected / alternative definitions (name which you mean)

- **Average of daily ratios vs. ratio of sums.** Averaging each day's `occupied/available` ratio is
  **wrong** when `available_beds` varies (it equal-weights days regardless of capacity). The governed
  metric sums numerator and denominator separately, then divides. They only coincide when available
  beds are constant. Use the ratio of sums.
- **Snapshot vs. period metric.** A single census row answers "occupied right now" (point-in-time
  occupancy). The governed metric is a **period** rate over summed bed-days. Don't present one census
  day's ratio as the period occupancy, and never treat a census row as "a patient" (it's a count, not
  a stay — `notes/grain.md`).
- **Staffed vs. licensed beds in the denominator.** `available_beds` here is the **staffed/available**
  bed count — the operationally meaningful denominator (you can't occupy a bed with no nurse).
  Occupancy against **licensed** beds (`facility.staffed_beds` is the capacity context) is a lower,
  different number used for regulatory/capacity-planning views. Name which denominator; mixing them
  is a frequent discrepancy.
- **Midnight census vs. peak / rolling census.** The snapshot is the conventional **midnight** census.
  Peak (daily high-water mark) and rolling/hourly census measure surge differently and need a finer
  source than the daily snapshot. The reference model carries the midnight census only — flag if
  asked for peak.
- **Which bed types.** Whether ICU, observation, NICU, and behavioral beds are in `occupied_beds` /
  `available_beds` is a source question. Occupancy of "all beds" vs. "med-surg beds" differ — confirm
  scope on re-point.

## On re-point
Confirm `bed_census` truly is one row per facility per day (no duplicates fan out the sum — check
`GROUP BY facility_id, census_date HAVING COUNT(*) > 1`); confirm `available_beds` is staffed (not
licensed) and whether it already excludes blocked/down beds; confirm the census is the midnight
snapshot and which bed types are included; and confirm `census_date` has no gaps over the window (a
missing day understates bed-days). Dry-run before benchmarking.

# Case mix index (CMI) — the governed definition

**Status:** Adopted · **Surface:** `case_mix_index.tql`

CMI is the acuity / resource-intensity measure that normalizes volume — it underlies casemix-adjusted
LOS, cost, and reimbursement comparisons. Reads the **encounter** grain joined to `department` for
the service-line cut (`notes/grain.md`, `notes/service-line.md`).

## CMI = AVG(drg_weight) across inpatient discharges in the window

```
inpatient_discharges = COUNT(*)
case_mix_index       = AVG(e.drg_weight)
total_drg_weight     = SUM(e.drg_weight)
```

over encounters where `encounter_type = 'inpatient'`, `drg_weight IS NOT NULL`, and the discharge date
falls in `[window_start, window_end]`, optionally by service line.

- **CMI is the simple average of the MS-DRG relative weight** across inpatient discharges. A higher
  CMI means a sicker, more resource-intensive mix. `total_drg_weight` (the sum) is the casemix-weighted
  volume — the base for casemix-adjusting other metrics.
- **It is computed over *discharges*** (windowed on `discharge_ts`, same cohort as ALOS), and **only
  where `drg_weight` is present** — a DRG is assigned to inpatient stays, so encounters missing a
  weight are excluded rather than counted as zero (which would deflate CMI).

A reported CMI without "average MS-DRG relative weight over inpatient discharges, **fiscal-year** of
weights stated, for period X" is unfooted — the fiscal year matters (next point).

## ⚠️ CMI needs current-fiscal-year weights

DRG relative weights **re-base every CMS fiscal year**. A meaningful CMI requires the weight set that
matches the period:
- The surface uses `e.drg_weight` **stamped on the encounter** — ideally the weight in effect at
  discharge. If the encounter weight is stale or absent, join the `drg_ref` seed
  (`terminology.ms_drg`) to source `weight` by `drg_code` — but the bundled seed is a **small slice**;
  hydrate the full current-FY CMS MS-DRG table and **pin the fiscal year** before benchmarking
  (`notes/terminology-join-pattern.md`).
- Comparing CMI across years that use different weight bases is apples-to-oranges unless re-based to a
  common year. Say which FY's weights produced the number.

## Rejected / alternative definitions (name which you mean)

- **MS-DRG vs. APR-DRG weights.** The governed CMI uses **MS-DRG** (CMS/Medicare) relative weights —
  the standard for the Medicare CMI. **APR-DRG** (3M, all-payer, severity-adjusted) produces a
  different CMI used for all-payer/pediatric casemix. They are not interchangeable; name which grouper.
- **All-payer vs. Medicare-only CMI.** "The CMI" hospitals quote to CMS is **Medicare** inpatient
  only. The governed surface computes CMI over **all** inpatient discharges with a weight (all-payer).
  Scope to Medicare (`charge.payer_type`/encounter payer, on re-point) for the Medicare CMI — a
  different, usually higher number.
- **Transfer-adjusted CMI.** CMS adjusts some transfer cases; the governed CMI is unadjusted. Flag if
  a transfer-adjusted figure is needed.
- **Weighted by what.** CMI is the **unweighted average** of case weights (each discharge counts
  once). Don't weight by LOS or charges — that's a different statistic.

## On re-point
Confirm `drg_code`/`drg_weight` are populated on inpatient encounters and which **grouper and fiscal
year** produced them; decide whether to trust the encounter-stamped weight or re-derive from a
hydrated current-FY DRG table; confirm the Medicare-vs-all-payer scope the customer reports; and
confirm `department.service_line` for the service-line cut. Dry-run before benchmarking against
published CMI.

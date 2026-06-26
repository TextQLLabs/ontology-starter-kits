# Enrollment — vs target, screen-fail, velocity

**Status:** Adopted · **Surfaces:** `enrollment_vs_target.tql`, `screen_fail_rate.tql`, `enrollment_rate.tql`

The three recruitment views — the metrics that drive trial timelines.

- **Enrolled vs target** — enrolled / `planned_enrollment`. "Enrolled" = randomized / first-dose
  (`enrollment_date IS NOT NULL`), **not** screened. Screened-but-not-enrolled subjects are screen
  failures, counted separately.
- **Screen-fail rate** — screen failures / screened. High rates → eligibility criteria too tight or
  site pre-screening weak. Denominator is everyone with a `screen_date`.
- **Enrollment velocity** — enrolled per **activated** site per month since first-subject-in. The
  forecasting metric: months-to-target = (target − enrolled) / (sites × velocity). Use **activated**
  sites (a selected-but-not-activated site enrolls nobody) and months since FSI, not calendar months.

## Watch-outs
- **Enrolled ≠ screened ≠ randomized** — name which (`notes/glossary.md`). The funnel is
  screened → enrolled/randomized → completed.
- **Velocity is non-linear** — early months are slow (sites ramping). A blended since-FSI rate
  understates steady-state; segment by enrollment phase when forecasting.
- Arm-agnostic — enrollment counts never split by `arm` in a blinded trial
  (`notes/governance-blinding-pii.md`).

# Complaints — complaint rate & closure time (governed, regulated)

**Status:** Adopted · **Surfaces:** `complaint_rate.tql`, `complaint_closure_days.tql` ·
**Regulated — read `notes/governance-quality.md`**

The headline post-market quality signals: how many complaints the installed base is generating
(normalized to a rate) and how fast complaint handling closes them. Both read the **complaint** grain
(`notes/grain.md`). Complaints are FDA-regulated records — the counts and the handling timeline are
auditable under 21 CFR 820.198 (complaint handling) and 21 CFR 803 (MDR). See
`notes/governance-quality.md` for the reportability and audit rules; MDR share and serious-event rate
have their own note (`mdr_rate.tql` / `serious_event_rate.tql`, documented in
`notes/governance-quality.md`).

## Complaint rate = complaints received in the window ÷ active installed base, per 1,000 devices

- **Numerator = `COUNT(*)` of `complaint` where `received_date BETWEEN window_start AND window_end`.**
- **Denominator = the active installed base as of the reporting date** — `COUNT(*)` of `device` where
  `status = 'active'` and `install_date <= ${analysis_end_date}` — identical to `installed_base.tql`
  (`notes/installed-base.md`).
- `complaint_rate.tql` returns `complaints`, `active_devices`, and
  `complaints_per_1k_devices = complaints * 1000 / active_devices`. Normalizing raw counts by the
  installed base is what makes the rate comparable across families and over time — a growing fleet
  generates more raw complaints without the *rate* rising.

A reported complaint rate without "complaints received in period X per 1,000 active devices as of
`${analysis_end_date}`" stated is unfooted — name the window, the as-of base, and the per-1k basis.

## Closure time = of complaints received in the window, how many remain open and avg days to close the closed ones

- **Source = `complaint`, same windowed cohort.** `complaint_closure_days.tql` returns
  `complaints = COUNT(*)`, `open_complaints = SUM(closed_date IS NULL)`, and
  `avg_closure_days = AVG(DATEDIFF(closed_date, received_date))` over the closed ones.
- **Average closure is over *closed* complaints only.** An open complaint has no closure duration yet;
  including it would understate cycle time. Report `open_complaints` alongside so the open backlog is
  visible — a low average that hides a large open tail is misleading.

## The received-date window vs. the event date (the trap that bites)

- **The governed window is `received_date` — the complaint intake date**, not the date the underlying
  device event occurred. A complaint received in the window may concern a device event from months
  earlier; the cohort is *complaints the quality system took in during the period*, which is the
  standard post-market surveillance view and the basis for 21 CFR 820.198 handling timeliness.
- **`received_date` also starts the regulatory clock.** MDR reportability timing
  (`notes/governance-quality.md`) runs from when the manufacturer *became aware* (intake), so
  `received_date` is the audit-relevant date — not the event date and not the close date.
- If a question is about *when devices failed* (reliability by manufacture/install cohort), that needs
  an event date the reference model does not carry as the window driver — flag it; don't silently
  answer an event-date question with a received-date window.

## Rejected / alternative definitions (name which you mean)

- **Per-1k-device vs. per-1k-sold vs. raw counts.** The governed rate normalizes by the *active
  installed base*. Per units *sold* (cumulative shipments) or raw counts are different denominators —
  the installed base is the right "exposed population" for post-market rates. Name which.
- **Received-date vs. event-date vs. closed-date window.** The default is `received_date`. Event-date
  cohorting answers reliability questions; closed-date cohorting answers throughput-of-the-handling-
  team questions. Different cohorts — say which.
- **Mean vs. median closure.** The surface reports the **mean** (`AVG`). Closure time is right-skewed
  (a few long investigations pull the mean up); offer median as a comparison when "typical" is asked.
- **All complaints vs. by type.** `complaint_type` (joins `complaint_type_ref` — malfunction / injury /
  use_error, `notes/terminology-join-pattern.md`) lets you cut the rate by grouping. The headline is
  all complaints; name the grouping when you slice.

## On re-point
Confirm `complaint` is 1 row / complaint, that `received_date` is the intake date and `closed_date` is
NULL while open (not a default date), the `complaint_type` / `is_mdr` / `is_serious` domains, and that
the installed-base denominator matches `installed_base.tql`. Complaint records are regulated — apply
`notes/governance-quality.md` (audit trail, account confidentiality, small-cell). Dry-run before
trusting against the quality system's own complaint metrics.

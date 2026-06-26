# Ambulatory access (no-show & cancellation) — the governed definition

**Status:** Adopted · **Surface:** `appointment_no_show_rate.tql`

The clinic access / utilization signal: how often scheduled appointments don't convert to a visit.
Reads the **appointment** grain (1 row / scheduled appointment — `notes/grain.md`). Appointments are a
*scheduling* grain, distinct from the encounter spine; a no-show is a slot that produced no visit.

## No-show & cancellation rates = each status over scheduled appointments in the window

```
scheduled_appointments = COUNT(*)
no_shows               = COUNT(status = 'no_show')
no_show_rate           = no_shows / scheduled_appointments
cancellation_rate      = COUNT(status = 'cancelled') / scheduled_appointments
```

over appointments whose `scheduled_ts` falls in `[window_start, window_end]`, optionally by
`department_id`.

- **Denominator = all scheduled appointments in the window** (every row, regardless of outcome). The
  status domain is `arrived` | `no_show` | `cancelled` | `bumped`.
- **No-show = `status = 'no_show'`** — the patient neither attended nor cancelled. **Cancellation =
  `status = 'cancelled'`** — the patient (or clinic) cancelled ahead of the slot. They are reported as
  separate rates because they're different behaviors with different operational responses
  (overbooking vs. waitlist backfill).
- **Bump = `status = 'bumped'`** — a clinic-initiated cancellation (provider out, etc.); it's a
  supply-side event, not patient access. Not in the no-show or cancellation numerator.

A reported no-show rate without "no-shows / scheduled appointments, scheduled-date windowed, for
period X, which department" stated is unfooted.

## Rejected / alternative definitions (name which you mean)

- **No-show vs. cancellation vs. bump.** Three distinct statuses, three different stories. Folding
  cancellations or bumps into the no-show rate inflates it and blurs the cause. The surface keeps
  no-show and cancellation separate and leaves bump out of both — name which you mean.
- **Denominator: all scheduled vs. completed-or-no-show.** The governed denominator is **all
  scheduled** appointments. An alternative restricts the denominator to *kept-or-no-show* (excluding
  cancellations), which raises the no-show rate. Some clinics report "no-show of arrived-eligible."
  Name the denominator.
- **Advance vs. same-day cancellation.** A cancellation a week out (backfillable) differs from a
  same-day cancellation (effectively a lost slot, like a no-show). The governed rate doesn't split by
  lead time — the model carries `scheduled_ts` but no cancellation timestamp. Flag if same-day
  cancellation is wanted; it needs a cancellation-event time the model doesn't carry.
- **Slot-level vs. visit-level vs. patient-level.** This is per **scheduled appointment** (slot). A
  patient-level no-show *propensity* (share of a patient's appointments missed) is a different cut on
  the same data — `GROUP BY patient_id` (suppress small cells, `notes/governance-phi.md`).
- **Access vs. third-next-available.** "Access" sometimes means appointment *availability* (third-
  next-available appointment lead time), a supply metric. This surface is the *show/no-show*
  utilization signal, not availability — don't conflate.

## On re-point
Confirm the `status` domain and exactly which values mean no-show vs. patient-cancel vs. clinic-bump
(EHRs vary widely); confirm `scheduled_ts` is the slot time and is the right window key (vs. the date
the appointment was booked); decide whether the denominator should exclude clinic bumps; and confirm
`department_id` for the clinic/service-line cut (`notes/service-line.md`). Dry-run before benchmarking.

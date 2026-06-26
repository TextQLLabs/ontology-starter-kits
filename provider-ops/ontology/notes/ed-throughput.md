# ED throughput — the governed definition

**Status:** Adopted · **Surface:** `ed_throughput.tql`

The emergency-department flow signal: ED volume, average ED length of stay (in **hours**), and the
left-without-being-seen (LWBS) rate. Reads the **encounter** grain filtered to `encounter_type =
'ed'` (`notes/grain.md`). The defining trap is that ED LOS is **sub-day** and must come from
timestamps, not `los_days`.

## The governed definition

Over ED encounters whose **arrival** (`admit_ts`) falls in the window:

```
ed_encounters    = COUNT(*)
avg_ed_los_hours = AVG( (discharge_ts − admit_ts) in seconds / 3600 )
lwbs             = COUNT(disposition = 'lwbs')
lwbs_rate        = lwbs / ed_encounters
```

- **ED LOS is a timestamp difference in hours**, not `los_days`. An ED visit lasts hours; `los_days`
  is a whole-day inpatient measure and is null/zero/meaningless for ED. The surface computes
  `(unix_timestamp(discharge_ts) − unix_timestamp(admit_ts)) / 3600.0`. Using `los_days` here
  silently reports zeros (`notes/los-definition.md`, `notes/grain.md`).
- **The window is keyed on arrival (`admit_ts`)** — the cohort of patients who *arrived* in the
  period, the standard ED-volume framing. (For inpatient throughput the window is on discharge; ED is
  on arrival — different by design, name which.)
- **LWBS = `discharge_disposition = 'lwbs'`** — patients who left before being seen, the headline
  access / left-without-care signal.

A reported ED LOS without "timestamp-derived hours, arrival-windowed, for period X" stated is
unfooted.

## ⚠️ Dialect note — the timestamp difference is engine-specific

`unix_timestamp(...)` is **Spark/Databricks**. On other engines the surface must change:
- **Redshift:** `DATEDIFF(second, admit_ts, discharge_ts) / 3600.0`
- **BigQuery:** `TIMESTAMP_DIFF(discharge_ts, admit_ts, SECOND) / 3600.0`

This is the one engine-specific spot in the surface — flag it in the dry-run when re-pointing
(`validation/validate_tql.py` renders the surface; confirm the function resolves on the target).

## Rejected / alternative definitions (name which you mean)

- **Overall ED LOS vs. CMS ED-1/ED-2 median measures.** The governed `avg_ed_los_hours` is the
  **mean** over all ED encounters. CMS publicly reports ED throughput as **medians** split by
  *admitted* (ED-1: arrival → ED departure for admitted patients) vs. *discharged* (ED-2: arrival →
  departure for treat-and-release) cohorts, and uses intermediate timestamps (decision-to-admit, bed
  request). The reference model carries only arrival/departure, so it computes a single blended mean —
  flag that it is not the CMS split-cohort median if benchmarking against CMS.
- **Door-to-doc, door-to-disposition, boarding time.** Finer ED intervals (triage, provider contact,
  admit decision, boarding waiting for an inpatient bed) need intermediate timestamps the model does
  not carry. ED LOS here is the coarse arrival→departure span only — name the interval if asked.
- **LWBS vs. LBTC / eloped / AMA.** The governed LWBS counts `disposition = 'lwbs'` only. Some systems
  separately track LBTC (left before treatment complete), eloped, and AMA — different leave reasons.
  Don't fold them into LWBS without saying so.
- **Mean vs. median LOS.** ED LOS is right-skewed (boarding outliers); a median or 90th percentile is
  often more honest. Offer it; don't redefine the governed mean silently.

## On re-point
Confirm `admit_ts` and `discharge_ts` are populated for ED encounters (open visits → NULL discharge,
excluded from LOS); confirm the disposition domain includes `lwbs` and how leave-without-care is
coded; pick the correct timestamp-diff dialect above; and confirm whether ED-then-admitted encounters
appear as one ED encounter or split into ED + inpatient (changes both volume and LOS).

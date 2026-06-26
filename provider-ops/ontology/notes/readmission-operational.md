# Readmission (OPERATIONAL) — the governed definition

**Status:** Adopted · **Surface:** `readmission_rate.tql`

> **⚠️ READ THIS FIRST.** This is the **operational, all-cause, 30-day** readmission measure — a fast
> internal flow/quality signal. It is **NOT** the CMS / Hospital Readmissions Reduction Program (HRRP)
> measure used for public reporting and penalties. The CMS measure is **risk-adjusted**, **condition-
> specific** (AMI, HF, pneumonia, COPD, CABG, THA/TKA), **excludes planned readmissions**, uses a
> defined index/eligibility population, and is computed by CMS-specified methodology. Do not present
> this operational number as the CMS/HRRP rate. The risk-adjusted measure belongs in the
> **healthcare-payer sibling starter** — point there for the CMS-aligned, risk-adjusted, planned-
> excluded measure.

## Operational readmission = inpatient readmit within 30 days of an index inpatient discharge

Reads the **encounter** grain alone (`notes/grain.md`):

```
WITH idx     = inpatient discharges in the window, disposition <> 'expired'   -- the index cohort
     readmit = index encounters with ANOTHER inpatient admission for the SAME patient,
               admit_ts > index discharge_ts AND admit date <= discharge date + `days` (default 30)
SELECT index_discharges, readmissions, readmission_rate = readmissions / index_discharges
```

- **Index = inpatient discharges in the window, excluding in-hospital deaths.** A patient who died
  (`discharge_disposition = 'expired'`) cannot be readmitted, so deaths are excluded from the index
  denominator (the `excludes_death` / `alive_at_disch` predicate).
- **Readmission = a *later* inpatient admission for the *same patient* within `days`.** Matched on
  `patient_id`, with `admit_ts` strictly after the index `discharge_ts` and within the window (default
  30 days). Counted **distinct per index encounter** (one index counts once even if readmitted twice).
- **All-cause.** Any inpatient admission counts — no diagnosis relationship to the index stay is
  required. That is the point of the *operational* measure: a quick, transparent, all-cause signal.

A reported readmission rate without "operational all-cause 30-day, index = inpatient discharges
excluding deaths, for period X — not the CMS risk-adjusted measure" stated is unfooted.

## ⚠️ Dialect note — the date arithmetic is engine-specific

`date_add(date, n)` is **Spark/Databricks**. On other engines:
- **Redshift:** `DATEADD(day, ${days}, CAST(i.discharge_ts AS DATE))`
- **BigQuery:** `DATE_ADD(CAST(i.discharge_ts AS DATE), INTERVAL ${days} DAY)`

Flag in the dry-run when re-pointing.

## Why this is NOT the CMS measure (the rejected alternative, and it's the important one)

| Dimension | This operational measure | CMS / HRRP measure (payer sibling) |
|---|---|---|
| Adjustment | **None** (raw rate) | **Risk-adjusted** (comorbidities, demographics) |
| Scope | **All-cause**, any inpatient readmit | Condition-specific cohorts (AMI/HF/PN/COPD/CABG/THA-TKA) |
| Planned readmits | **Included** | **Excluded** (CMS planned-readmission algorithm) |
| Index population | Inpatient discharges, deaths excluded | CMS eligibility rules (age, enrollment, transfers, AMA) |
| Use | Internal ops/flow signal, near-real-time | Public reporting, payment penalties |

Using this number where the CMS number is expected materially misstates performance (the raw
all-cause rate is typically **higher** than the risk-adjusted, planned-excluded CMS rate). Always name
which.

## Other alternatives to name

- **30 vs. 7 vs. 90 days.** The `days` param defaults to 30; 7-day (early) and 90-day windows answer
  different questions. State the window.
- **Same-facility vs. system-wide vs. any-hospital readmit.** This matches on `patient_id` across the
  encounter table — so it captures readmissions to **any facility in the data**, but **not** to
  hospitals outside the system (which the data can't see, and CMS captures via claims). Cross-site
  capture also depends on a single patient identity (EMPI — `notes/identity-resolution.md`).
- **Counting readmissions vs. readmitted index stays.** The surface counts **index encounters that had
  a readmission** (distinct), not total readmission events. Don't double-count.

## On re-point
Confirm `encounter_type`, `discharge_ts`/`admit_ts`, and `discharge_disposition` populate reliably;
confirm patient identity is stable across encounters/facilities (EMPI); pick the correct date-add
dialect; and **set expectations explicitly** that this is the operational, not the CMS, measure.

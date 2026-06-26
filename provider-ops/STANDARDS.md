# Standards this ontology stands on

Aligned to the established health-system / acute-care operations data and reporting standards so it's
credible to a hospital's decision-support, revenue-integrity, and quality teams and portable across
EHR / clinical books of record. The entity spine (patient → encounter → department → facility, plus
bed census, OR case, appointment, charge) is a least-common-denominator you can map Epic, Oracle
Health/Cerner, or MEDITECH onto.

## Data & reporting standards
- **CMS MS-DRG** (Medicare Severity Diagnosis-Related Groups) — the inpatient classification and
  **relative weight** that drive the Case Mix Index. `encounter.drg_code` / `drg_weight` and
  `reference/terminology/ms_drg.csv` trace here (`notes/case-mix-index.md`). The weights re-base each
  **federal fiscal year** (Oct–Sep) — pin the FY when benchmarking CMI.
- **UB-04 / NUBC discharge status (FL17)** — the National Uniform Billing Committee patient
  discharge-status codes. The `discharge_disposition` enum (home / SNF / rehab / transfer / AMA /
  expired / LWBS …) and `reference/terminology/discharge_disposition.csv` map to NUBC groupings; the
  `expired` exclusion in `readmission_rate` and the `lwbs` flag in `ed_throughput` follow this
  vocabulary (`notes/readmission-operational.md`, `notes/ed-throughput.md`).
- **HL7 FHIR `Encounter`** — the interoperability resource for a visit/stay. The encounter spine
  (`encounter_type`, `admit_ts`/`discharge_ts` = `Encounter.period`, `discharge_disposition` =
  `Encounter.hospitalization.dischargeDisposition`, class = inpatient/emergency/ambulatory) is a
  FHIR-mappable shape, so the model lines up with an EHR's FHIR API or a FHIR-to-warehouse extract.
- **AHA Annual Survey bed definitions** — the American Hospital Association's **staffed/available
  beds** convention. `facility.staffed_beds` and the `bed_census.available_beds` denominator follow
  the AHA staffed-bed basis; occupancy is **occupied bed-days / available bed-days** from the midnight
  census (`notes/capacity-definition.md`), the standard inpatient capacity convention.
- **Vizient / CMS quality-measure conventions** — the operational metric definitions: ALOS, CMI,
  bed occupancy, ED throughput, OR prime-time utilization, 30-day readmission, and clean-claim /
  denial rate follow Vizient (academic-medical-center benchmarking) and CMS measure conventions. The
  readmission surface here is the **operational** all-cause 30-day rate, explicitly **not** the CMS
  risk-adjusted, condition-specific measure (HRRP) — that lives in the healthcare-payer sibling
  (`notes/readmission-operational.md`).

## Why this matters
Operations, decision-support, patient-access, and revenue-integrity teams think in **ratios and
classifications** (ALOS, CMI, occupancy, ED LOS / LWBS, OR utilization, readmission, denial rate,
no-show rate), not raw encounters or charge rows. Anchoring to these standards lets us say "this CMI
uses CMS MS-DRG FY2024 weights," "occupancy is on AHA staffed beds," or "disposition follows NUBC
FL17" and reuse public classification.

## ANSI / Spark portability
The surfaces are authored in ANSI-/Spark-portable SQL so they run across Snowflake, Redshift,
Databricks, and BigQuery. Date literals use the portable `DATE '…'` form. **Two** dialect-sensitive
idioms are isolated and flagged in-line in the `.tql`, and were the ones exercised in the
synthetic validation:
- **Sub-day timestamp difference** (`ed_throughput`, ED LOS in hours): `unix_timestamp(...)` is
  Spark/Databricks. On Redshift use `DATEDIFF(second, admit_ts, discharge_ts)/3600.0`; on BigQuery
  `TIMESTAMP_DIFF(discharge_ts, admit_ts, SECOND)/3600.0`; on Snowflake
  `DATEDIFF(second, admit_ts, discharge_ts)/3600.0`.
- **Date offset** (`readmission_rate`, the 30-day lookahead): `date_add(date, n)` is Spark/Databricks.
  On Redshift use `DATEADD(day, ${days}, …)`; on BigQuery `DATE_ADD(d, INTERVAL ${days} DAY)`; on
  Snowflake `DATEADD(day, ${days}, …)`.
Re-pointing is a `schema.tql` edit; dialect tuning, if any, is confined to those two functions and
the `DATE_TRUNC`/`EXTRACT` in `dimensions/time.tql`.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Healthcare-Payer, Real Estate, Insurance, Banking & Payments, and Wealth
& Asset Management starters. Same three structural patterns recur:
1. **A code is a tuple** (original + normalized + system + version) — applied to MS-DRG (FY-versioned
   weights) and NUBC disposition classification.
2. **Identity is resolved, not assumed** (patient master / MRN) — multi-encounter and multi-facility
   patients are resolved, not counted raw (readmission and distinct-patient counts depend on it).
3. **Classification is externalized** (MS-DRG / disposition / service-line seeds, not hard-coded) —
   `notes/terminology-join-pattern.md` (federated, zero warehouse writes).
The encounter → charge → revenue-cycle spine is a close cousin of the contract → transaction →
financials spine in the FinServ siblings; the provider (delivery) side here is the sibling of the
payer (claims) side.

## Sources & citations
Full provenance — every standard above with a stable URL and access date — is in **`SOURCES.md`**.
Cite from there, not from memory.

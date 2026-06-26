# Deep Dive — everything in this ontology, and how it works

A technical tour for someone who wants to *really* understand the build: the architecture, every
layer, the classification engine, the `.tql` format, governance, and the acronyms. If
`GETTING_STARTED.md` is "how do I use it," this is "what is it, exactly, and why."

## 1. The core idea
An **ontology** here is a version-controlled description of how a health system thinks about its
operational data, as plain files (Markdown + `.tql`) in git. Three jobs:
1. **Name the business objects** — Patient, Provider, Facility, Department, Encounter, Bed Census, OR
   Case, Appointment, Charge (spine).
2. **Define the metrics** — what "length of stay," "case mix index," "bed occupancy," or "denial
   rate" precisely means, as one governed definition, so the same question always returns the same
   number.
3. **Encode the rules** — inpatient LOS (calendar days) vs ED LOS (hours), midnight-census bed-days,
   operational vs risk-adjusted readmission, MS-DRG fiscal-year weights, who may see patient-level
   detail.

When connected, Ana reads it as ground truth: a question opens the governed surface, renders it to
warehouse SQL, runs read-only, and shows the SQL. Deterministic generation from reviewed definitions.

## 2. Repository map
```
README.md / GETTING_STARTED.md / MIGRATION.md / DEEP_DIVE.md   orientation
STANDARDS.md   alignment to CMS MS-DRG / NUBC UB-04 / HL7 FHIR Encounter / AHA beds / Vizient-CMS + siblings
SOURCES.md     citation index (URL, access date)
LICENSING.md   public (ships) vs licensed (structural-only: CPT/SNOMED/proprietary groupers)
NAVIGATION.md  routing table — Ana reads FIRST to map intent → files
ana.md         context routing: org / persona / personal (incl. patient-detail entitlements)
config/org_context.md   agent instructions, CONFIG, governance
ontology/
  schema.tql   ⭐ THE physical mapping layer — the ONLY file naming real tables; surfaces use ${name}
  relations/   patient, provider, facility, department, encounter, bed_census, or_case, appointment, charge
  dimensions/  encounter (type/disposition/service-line/DRG), geography, time
  filters/     compare (generic) + encounter
  queries/     9 governed surfaces (the metrics)
  notes/       LOS basis, capacity, ED throughput, OR utilization, case mix index, operational
               readmission, denial, access, governance-phi, glossary
reference/terminology/   public seeds (MS-DRG, NUBC disposition, service line) + loader
databases/encounter_core/  the REFERENCE model's docs — copy the shape for yours
validation/    validate_tql.py · dry-run-prompt · golden-queries · schema-mapping
```

## 3. The six layers
- **Layer 1 — Entity spine.** Generic acute-care operations model; keys `patient_id` /
  `encounter_id` / `provider_id` / `facility_id` / `department_id`. The **encounter** is the central
  grain; `bed_census` is per facility/day, `or_case` per surgical case, `appointment` per slot,
  `charge` per rev-cycle line. The grain distinction (encounter vs census-day vs case vs charge) is
  load-bearing — fan-out between them double-counts (`notes/los-definition.md`,
  `notes/capacity-definition.md`).
- **Layer 2 — Metrics.** Nine governed surfaces. The headline ones are `length_of_stay`,
  `bed_occupancy`, and `case_mix_index` — calendar-day ALOS on discharged encounters, occupied
  bed-days over available from the midnight census, and the MS-DRG relative-weight average
  (`notes/los-definition.md`, `notes/capacity-definition.md`, `notes/case-mix-index.md`).
- **Layer 3 — Classification.** Encounter → service line (via `department.service_line`), MS-DRG →
  MDC / weight, NUBC disposition → grouping over public seeds; licensed CPT/SNOMED/proprietary
  groupers structural-only (`LICENSING.md`). Federated join, zero warehouse writes.
- **Layer 4 — Governance.** PHI identifier inventory (`patient_id`/`mrn` join-key-only, `birth_date`
  → age-band only, `zip3` de-identified), small-cell suppression, **HIPAA** minimum-necessary; never
  output patient identifiers (`notes/governance-phi.md`, `config/org_context.md`).
- **Layer 5 — Decision records.** The "why" + the traps (inpatient vs ED LOS, midnight-census
  bed-days, OR block denominator grain, operational vs CMS risk-adjusted readmission, MS-DRG
  fiscal-year re-basing, denial dollar-weight vs line-count).
- **Layer 6 — Validation.** `validate_tql.py` renders every surface and checks columns vs
  `information_schema` + a compile test; golden queries pin values (validated live against a synthetic
  `encounter_core` warehouse, 2026-06-24).

## 4. The `.tql` format
Each surface is a `params { … }` block, a `let` block (reusable SQL fragments + `if` switches for the
optional `service_line` / `facility_id` / `payer_type` / `department_id` filters), and an
`in sql'' … ''` body that renders to native warehouse SQL. Table backings are `${logical}` names
resolved through `schema.tql` — re-pointing is one file. Ratio surfaces keep distinct grains
(encounters vs census-days vs OR cases vs charges) on their own tables to avoid grain fan-out;
`readmission_rate` uses two CTEs (index + readmit self-join) and `length_of_stay` /
`case_mix_index` / `discharge_volume` share the same discharged-inpatient predicate so their
discharge counts agree by construction.

## 5. Why "just files"
Diff-able, reviewable, portable. Changes go through PRs like code. ANSI-/Spark-portable SQL runs
across Snowflake, Redshift, Databricks, and BigQuery (`STANDARDS.md`); the only two dialect-sensitive
idioms — `unix_timestamp(...)` (ED LOS) and `date_add(...)` (readmission) — are isolated and flagged
in-line. Same framework as the Healthcare-Payer, Real Estate, Insurance, Banking & Payments, and
Wealth & Asset Management siblings — different spine, identical discipline. The encounter → charge →
revenue-cycle spine is a close cousin of the contract → transaction → financials spine in the
FinServ starters, and the provider (delivery) companion to the payer (claims) sibling.

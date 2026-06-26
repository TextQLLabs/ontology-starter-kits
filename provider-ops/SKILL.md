---
name: provider-ops-ontology-starter
description: Prebuilt, governed provider / health-system operations ontology to adapt instead of building from scratch — entity spine (patients, providers, facilities, departments, encounters, bed census, OR cases, appointments, charges), MS-DRG + NUBC-disposition + service-line classification, and governed metric surfaces (length of stay, bed occupancy, ED throughput, OR utilization, case mix index, 30-day readmission, discharge volume, denial rate, appointment no-show rate). Use when a hospital, health system, or academic medical center wants a ready-to-run ontology for acute-care operations data (ADT / scheduling / OR / revenue cycle) in TextQL/Ana. Provider (delivery) side — NOT payer claims (that is the healthcare-payer sibling).
---

# Provider / Health-System Operations Ontology Starter

When a provider customer needs a TextQL ontology, **start here instead of a blank page.** A governed
ontology you connect, point at the health system's book of record (Epic Clarity/Caboodle, Oracle
Health/Cerner, MEDITECH + the ADT/scheduling/OR/rev-cycle warehouse), and adapt — entity spine,
governed metrics, classification, governance, all already built. Sibling of the Healthcare-Payer,
Real Estate, Insurance, Banking & Payments, and Wealth & Asset Management starters (same framework,
different spine).

## When to use this
- The customer is a **hospital, health system, integrated delivery network, or academic medical
  center** with encounter + capacity + scheduling + revenue-cycle data — the **provider (delivery)**
  side, not payer claims.
- They want governed operational metrics fast (ALOS, bed occupancy, ED throughput / LWBS, OR
  utilization, case mix index, 30-day readmission, discharge volume, denial rate, no-show rate).
- They want encounters/departments grouped into meaningful concepts (service line, MS-DRG / MDC,
  NUBC disposition) without building crosswalks by hand.

Acute-care-focused; the same spine covers inpatient, ED, observation, and ambulatory access (see
`notes/glossary.md`). The **payer / claims** side (risk-adjusted HRRP, medical-loss ratio, FWA) is
the separate healthcare-payer sibling.

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the health system's warehouse** (Clarity/Caboodle/Cerner/MEDITECH + ADT/OR/rev-cycle;
   read-only).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql` (the only file with physical names), run `validation/validate_tql.py`
   until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `ontology/schema.tql`, `ontology/relations/` (patient, provider, facility,
  department, encounter, bed_census, or_case, appointment, charge; keys patient_id / encounter_id /
  provider_id / facility_id / department_id).
- **Metrics** — `ontology/queries/*.tql` (9 governed surfaces, statically validated, validated live
  against a synthetic `encounter_core` warehouse).
- **Classification** — `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` (MS-DRG →
  description/MDC/weight, NUBC disposition → grouping, specialty/department → service line; licensed
  CPT/SNOMED/proprietary groupers structural only).
- **Governance** — PHI identifier inventory + **HIPAA** minimum-necessary / small-cell suppression
  (`notes/governance-phi.md`, `config/org_context.md`); never output patient identifiers.
- **Decision records** — `ontology/notes/` (LOS basis, capacity, ED throughput, OR utilization, case
  mix index, operational readmission, denial, access, glossary).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures, schema-mapping).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, resolve the encounter spine and service-line mapping,
  re-base the OR block denominator and bed-census grain, run the validator, tune governance
  (`min_cell_size`, PHI inventory, HIPAA), localize the glossary, pin goldens. Swap the two
  dialect idioms (`unix_timestamp`, `date_add`) per `STANDARDS.md`.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Healthcare-Payer**, **Real Estate**, **Insurance**, **Banking & Payments**, and **Wealth &
  Asset Management** starters — same framework, different spine. The provider (delivery) side here is
  the companion of the payer (claims) side.

---
name: clinical-trials-ontology-starter
description: Prebuilt, governed clinical-trial operations ontology to adapt instead of building from scratch — entity spine (studies, sites, subjects, visits, adverse events, deviations, EDC queries), CDISC/CTCAE/MedDRA classification, and governed metric surfaces (enrollment vs target, screen-fail rate, enrollment velocity, site activation, AE/SAE rate, discontinuation, protocol-deviation rate, query aging). Blinding-aware. Use when a pharma sponsor or CRO clinical-operations / data-management team wants a ready-to-run ontology for CTMS/EDC data in TextQL/Ana.
---

# Clinical Trials Ontology Starter

When a clinical-operations / data-management team needs a TextQL ontology, **start here instead of a
blank page.** A governed ontology you connect, point at the CTMS/EDC warehouse, and adapt — entity
spine, governed metrics, classification, governance (incl. blinding), all already built. A **Life
Sciences** sibling of the Biopharma Commercial, Healthcare, and other starters.

## When to use this
- The customer is a **pharma sponsor or CRO** with CTMS / EDC / clinical-warehouse data.
- They want governed clinical-ops metrics fast (enrollment, site activation, AE/SAE, deviations,
  query aging).
- They want AEs/subjects grouped into meaningful concepts (MedDRA SOC, CTCAE grade, phase, status)
  without building crosswalks by hand.

**Scope:** clinical-trial operations + data management (CDISC/SDTM-aligned). **Not** efficacy/ADaM
biostatistics, regulated pharmacovigilance/submission, or genomics (separate siblings).

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the CTMS/EDC warehouse** (read-only — 21 CFR Part 11; nothing is written to the EDC).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql`, run `validation/validate_tql.py` until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `schema.tql`, `relations/` (study, site, subject, visit, adverse_event,
  deviation, query; keys study_id/site_id/subject_id).
- **Metrics** — `queries/*.tql` (9 governed surfaces, statically validated).
- **Classification** — `dimensions/`, `filters/`, `reference/terminology/` (phase, CTCAE grade,
  subject status; MedDRA SOC structural-only).
- **Governance** — `notes/governance-blinding-pii.md`, `config/org_context.md` (**blinding**,
  patient PII, suppression, safety-reporting boundary, GCP/21 CFR Part 11).
- **Decision records** — `notes/` (enrollment, safety, data management, grain, identity, coding).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, confirm USUBJID/subject identity + the MedDRA version,
  run the validator, set blinding entitlements + `min_cell_size`, localize the glossary, pin goldens.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Biopharma Commercial**, **Healthcare**, and other Life-Sciences / FinServ starters — same
  framework, different spine.

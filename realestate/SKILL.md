---
name: realestate-ontology-starter
description: Prebuilt, governed real-estate / property-management ontology to adapt instead of building from scratch — entity spine (properties, units, leases, tenants, lease ledger, property P&L, work orders, owners), property-type + charge-type + CBSA classification, and governed metric surfaces (occupancy, rent roll, collections, delinquency, NOI, operating-expense ratio, lease expirations, renewal/retention, work-order resolution). Use when an owner-operator, REIT, real-estate fund, or property manager wants a ready-to-run ontology for property/lease/financial data in TextQL/Ana.
---

# Real Estate / Property-Management Ontology Starter

When a real-estate customer needs a TextQL ontology, **start here instead of a blank page.** A
governed ontology you connect, point at the owner's book of record (Yardi/MRI/RealPage/Entrata), and
adapt — entity spine, governed metrics, classification, governance, all already built. Sibling of
the Healthcare, Insurance, Banking & Payments, and Wealth & Asset Management starters (same
framework, different spine).

## When to use this
- The customer is an **owner-operator, REIT, real-estate fund, property manager, or asset manager**
  with property + lease + financial data.
- They want governed metrics fast (occupancy, rent roll, NOI, collections, delinquency, renewal,
  rollover exposure, maintenance resolution).
- They want properties/units/leases grouped into meaningful concepts (sector, recoverable-charge
  grouping, CBSA market) without building crosswalks by hand.

Commercial- and residential-capable; the same spine covers multifamily, office, retail, and
industrial (see `notes/glossary.md`). Construction-project and transportation/logistics are separate
future siblings.

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the owner's warehouse** (property-management / accounting; read-only).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql` (the only file with physical names), run `validation/validate_tql.py`
   until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `ontology/schema.tql`, `ontology/relations/` (property, unit, lease, tenant,
  ledger, property_financial, work_order, owner; keys property_id/unit_id/lease_id/tenant_id).
- **Metrics** — `ontology/queries/*.tql` (9 governed surfaces, statically validated).
- **Classification** — `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/`
  (property-type → sector, charge-type → recoverable, CBSA market; licensed CoStar/RealPage market
  rents structural only).
- **Governance** — `ontology/notes/governance-pii-fairhousing.md`, `config/org_context.md` (tenant
  PII, suppression, **Fair Housing Act**, owner/fund segregation).
- **Decision records** — `ontology/notes/` (occupancy/rent basis, NOI definition, collections, grain,
  leasing/renewal, glossary).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, resolve the property→unit→lease hierarchy and
  owner/fund master, run the validator, tune governance (`min_cell_size`, tenant-PII inventory, Fair
  Housing), localize the glossary, pin goldens.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Healthcare**, **Insurance**, **Banking & Payments**, and **Wealth & Asset Management**
  starters — same framework, different spine.

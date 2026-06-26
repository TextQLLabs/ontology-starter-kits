---
name: medtech-ontology-starter
description: Prebuilt, governed medical-device / diagnostics operations ontology to adapt instead of building from scratch — entity spine (products, accounts, sales transactions, installed devices, service orders, complaints), device-class + product-category + complaint-type classification, and governed metric surfaces (product revenue, installed base, consumable attach rate, complaint rate, MDR-reportable share, complaint closure time, field-service resolution / first-time-fix, device availability, serious-event rate). Use when a medical-device, diagnostics, or life-sciences-tools company wants a ready-to-run ontology for commercial + field-service + post-market-quality data (ERP/CRM + field-service + complaint/QMS) in TextQL/Ana. Device maker (commercial + post-market) side — NOT hospital operations (provider-ops sibling) and NOT pharma commercial (biopharma sibling).
---

# Medical-Device / Diagnostics Operations Ontology Starter

When a medical-device customer needs a TextQL ontology, **start here instead of a blank page.** A
governed ontology you connect, point at the company's books of record (an ERP/CRM such as SAP /
Salesforce / Oracle, a field-service system such as ServiceMax / Salesforce Field Service, and a
complaint/QMS such as TrackWise / Veeva Vault QMS / MasterControl), and adapt — entity spine, governed
metrics, classification, governance, all already built. Sibling of the Provider-Ops, Healthcare-Payer,
Real Estate, Insurance, Banking & Payments, and Wealth & Asset Management starters (same framework,
different spine).

## When to use this
- The customer is a **medical-device, diagnostics, or life-sciences-tools manufacturer** with sales +
  installed-base + field-service + post-market-complaint data — the **device maker (commercial + post-
  market)** side, not hospital operations and not pharma commercial.
- They want governed operational metrics fast (product revenue, installed base, consumable attach,
  complaint rate, MDR-reportable share, complaint closure time, field-service resolution /
  first-time-fix, device availability, serious-event rate).
- They want products/devices/complaints grouped into meaningful concepts (device class per 21 CFR 860,
  capital/consumable/service category, GMDN/EMDN-aligned complaint grouping) without building
  crosswalks by hand.

The same spine covers the commercial (sales/attach), field-service, and regulated post-market-quality
sides. **Hospital / health-system operations** is the separate provider-ops sibling; **pharma
commercial** is the biopharma sibling.

## How to use it (full walkthrough in `MIGRATION.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the company's warehouse** (ERP/CRM + field-service + complaint/QMS extracts; read-only).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql` (the only file with physical names), run
   `validation/validate_tql.py` until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `ontology/schema.tql`, `ontology/relations/` (product, account, sales_txn,
  device, service_order, complaint; keys product_id / account_id / device_id).
- **Metrics** — `ontology/queries/*.tql` (9 governed surfaces, statically validated, validated live
  against a synthetic `device_core` warehouse).
- **Classification** — `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` (device
  class → risk per 21 CFR 860, product family → category/modality, complaint type → malfunction/
  injury/use-error grouping; licensed GMDN/IQVIA structural only).
- **Governance** — post-market complaint/MDR records are FDA-regulated (21 CFR 820.198 / 803); never
  output complaint narratives, patient identifiers, or MDR free-text — counts and aggregates only;
  small-cell suppression on device/account-level cuts (`MIGRATION.md` Step 6).
- **Decision records** — the rate definitions, the shared active-device denominator, the
  closed-complement cycle-time rule, and the dialect note (carried in the `.tql` headers and
  `validation/golden-queries.md`).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures, schema-mapping).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, resolve the product/device/account spine and territory
  mapping, confirm the device-status and complaint/service boolean conventions, run the validator,
  tune governance (small-cell, regulated-record handling), localize the vocabulary, pin goldens. Swap
  the one dialect idiom (the 2-arg `DATEDIFF`) per `STANDARDS.md`.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Provider-Ops**, **Healthcare-Payer**, **Real Estate**, **Insurance**, **Banking & Payments**,
  and **Wealth & Asset Management** starters — same framework, different spine. The device maker
  (commercial + post-market) side here is the companion of the hospital (delivery) provider-ops
  sibling.

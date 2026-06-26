---
name: biopharma-commercial-ontology-starter
description: Prebuilt, governed biopharma commercial ontology to adapt instead of building from scratch — entity spine (products, prescribers/HCPs, prescriptions, sales, field activity, payer formulary), therapeutic-area/ATC + NDC classification, and governed metric surfaces (TRx/NRx/NBRx volume, market share, decile coverage, gross-to-net, reach & frequency, Rx-per-call, sample-to-script, formulary access). Use when a pharma/biotech commercial, market-access, or sales-ops team wants a ready-to-run ontology for commercial/Rx data in TextQL/Ana.
---

# Biopharma Commercial Ontology Starter

When a biopharma **commercial** customer needs a TextQL ontology, **start here instead of a blank
page.** A governed ontology you connect, point at the commercial warehouse, and adapt — entity
spine, governed metrics, classification, governance, all already built. The first **Life Sciences**
vertical; sibling of the Healthcare, Banking & Payments, Wealth, and Insurance starters.

## When to use this
- The customer is a **pharma/biotech commercial, market-access, sales-ops, or analytics** team with
  Rx, sales, field-activity, and payer data.
- They want governed metrics fast (TRx/NBRx, market share, gross-to-net, reach/frequency, access).
- They want products/prescribers grouped into meaningful concepts (therapeutic area, ATC, specialty)
  without building crosswalks by hand.

**Scope:** biopharma commercial (+ RWE via the healthcare-claims starter). **Not** clinical-trials/
R&D (CDISC), genomics/lab, or medtech — those are separate future siblings.

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the commercial warehouse** (Rx/sales/field; read-only; licensed Rx stays in place).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql`, run `validation/validate_tql.py` until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `schema.tql`, `relations/` (product, market, hcp, hco, payer_plan, territory,
  rep, rx, sales, call_activity, formulary; keys product_id/hcp_id/territory_id).
- **Metrics** — `queries/*.tql` (9 governed surfaces, statically validated).
- **Classification** — `dimensions/`, `filters/`, `reference/terminology/` (therapeutic area/ATC,
  NUCC specialty, NDC; licensed Rx/full-ATC structural only).
- **Governance** — `notes/governance-hcp-pii.md`, `config/org_context.md` (HCP privacy, suppression,
  PDMA samples, Sunshine Act, anti-kickback, RWE-HIPAA).
- **Decision records** — `notes/` (Rx metrics, gross-to-net, targeting, grain, identity, glossary).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, map the licensed Rx feed + HCP master, run the
  validator, tune governance (`min_cell_size`, HCP-identifier inventory), localize the glossary
  (define the market basket!), pin goldens.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Healthcare** (for RWE), **Banking & Payments**, **Wealth**, and **Insurance** starters —
  same framework, different spine.

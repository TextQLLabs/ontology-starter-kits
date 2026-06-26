---
name: wealth-asset-ontology-starter
description: Prebuilt, governed wealth & asset-management ontology to adapt instead of building from scratch — entity spine (clients, households, portfolios, holdings, securities, transactions, advisors), asset-class/GICS/FIGI classification, and governed metric surfaces (AUM, net flows, time-weighted return, asset allocation, active return, concentration, advisor book, effective fee rate, attrition). Use when a wealth manager, RIA, broker-dealer, private bank, or asset manager wants a ready-to-run ontology for portfolio/custody data in TextQL/Ana.
---

# Wealth & Asset Management Ontology Starter

When a wealth or asset-management customer needs a TextQL ontology, **start here instead of a blank
page.** A governed ontology you connect, point at the customer's book of record, and adapt — entity
spine, governed metrics, classification, governance, all already built. Sibling of the **Healthcare**
and **Banking & Payments** starters (same framework, different spine).

## When to use this
- The customer is a **wealth manager, RIA, broker-dealer, private bank, or asset manager** with
  portfolio / custody / performance data.
- They want governed metrics fast (AUM, flows, time-weighted return, allocation, concentration, fees).
- They want instruments grouped into meaningful concepts (asset class, GICS sector) on public
  identifiers (FIGI) without building crosswalks by hand.

For banking/payments use the **Banking & Payments** starter; for insurance, a separate spine. Don't
force all of "FinServ" into one ontology.

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the customer's warehouse** (custody / portfolio accounting; read-only).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql` (the only file with physical names), run `validation/validate_tql.py`
   until clean.
4. **Ask questions** — metrics, classification, and governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `ontology/schema.tql`, `ontology/relations/` (client, account, position,
  security, transaction, advisor, benchmark, fee; keys client_id/account_id/security_id).
- **Metrics** — `ontology/queries/*.tql` (9 governed surfaces, statically validated).
- **Classification** — `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/`
  (asset class, GICS structure, FIGI; licensed CUSIP/GICS-mapping structural only).
- **Governance** — `ontology/notes/governance-mnpi-pii.md`, `config/org_context.md` (PII,
  suppression, MNPI/information barriers, GIPS).
- **Decision records** — `ontology/notes/` (TWR vs MWR, grain, identity, coding-tuple, glossary).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, resolve household/identity, run the validator,
  tune governance (`min_cell_size`, identifier inventory, persona entitlements), localize the
  glossary, pin golden values.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Banking & Payments** and **Healthcare** domain starters — same framework, different spine.

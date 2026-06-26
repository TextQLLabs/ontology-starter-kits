---
name: finserv-ontology-starter
description: Prebuilt, governed financial-services ontology to adapt instead of building from scratch — entity spine (customers, accounts, transactions, loans, cards, payments), MCC / NAICS classification, and metric surfaces (deposit balances, net interest margin, delinquency, charge-offs, attrition, cross-sell, transaction volume, fraud). Use when a bank, fintech, payments, or lending customer wants a ready-to-run ontology for core-banking/transaction data in TextQL/Ana.
---

# Financial Services Ontology Starter

When a financial-services customer needs a TextQL ontology, **start here instead of from a blank
page.** This repo is a governed ontology you connect, point at the customer's data, and adapt —
entity spine, governed metrics, MCC/NAICS reference layer, and governance.

## When to use this
- The customer is a **bank, credit union, fintech, payments, or lending** business with
  core-banking / transaction / loan data.
- They want governed metrics fast (deposits, NIM, delinquency, charge-offs, attrition, cross-sell,
  transaction volume, fraud).
- They want transactions classified by **merchant category (MCC)** and customers/counterparties by
  **industry (NAICS)** without building crosswalks by hand.

Default scope is retail + commercial banking, payments, and lending. For **insurance, capital
markets, or wealth**, branch the same six-layer pattern (see `STANDARDS.md`). For a net-new domain,
use the **ontology-builder** recipes to build from scratch.

## How to use it (short — full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the customer's data warehouse** (read-only is enough).
3. **Validate + adapt:** run `validation/dry-run-prompt.md` so Ana diffs the ontology against their
   schema and repoints the table backings in `ontology/schema.tql` (it opens a PR).
4. **Ask questions** — metrics, classification, and governance work; MCC/NAICS joins run in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `ontology/schema.tql`, `ontology/relations/` (customer, account, transaction,
  loan, card; join key `customer_id`/`account_id`).
- **Metrics** — `ontology/queries/*.tql`.
- **Reference/classification** — `ontology/dimensions/`, `ontology/filters/`,
  `reference/terminology/` (MCC + NAICS hierarchies; delinquency buckets; CECL stages).
- **Governance & PII** — `ontology/notes/governance-pii.md`, `config/org_context.md`.
- **Decision records** — `ontology/notes/`.
- **Validation** — `validation/`.

## Adapting to a customer
- Repoint table backings in `ontology/schema.tql`; everything downstream follows.
- Confirm columns with the dry-run prompt.
- Extend with the **ontology-builder** recipes — add metrics, classifications, or fold in documents.

## Pairs with
- **ontology-builder** (the skills-pack) — interactive recipes to extend or build ontology slices.
- **healthcare-ontology-starter** — the sibling domain template (same pattern, fully validated).

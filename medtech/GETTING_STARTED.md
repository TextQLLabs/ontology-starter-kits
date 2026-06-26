# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
commercial, service, and quality data"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## Step 0: let Ana propose your North Star (do this first)
Before you connect anything else, read **`NORTH_STAR.md`** and run the Ana-tailor flow: connect your
data and any context to a thread and paste the scoping prompt there. Ana scans your tables, asks a few
sharp questions, and drafts *what this ontology is for* and the use case that fits — you confirm or
redirect. Everything below builds toward that North Star. *Skip it and you'll build a model nobody
trusts.*

## What this is
An **ontology** is a shared definition of how your company thinks about its data: the business objects
(products, accounts, sales, the installed base of devices, service orders, complaints), the metrics
(product revenue, installed base, attach rate, complaint rate, MDR rate, service resolution), and the
rules (the active-installed-base denominator, the complaint *received* window, what makes a complaint
MDR-reportable, what counts as a first-time fix). It's **just files** (Markdown + `.tql`) in git.
Connect it to Ana and it treats the definitions as ground truth.

## Why it matters for medical-device / diagnostics teams
- **Raw product/device/complaint attributes are unusable.** "Revenue" mixes capital and consumable;
  "the installed base" mixes active and decommissioned units; "complaints" mixes malfunctions,
  injuries, and use-errors. This pre-maps them (product-family → category / modality, FDA device-class
  → risk, complaint-type → grouping) so Ana answers consistently.
- **Everyone gets the same number.** Attach rate can be divided by all shipped units or only the
  active base; a complaint rate can be a raw count or per-1k-active-devices; the ontology pins one
  governed definition so commercial, field service, and RAQA stop disagreeing.
- **Regulated records stay auditable.** Complaint handling (21 CFR 820.198) and MDR reportability
  (21 CFR 803) are built in: filter on the received date, name the reportable flag, and treat counts
  and closure timing as traceable.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** — the commercial ERP/CRM (sales + installed base), the field-service
   system, and the post-market complaint / QMS; read-only is enough.
   > ⚠️ Complaint, MDR, and serious-event records are FDA-regulated (21 CFR 820 / 803). Treat counts,
   > the reportable flag, and closure timing as auditable; filter on the received date, not the event
   > date (`ontology/relations/complaint.tql`, `ontology/schema.tql` governance header).
3. **(Optional) Bring documents** — the commercial dashboard, a complaint-trending report from the
   QMS, the field-service KPI workbook, dbt models.

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, how device status is tracked, how the reportable flag is stored). Two
cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema against the `relations/` expected-column lists. Re-pointing is almost
always just editing `ontology/schema.tql` to name your real tables (your commercial ERP/CRM, your
field-service system, your QMS) — the `core.*` backings are the only physical names in the repo.

### Start asking
> *"Product revenue and units for the imaging family this year, direct vs. distributor."*
> *"How big is our active installed base, and what's consumable attach per device?"*
> *"Complaint rate per 1,000 active units by product family — where is it rising?"*
> *"What share of complaints were MDR-reportable, and what's our average closure time?"*
> *"Field-service first-time-fix rate and current fleet availability by region."*

Ana names the governed definition + basis (active installed base, per-1k-device rate, received-date
window, first-time-fix on first dispatch) + the as-of date, and shows the SQL.

## Customize by talking to Ana
- *"We track availability against contracted uptime, not corrective orders. Add the definition and open a PR."*
- *"Add a distributor sell-through reconciliation surface for the consumable lines."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently. High-stakes edits
(the regulated complaint / MDR surfaces, the installed-base denominator) go through human review.

## Where to look next
- **`NORTH_STAR.md`** — the most important file; let Ana tailor it to your data.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/schema.tql`** — re-point to your warehouse (one file: the `core.*` backings).
- **`ontology/relations/complaint.tql`** — the regulated complaint grain + the 21 CFR 820/803 governance.
- **`reference/terminology/README.md`** — what's public vs. licensed, and the federated join pattern.

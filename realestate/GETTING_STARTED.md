# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
portfolio"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## Step 0: let Ana propose your North Star (do this first)
Before you connect anything else, read **`NORTH_STAR.md`** and run the Ana-tailor flow: connect your
data and any context to a thread and paste the scoping prompt there. Ana scans your tables, asks a few
sharp questions, and drafts *what this ontology is for* and the use case that fits — you confirm or
redirect. Everything below builds toward that North Star. *Skip it and you'll build a model nobody
trusts.*

## What this is
An **ontology** is a shared definition of how your firm thinks about its data: the business objects
(properties, units, leases, tenants, the ledger), the metrics (occupancy, rent roll, NOI,
collections), and the rules (physical vs. economic occupancy, billed vs. collected, who may see tenant
PII). It's **just files** (Markdown + `.tql`) in git. Connect it to Ana and it treats the definitions
as ground truth.

## Why it matters for real-estate teams
- **Raw property/charge attributes are unusable.** "Commercial" spans office, retail, and industrial;
  "income" mixes base rent, recoverables, and ancillary. This pre-maps them (property-type → sector,
  charge-type → recoverable grouping) so Ana answers consistently.
- **Everyone gets the same number.** NOI can be computed several ways (what counts as opex; debt and
  capex in or out), and occupancy has a physical and an economic flavor; the ontology pins one
  governed definition so asset management, ops, and finance stop disagreeing.
- **Compliance is the default.** Tenant PII (name/SSN) minimum-necessary, Fair Housing safeguards on
  any leasing/pricing/screening cut, owner/fund segregation, and small-cell suppression are built in.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (property management / accounting / leasing; read-only is enough).
   > ⚠️ Tenant identity (name, SSN) is PII and any leasing/pricing/screening analysis is Fair Housing
   > regulated — gate by persona and never output protected-class attributes
   > (`ontology/notes/governance-pii-fairhousing.md`).
3. **(Optional) Bring documents** — management agreements, rent-roll reports, the asset-management
   reporting workbook, dbt models.

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, how occupancy status is tracked, how NOI inputs are split). Two cheap
checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema (ready-made prompt in `validation/dry-run-prompt.md`). Full re-point
checklist: `MIGRATION.md` (usually you only edit `ontology/schema.tql` to point at Yardi / MRI /
RealPage / Entrata).

### Start asking
> *"What's our physical occupancy for multifamily in the Dallas market?"*
> *"Show the in-place rent roll, monthly and annualized, as of the reporting date."*
> *"Collections rate and past-due outstanding for the year — where's the arrears risk?"*
> *"NOI and NOI margin by property type. Which assets are dragging the operating-expense ratio?"*
> *"Lease rollover exposure next year, and our renewal rate weighted by rent."*

Ana names the governed definition + basis (physical vs. economic occupancy, billed vs. collected,
what's in NOI) + the as-of date, and shows the SQL.

## Customize by talking to Ana
- *"We report economic occupancy, not physical. Add the definition and open a PR."*
- *"Add a persona for leasing agents that can see lease terms but not tenant SSN."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`NORTH_STAR.md`** — the most important file; let Ana tailor it to your data.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`MIGRATION.md`** — re-point to your warehouse (one file: `ontology/schema.tql`).
- **`ontology/notes/noi-definition.md`** — the governed NOI / opex-ratio (the core idea).
- **`ontology/notes/governance-pii-fairhousing.md`** — the governance defaults.

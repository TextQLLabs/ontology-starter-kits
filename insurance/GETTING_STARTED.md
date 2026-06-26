# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
book"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## What this is
An **ontology** is a shared definition of how your carrier thinks about its data: the business
objects (policies, claims, premium), the metrics (loss ratio, combined ratio, frequency), and the
rules (incurred vs paid, earned vs written, who may see claimant detail). It's **just files**
(Markdown + `.tql`) in git. Connect it to Ana and it treats the definitions as ground truth.

## Why it matters for insurance teams
- **Raw causes/products are unusable.** "Weather losses" isn't one code — it's a peril group; "auto"
  spans several NAIC lines. This pre-maps them so Ana answers consistently.
- **Everyone gets the same number.** Loss ratio can be computed several ways (incurred vs paid,
  accident vs calendar year, earned vs written denominator); the ontology pins one governed
  definition so underwriting, actuarial, and finance stop disagreeing.
- **Compliance is the default.** PII minimum-necessary, small-cell suppression, fair-pricing
  safeguards, and medical-claim/reserve gating are built in.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (policy admin / claims; read-only is enough).
   > ⚠️ Claimant medical detail, reserves, and large-loss data are sensitive — gate by persona
   > (`ontology/notes/governance-pii.md`).
3. **(Optional) Bring documents** — rate filings, underwriting guidelines, claims manuals.

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, premium-earning, reserve fields). Two cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema (ready-made prompt in `validation/dry-run-prompt.md`). Full re-point
checklist: `MIGRATION.md`.

### Start asking
> *"What's our accident-year 2024 loss ratio for personal auto, incurred basis?"*
> *"Combined ratio by line of business — where are we underwriting at a loss?"*
> *"Claim frequency and severity for homeowners weather perils this year."*
> *"Policy retention rate, and new business premium, by state."*

Ana names the governed definition + basis (incurred/earned/accident-year) + as-of and shows the SQL.

## Customize by talking to Ana
- *"We report loss ratio net of reinsurance. Update the definition and open a PR."*
- *"Add a persona for claims adjusters that can see claimant detail but not reserves."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`MIGRATION.md`** — re-point to your warehouse.
- **`DEEP_DIVE.md`** — full technical tour.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/notes/loss-ratio-definition.md`** — the governed loss/combined ratio (the core idea).
- **`ontology/notes/governance-pii.md`** — the governance defaults.

# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
own book"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## What this is
An **ontology** is a shared definition of how your firm thinks about its data: the business objects
(clients, portfolios, holdings), the metrics (AUM, time-weighted return, net flows), and the rules
(what counts as AUM, who may see holdings). It's **just files** (Markdown + `.tql`) in git. Connect
the repo to Ana and it treats the definitions as ground truth — same governed SQL every time.

## Why it matters for wealth & asset teams
- **Instruments are unusable raw.** "Equity exposure" isn't a ticker list — it's a classification.
  This pre-maps asset class + GICS structure on public identifiers (FIGI) so Ana answers consistently.
- **Everyone gets the same number.** AUM, return, and flows can each be computed several ways; the
  ontology pins one governed definition (time-weighted return by default), so reporting stops drifting.
- **Compliance is the default.** PII minimum-necessary, small-cell suppression, MNPI/information-barrier
  gating, and GIPS-aligned return are built in.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (custody / portfolio accounting; read-only is enough).
   > ⚠️ Position-level and restricted-list data is sensitive (MNPI/PII). Gate by persona —
   > `ontology/notes/governance-mnpi-pii.md`.
3. **(Optional) Bring documents** — IPS templates, fee schedules, policy docs (upload / Drive / SharePoint).

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, snapshot cadence, identifiers). Two cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema (ready-made prompt in `validation/dry-run-prompt.md`). Full re-point
checklist: `MIGRATION.md`.

### Start asking
> *"What's our total AUM, and net new money for 2024?"*
> *"What's the time-weighted return of the growth composite vs its benchmark?"*
> *"Show asset allocation by asset class; flag any single position over 10% of a portfolio."*
> *"Which advisors have the largest books by AUM?"*

Ana names the governed definition + benchmark + as-of date and shows the SQL — every answer traceable.

## Customize by talking to Ana
- *"We define AUM to exclude held-away assets. Update the AUM definition and open a PR."*
- *"Add a persona for client_reporting that can't see other advisors' books."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`MIGRATION.md`** — re-point to your warehouse.
- **`DEEP_DIVE.md`** — full technical tour.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/notes/return-definition.md`** — the TWR-vs-MWR governed definition (the core idea).
- **`ontology/notes/governance-mnpi-pii.md`** — the governance defaults.

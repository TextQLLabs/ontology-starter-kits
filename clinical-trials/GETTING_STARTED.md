# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
study portfolio"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## What this is
An **ontology** is a shared definition of how your clinical org thinks about its data: the business
objects (studies, sites, subjects, AEs), the metrics (enrollment vs target, AE rate, query aging),
and the rules (what "enrolled" means, that arm is blinded, who sees what). It's **just files**
(Markdown + `.tql`) in git. Connect it to Ana and it treats the definitions as ground truth.

## Why it matters for clinical teams
- **Raw EDC tables are unusable** for a quick answer; "AE rate" means subjects-with-AE / enrolled,
  by SOC, arm-agnostic. This pre-maps the definitions so Ana answers consistently and safely.
- **Everyone gets the same number.** Enrolled vs randomized, severity vs seriousness — the ontology
  pins one governed definition so clin-ops, DM, and safety stop disagreeing.
- **Compliance + blinding are the default.** Patient PII suppression, the blinding guardrail
  (no arm-level cuts), and read-only access (21 CFR Part 11) are built in.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (CTMS / EDC export / clinical data lake; read-only). Nothing is
   written to the validated EDC.
   > ⚠️ Treatment arm is blinded and subject data is PII — gate by persona
   > (`ontology/notes/governance-blinding-pii.md`).
3. **(Optional) Bring documents** — protocol, monitoring plan, data-management plan.

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (SDTM domains, EDC vendor, MedDRA version). Two cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema (ready-made prompt in `validation/dry-run-prompt.md`). Full re-point
checklist: `MIGRATION.md`.

### Start asking
> *"Enrollment vs target by study; which studies are behind?"*
> *"Screen-fail rate and enrollment velocity for the Phase 3."*
> *"AE rate and SAE rate across the program (arm-agnostic), by System Organ Class."*
> *"Open query count and average age as of the latest data cut, by site."*

Ana names the governed definition + denominator + data-cut and shows the SQL. If you ask for an
arm-level view it tells you that's gated to unblinded roles.

## Customize by talking to Ana
- *"We count 'enrolled' at randomization, not first dose. Update the definition and open a PR."*
- *"Add an unblinded_dsmb persona that can see arm-level safety; keep all others arm-agnostic."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`MIGRATION.md`** — re-point to your warehouse.
- **`DEEP_DIVE.md`** — full technical tour.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/notes/governance-blinding-pii.md`** — blinding + PII rules (read this).
- **`ontology/notes/enrollment.md`** + **`safety.md`** — the governed metric definitions.

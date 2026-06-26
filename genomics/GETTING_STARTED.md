# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about my
lab"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## What this is
An **ontology** is a shared definition of how your lab thinks about its data: the business objects
(samples, runs, variants), the metrics (QC pass rate, TAT, diagnostic yield), and the rules
(PASS-only, per-assay thresholds, genomic privacy). It's **just files** (Markdown + `.tql`) in git.
Connect it to Ana and it treats the definitions as ground truth.

## Why it matters for genomics teams
- **Raw VCF/LIMS tables are unusable** for a quick answer; "diagnostic yield" means samples-with-a-
  PASS-P/LP-variant / sequenced, on a pinned ClinVar version. This pre-maps the definitions so Ana
  answers consistently and safely.
- **Everyone gets the same number.** PASS-only, VUS-excluded, per-assay coverage thresholds — the
  ontology pins one governed definition so lab-ops, bioinformatics, and reporting agree.
- **Privacy + compliance are the default.** Aggregate-only by default, no subject-linked variant
  output, small-cell suppression, CLIA/CAP clinical-vs-research labeling, read-only access.

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (LIMS / sequencing-ops / variant store; read-only). The validated
   pipeline is never written to.
   > ⚠️ Genomic data is inherently identifying — gate subject-linked detail by persona
   > (`ontology/notes/governance-genomic-pii.md`).
3. **(Optional) Bring documents** — assay SOPs, panel designs, the variant-classification policy.

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (LIMS vendor, VCF store, genome build, ClinVar version). Two cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema (ready-made prompt in `validation/dry-run-prompt.md`). Full re-point
checklist: `MIGRATION.md`.

### Start asking
> *"Sample throughput and QC pass rate this quarter, by assay type."*
> *"Average and p90 turnaround time for the panel; how many missed the 14-day SLA?"*
> *"Diagnostic yield (pathogenic-variant rate) on the current ClinVar release, by sample type."*
> *"Coverage adequacy at 100x for panels and call rate ≥ 0.98."*

Ana names the governed definition + denominator + per-assay threshold + ClinVar version/build and
shows the SQL. It returns aggregates, never subject-linked variant lists, unless you're an entitled persona.

## Customize by talking to Ana
- *"Our panels require 100x, WGS 30x. Set coverage thresholds per assay and open a PR."*
- *"Add a genetic_counseling persona that can see subject-level findings under consent; keep others aggregate."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`MIGRATION.md`** — re-point to your warehouse (pin genome build + ClinVar version).
- **`DEEP_DIVE.md`** — full technical tour.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/notes/governance-genomic-pii.md`** — genomic privacy rules (read this).
- **`ontology/notes/variant-analysis.md`** + **`lab-ops.md`** — the governed metric definitions.

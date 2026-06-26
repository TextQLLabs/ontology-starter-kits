---
name: genomics-ontology-starter
description: Prebuilt, governed genomics lab + variant ontology to adapt instead of building from scratch — entity spine (subjects, samples, assays, sequencing runs, QC metrics, variants, genes), ClinVar/Sequence-Ontology/HGNC classification, and governed metric surfaces (sample throughput, QC pass rate, turnaround time, variant yield, pathogenic-variant rate, coverage adequacy, call rate, QC-fail/rerun rate, assay mix). Genomic-privacy aware. Use when a genomics lab, sequencing core, or diagnostics company wants a ready-to-run ontology for LIMS/sequencing/variant data in TextQL/Ana.
---

# Genomics Ontology Starter

When a genomics lab / sequencing operation needs a TextQL ontology, **start here instead of a blank
page.** A governed ontology you connect, point at the LIMS/variant warehouse, and adapt — entity
spine, governed metrics, classification, governance (incl. genomic privacy), all already built. The
last **Life Sciences** sibling of the Clinical Trials, Biopharma Commercial, and Healthcare starters.

## When to use this
- The customer is a **genomics lab, sequencing core, or diagnostics company** with LIMS / sequencing-
  ops / variant-store data.
- They want governed lab-ops + variant metrics fast (throughput, QC, TAT, variant/diagnostic yield).
- They want variants/genes grouped into meaningful concepts (ClinVar significance, SO variant type,
  HGNC gene) without building crosswalks by hand.

**Scope:** genomics lab operations + variant/QC analytics. **Not** the bioinformatics pipeline,
clinical variant interpretation/curation, or genotype-phenotype research (reuse the healthcare /
clinical-trials siblings).

## How to use it (full walkthrough in `GETTING_STARTED.md`)
1. **Connect this repo to Ana** via the Git connector.
2. **Connect the LIMS/variant warehouse** (read-only — the validated pipeline is never written to).
3. **Validate + adapt (required):** follow `MIGRATION.md` — run `validation/dry-run-prompt.md`,
   repoint `ontology/schema.tql`, run `validation/validate_tql.py` until clean.
4. **Ask questions** — metrics, classification, governance work; terminology federates in Ana's
   Python sandbox (zero warehouse writes).

## What's inside (six layers)
- **Entity spine** — `schema.tql`, `relations/` (subject, sample, assay, sequencing_run, qc_metric,
  variant, gene, panel_target; keys sample_id/subject_id/run_id).
- **Metrics** — `queries/*.tql` (9 governed surfaces, statically validated).
- **Classification** — `dimensions/`, `filters/`, `reference/terminology/` (ClinVar tiers, SO variant
  type, assay category; ClinVar/HGNC/GENCODE fetched + build-pinned).
- **Governance** — `notes/governance-genomic-pii.md`, `config/org_context.md` (genomic identifiability,
  consent, secondary findings/ACMG, GINA, CLIA/CAP, suppression).
- **Decision records** — `notes/` (lab ops, variant analysis, grain, identity, coding/build versioning).
- **Validation** — `validation/` (`validate_tql.py`, dry-run, golden-query fixtures).

## Adapting to a customer
- Follow `MIGRATION.md`: repoint `schema.tql`, pin the **genome build + ClinVar version**, confirm
  sample-vs-subject identity, set per-assay thresholds + `min_cell_size`, localize the glossary, pin goldens.

## Pairs with
- **ontology-builder** (skills-pack) — recipes to extend or build ontology slices.
- The **Clinical Trials**, **Biopharma Commercial**, and **Healthcare** siblings — same framework,
  different spine.

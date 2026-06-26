# Genomics Ontology

A **document of expertise** for genomics lab + variant data — the entity vocabulary, governed
metric definitions, classification crosswalks, genomic-data governance, and the hard-won *known
failure modes* of working with subjects, samples, sequencing runs, assays, QC, variants, and genes.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (variant/diagnostic yield, cohort feasibility, or lab QC & TAT) — you just confirm or redirect —
> then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. **Pointing it at your own warehouse?** [`MIGRATION.md`](MIGRATION.md) is the re-point
> checklist. For a deep technical tour, see [`DEEP_DIVE.md`](DEEP_DIVE.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy (the variant tuple, PASS-only
filtering, subject-vs-sample grain, gene symbols), and why each metric is shaped the way it is. The
`.tql` files are the **governed metric layer you grow into** — one file type among many, not where
you start. When you connect the repo to Ana, Ana reads all of it as context and proposes its own
additions back as git commits you review — a **malleable, self-maintaining semantic layer** (see
`NORTH_STAR.md` → *Why this works*), not a static template.

> 🧭 **Scope.** This is **genomics lab operations + variant/QC analytics** (throughput, QC, TAT,
> variant yield, diagnostic yield) — a **Life Sciences** sibling of the Clinical Trials, Biopharma
> Commercial, and Healthcare starters. It is **not** the bioinformatics pipeline (alignment/calling),
> clinical variant interpretation/curation, or genotype-phenotype research (reuse the healthcare /
> clinical-trials siblings). Same six-layer framework, different spine.

> 🔒🧬 **No customer data + genomics-aware.** Built from public standards + a generic reference model.
> Ships only free/public classification (ClinVar tiers, Sequence Ontology, assay categories);
> ClinVar/HGNC/GENCODE are fetched per release + pinned to a genome build. **Genomic data is
> inherently identifying** — default surfaces are aggregate and never emit subject-linked variant
> calls; runs **read-only**. See `LICENSING.md` + `ontology/notes/governance-genomic-pii.md`.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Subject, Sample, Assay, Sequencing run, QC metric, Variant, Gene, Panel target. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: sample throughput, QC pass rate, turnaround time, variant yield, pathogenic-variant rate, coverage adequacy, call rate, QC-fail/rerun rate, assay mix. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | ClinVar significance, Sequence-Ontology variant type, assay type, HGNC gene — as dimensions, filters & seeds. |
| **4 — Governance** | `ontology/notes/governance-genomic-pii.md`, `config/org_context.md` | Genomic identifiability, consent scope, secondary findings (ACMG), GINA, CLIA/CAP, suppression. |
| **5 — Decision records** | `ontology/notes/` | Lab ops, variant analysis (PASS-only; significance versioning), grain, identity, coding (build/version). |
| **6 — Validation** | `validation/` | `validate_tql.py` (surfaces checked vs information_schema + compiled), golden queries, dry-run. |

`STANDARDS.md` maps the model to GA4GH / VCF / HGVS / HGNC / ClinVar / SO; `SOURCES.md` cites every source.

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits (variant/
   diagnostic yield, cohort feasibility, or lab QC & TAT); you confirm or redirect
   (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (genomics LIMS / sequencing-ops / variant store; read-only is enough).
   Point Ana at any existing context you have too (pipeline config, QC-threshold sheets, a "reportable"
   definition doc, panel designs) — as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py` against your
   schema, fix what they find (usually just `ontology/schema.tql`). See `MIGRATION.md`.
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The classification seeds (ClinVar tiers, Sequence Ontology, assay categories) are already in the repo
and joined federated in Ana's Python sandbox, so the grouper logic works with **zero writes to your
warehouse** — important for validated CLIA/CAP pipelines. See `ontology/notes/terminology-join-pattern.md`.

## Default model / dialect
Authored against a generic **LIMS + secondary/tertiary-analysis** model (keys `sample_id` /
`subject_id` / `run_id`), ANSI/Spark-portable SQL. The semantic layer is fully separated from the
physical mapping: **every physical table name lives in `ontology/schema.tql`** and surfaces reference
logical `${name}` backings — re-pointing is one file plus the `MIGRATION.md` checklist.

> **Status:** v1 — **validated on a synthetic genomics warehouse (Databricks, 2026-06-23)**: all 9
> governed surfaces run with realistic, internally-consistent values (QC pass 0.88, coverage adequacy
> 0.91, diagnostic yield 0.32, 13.4 variants/sample, 20-day TAT). Golden values in
> `validation/golden-queries.md`; mapping in `validation/schema-mapping.md`. The shipped `schema.tql`
> keeps the generic template.

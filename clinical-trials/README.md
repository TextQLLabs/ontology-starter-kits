# Clinical Trials Ontology

A **document of expertise** for clinical-trial operations data — the entity vocabulary, governed
metric definitions, classification crosswalks, blinding/PII governance, and the hard-won *known
failure modes* of working with studies, sites, subjects, enrollment, visits, adverse events,
protocol deviations, and EDC queries.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (enrollment & site performance, safety monitoring, or data quality & cleaning) — you just confirm
> or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. Pointing it at your own warehouse? [`MIGRATION.md`](MIGRATION.md) is the re-point
> checklist. Deep tour: [`DEEP_DIVE.md`](DEEP_DIVE.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy, and why each metric is
shaped the way it is. The `.tql` files are the **governed metric layer you grow into** — one file
type among many, not where you start. When you connect the repo to Ana, Ana reads all of it as
context and proposes its own additions back as git commits you review — a **malleable, self-
maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*), not a static template.

> 🧭 **Scope.** This is **clinical-trial operations + data management** (CDISC/SDTM-aligned:
> enrollment, sites, safety operations, deviations, query backlog) — a **Life Sciences** sibling of
> the Biopharma Commercial, Healthcare, and other starters. It is **not** efficacy/statistical
> analysis (ADaM/biostatistics), the regulated pharmacovigilance/submission workflow, or genomics
> (separate sibling). Same six-layer framework, different spine.

> 🔒🙈 **No customer data + blinding-aware.** Built from public standards + a generic reference
> model. Ships only free/public classification (CDISC phase/status, CTCAE grades); **MedDRA/WHODrug
> are modeled structurally** and sourced from the customer's licensed dictionaries. **Treatment arm
> is treated as blinded** — default surfaces never split by arm. Runs **read-only** (21 CFR Part 11).
> See `LICENSING.md` + `ontology/notes/governance-blinding-pii.md`.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Study, Site, Subject, Visit, Adverse Event, Protocol Deviation, EDC Query. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: enrollment vs target, screen-fail rate, enrollment velocity, site activation, AE rate, SAE rate, discontinuation rate, protocol-deviation rate, query aging. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | Trial phase, CTCAE grade, subject status, MedDRA SOC — as dimensions, filters & seeds. |
| **4 — Governance** | `ontology/notes/governance-blinding-pii.md`, `config/org_context.md` | Blinding/unblinding, patient PII, small-cell suppression, safety-reporting boundary, GCP/21 CFR Part 11. |
| **5 — Decision records** | `ontology/notes/` | Enrollment, safety (AE vs SAE; severity vs seriousness), data management, grain, identity, coding. |
| **6 — Validation** | `validation/` | `validate_tql.py` (surfaces checked vs information_schema + compiled), golden queries, dry-run. |

`STANDARDS.md` maps the model to CDISC / MedDRA / ICH-GCP; `SOURCES.md` cites every source.

---

## Quick start (full version in `GETTING_STARTED.md`)
0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (CTMS / EDC export / clinical data lake; read-only is enough).
   Point Ana at any existing context you have too (SDTM mapping spec, edit-check library, a
   study-startup tracker) — as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py` against
   your schema, fix what they find (usually just `ontology/schema.tql`). See `MIGRATION.md`.
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

## Default model / dialect
Authored against a generic **CTMS/EDC** model (keys `study_id` / `site_id` / `subject_id`),
ANSI/Spark-portable SQL. The semantic layer is fully separated from the physical mapping: **every
physical table name lives in `ontology/schema.tql`** and surfaces reference logical `${name}`
backings — re-pointing is one file plus the `MIGRATION.md` checklist.

> **Status:** v1 — **validated on a synthetic CTMS/EDC warehouse (Databricks, 2026-06-23)**: all 9
> governed surfaces run with pinned, internally-consistent values (enrollment 0.62 of target,
> screen-fail 0.20, AE 0.58 / SAE 0.16, discontinuation 0.15, site activation 0.83). A param-shadows-
> backing bug was caught + fixed (study→study_id). Golden values in `validation/golden-queries.md`;
> mapping in `validation/schema-mapping.md`. The shipped `schema.tql` keeps the generic template.

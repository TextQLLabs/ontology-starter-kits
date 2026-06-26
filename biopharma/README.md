# Biopharma Commercial Ontology

A **document of expertise** for biopharma **commercial** data — the entity vocabulary, governed
metric definitions, classification crosswalks, HCP/PII governance, and the hard-won *known failure
modes* of working with products, prescribers, prescriptions (Rx), sales/revenue, field activity,
market access, and market share.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or a
> form to fill out** — treating it that way is the fastest way to build a model nobody trusts. It is
> a warm-start *corpus* that Ana reads as context, and a head start on the model **you and Ana build
> against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how: connect your
> data and let **Ana scan it and propose your North Star and the use case that fits** (brand-performance
> parity, market access, or field-force effectiveness) — you just confirm or redirect — then let the
> model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. **Pointing it at your own warehouse?** [`MIGRATION.md`](MIGRATION.md) is the re-point
> checklist. For a deep technical tour, see [`DEEP_DIVE.md`](DEEP_DIVE.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean (TRx vs NBRx, gross vs net), where the data gets messy,
and why each metric is shaped the way it is. The `.tql` files are the **governed metric layer you
grow into** — one file type among many, not where you start. When you connect the repo to Ana, Ana
reads all of it as context and proposes its own additions back as git commits you review — a
**malleable, self-maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*), not a
static template.

> 🧭 **Scope.** This is **biopharma commercial** specifically (Rx, sales, field, access, share) —
> the first **Life Sciences** vertical. It is a **sibling** of the Healthcare, Banking & Payments,
> Wealth, and Insurance starters. It is **not** clinical-trials/R&D (CDISC), genomics/lab, or medtech
> device telemetry — those are separate future siblings. **RWE** (patient outcomes) reuses the
> healthcare-claims starter rather than duplicating it. Same six-layer framework, different spine.

> 🔒 **No customer data.** Built from public standards + a generic reference model. Ships only
> free/public classification (therapeutic-area/ATC structure, NUCC specialty, NDC); **licensed Rx
> data (IQVIA/Symphony) and prescriber deciles are modeled structurally** and sourced from the
> customer's licensed feed. See `LICENSING.md`. Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Product, Market, HCP, HCO, Payer plan, Territory, Rep, Rx, Sales, Call activity, Formulary. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: Rx volume, market share, decile coverage, sales revenue, gross-to-net, reach & frequency, Rx-per-call, sample-to-script, formulary access. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | Therapeutic area / ATC, HCP specialty (NUCC), NDC — as dimensions, filters & seeds. |
| **4 — Governance** | `ontology/notes/governance-hcp-pii.md`, `config/org_context.md` | HCP privacy, small-cell suppression, PDMA samples, Sunshine Act, anti-kickback, RWE-HIPAA. |
| **5 — Decision records** | `ontology/notes/` | TRx/NRx/NBRx, gross-to-net, targeting, grain (+ licensed-data restatement), identity, glossary. |
| **6 — Validation** | `validation/` | `validate_tql.py` (surfaces checked vs information_schema + compiled), golden queries, dry-run. |

`STANDARDS.md` maps the model to NDC / RxNorm / ATC / IDMP / OMOP; `SOURCES.md` cites every source.

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits
   (brand-performance parity, market access, or field-force effectiveness); you confirm or
   redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (commercial analytics / licensed Rx; read-only is enough).
   Point Ana at any existing context you have too (brand plan, IQVIA/Symphony data dictionary, the
   net-revenue basis, MLR-approved claims) — as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py`, fix what
   they find (usually just `ontology/schema.tql`). See `MIGRATION.md`.
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL,
   naming the metric, period, and Rx data vintage), explores the frontier for the rest, and
   **proposes write-backs as git commits you review** (the market basket, a channel cut, a
   discovered join). The model accretes from use; you ratify it. That's the malleable loop, not a
   one-time deploy.

## Default model / dialect
Authored against a generic **commercial-analytics** model (keys `product_id` / `hcp_id` /
`territory_id`), ANSI/Spark-portable SQL. The semantic layer is fully separated from the physical
mapping: **every physical table name lives in `ontology/schema.tql`** and surfaces reference logical
`${name}` backings — re-pointing is one file plus the `MIGRATION.md` checklist.

> **Status:** v1 — **validated on a synthetic commercial warehouse (Databricks, 2026-06-23)**: all 9
> governed surfaces run with pinned, internally-consistent values (market share ~0.16, GTN erosion
> 0.45, decile coverage 0.71, reach 0.70). Golden values in `validation/golden-queries.md`; mapping +
> generation in `validation/schema-mapping.md`. The shipped `schema.tql` keeps the generic template.

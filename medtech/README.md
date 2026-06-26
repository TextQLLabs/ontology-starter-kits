# Medical-Device & Diagnostics Operations Ontology

A **document of expertise** for medical-device / diagnostics company operations data — the entity
vocabulary, governed metric definitions, product / device-class / complaint-type classification, FDA
post-market quality governance (21 CFR 820 / 803), and the hard-won *known failure modes* of working
with products, customer accounts, the sales ledger, the installed base of devices in the field,
field-service orders, and post-market complaints across commercial, field service, and quality.
This is the **manufacturer / sponsor side** — commercial performance, installed-base reliability, and
post-market safety — **not** hospital operations and **not** pharma commercial.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (commercial performance, post-market quality & safety, or field service & reliability) — you just
> confirm or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. For the file-by-file map, see [`NAVIGATION.md`](NAVIGATION.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy (active vs. decommissioned
installed base, a per-1k-device rate's denominator, complaint *received* window vs. event date, MDR
reportability timing, first-time-fix definition, sale vs. device vs. complaint grain), and why each
metric is shaped the way it is. The `.tql` files are the **governed metric layer you grow into** —
one file type among many, not where you start. When you connect the repo to Ana, Ana reads all of it
as context and proposes its own additions back as git commits you review — a **malleable,
self-maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*), not a static template.

> 🧭 **Scope.** This is a **medical-device / diagnostics *company's* operations** specifically — the
> manufacturer / sponsor book of record (product → account → sale, plus the installed base of
> devices, the field-service order queue, and the post-market complaint file). It models **commercial
> performance, installed-base reliability, and post-market quality & safety**. The **hospital /
> health-system delivery side is the separate sibling `provider-ops` starter**, and **pharma
> commercial is the separate sibling `biopharma` starter** — neither is part of this spine. Same
> six-layer framework, different spine.

> 🔒 **No customer data.** Built from public conventions + a generic reference model; the synthetic
> reference is the only data shipped. Ships only free / public classification (a product-family →
> category / modality rollup, an FDA risk-class seed from public 21 CFR 860, and a complaint-type →
> malfunction / injury / use-error grouping); licensed content (GMDN term codes, IQVIA / vendor
> market-share data) is modeled **structurally** and sourced from the customer's licensed feed. See
> [`reference/terminology/README.md`](reference/terminology/README.md). Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Product (SKU), Account (customer), Sales transaction, Device (the installed unit), Service order, Complaint. |
| **2 — Metrics** | `ontology/queries/` | Nine governed surfaces: product revenue, installed base, attach rate, complaint rate, MDR rate, complaint closure days, service resolution, device availability, serious-event rate. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | Product-family → category / modality, FDA device-class → risk, and complaint-type → malfunction / injury / use-error grouping — as dimensions, filters & public seeds. |
| **4 — Governance** | `ontology/schema.tql`, `ontology/relations/complaint.tql` | FDA post-market quality records are auditable: complaint handling under **21 CFR 820.198**, MDR reportability under **21 CFR 803**. Counts, the reportable flag, and closure timing are regulated and traceable. |
| **5 — Decision records** | header comments in `ontology/schema.tql`, `ontology/relations/`, `ontology/queries/` | Why each metric is shaped this way: the active-installed-base denominator, the per-1k-device rate basis, the complaint *received* window, MDR reportability, first-time-fix — captured inline at each surface (the place to grow a `notes/` corpus as you tailor). |
| **6 — Validation** | `validation/` | `validate_tql.py` — every `${ref}` resolves and all 9 surfaces render against the reference model, checked against live `information_schema`. |

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (the commercial ERP/CRM for sales + installed base, a field-service
   system, and a post-market complaint / quality system; read-only is enough). Point Ana at any
   existing context you have too (dbt models, a commercial dashboard, the RAQA complaint report) — as
   corpus, not migration.
3. **Validate before you trust** — run `validation/validate_tql.py` and the dry-run check against
   your schema, fix what they find (usually just `ontology/schema.tql`).
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The terminology seeds are already in the repo, so the grouping logic (category / modality rollup, FDA
risk class, complaint grouping) works with **zero writes to your warehouse** — Ana joins them in its
Python sandbox by default. See [`reference/terminology/README.md`](reference/terminology/README.md).

## Default model / dialect

Authored against a generic medical-device operations model (join keys `product_id` / `account_id` /
`device_id`), ANSI/Spark-portable SQL. The semantic layer is fully separated from the physical
mapping: **every physical table name lives in `ontology/schema.tql`** as generic `core.*` backings —
so re-pointing to your commercial ERP/CRM (e.g. SAP, Salesforce), your field-service system (e.g.
ServiceMax), and your complaint / QMS (e.g. TrackWise, Veeva QMS) is **one file** (`ontology/schema.tql`),
not a dozen edits across surfaces.

> ⚠️ **Dialect note.** Two surfaces use an engine-specific day difference, flagged inline:
> complaint handling cycle time (`complaint_closure_days.tql`) and field-service resolution
> (`service_resolution.tql`) use `DATEDIFF(end, start)` — the Spark/Databricks 2-arg form; the
> Redshift and BigQuery equivalents are in each file. Confirm and swap these when you re-point.

> **Status:** v1 — statically validated (`validation/validate_tql.py`): every `${ref}` resolves and all
> 9 governed surfaces render against the reference model. Confirm table and column names via the
> dry-run check before trusting a number on a live connector.

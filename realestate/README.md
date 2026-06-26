# Real Estate & Property Operations Ontology

A **document of expertise** for real-estate / property-management data — the entity vocabulary,
governed metric definitions, property/charge/market classification, fair-housing & tenant-PII
governance, and the hard-won *known failure modes* of working with properties, units, leases,
tenants, the billing ledger, property financials, work orders, and ownership across commercial and
residential portfolios.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (portfolio/asset reporting parity, revenue & collections, or operations & leasing) — you just
> confirm or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. **Pointing it at your own warehouse?** [`MIGRATION.md`](MIGRATION.md) is the re-point
> checklist. For the file-by-file map, see [`NAVIGATION.md`](NAVIGATION.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy (physical vs. economic
occupancy, billed vs. collected, lease vs. ledger vs. property-financial grain, point-in-time vs.
period), and why each metric is shaped the way it is. The `.tql` files are the **governed metric
layer you grow into** — one file type among many, not where you start. When you connect the repo to
Ana, Ana reads all of it as context and proposes its own additions back as git commits you review —
a **malleable, self-maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*), not a
static template.

> 🧭 **Scope.** This is **Real Estate / property operations (the AWS ECRT vertical)** specifically —
> a commercial + residential property book of record (property → unit → lease → tenant, plus the
> ledger and property financials behind it). Construction-project and transportation/logistics are
> separate future **siblings**, not part of this spine — see `ontology/notes/glossary.md`. Same
> six-layer framework, different spine.

> 🔒 **No customer data.** Built from public conventions + a generic reference model. Ships only
> free/public classification (a property-type → sector taxonomy, a charge-type grouping, and US
> Census CBSA geography); licensed market data (CoStar, RealPage / Yardi Matrix market rents, comps,
> submarket analytics) is modeled **structurally** and sourced from the customer's licensed feed. See
> `reference/terminology/README.md`. Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Property, Unit, Lease, Tenant, lease Ledger, Property financial (P&L), Work order, Owner. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: occupancy rate, rent roll, collections rate, delinquency rate, NOI, operating-expense ratio, lease expirations, renewal rate, work-order resolution. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | Property-type → sector + charge-type grouping + CBSA/market geography — as dimensions, filters & public seeds. |
| **4 — Governance** | `ontology/notes/governance-pii-fairhousing.md`, `config/` | Fair Housing Act safeguards, tenant PII (name/SSN) minimum-necessary, owner/fund segregation, small-cell suppression. |
| **5 — Decision records** | `ontology/notes/` | Why each metric is shaped this way: NOI definition, occupancy vs. rent, collections vs. delinquency, leasing/renewal, operations, grain, glossary, terminology join pattern. |
| **6 — Validation** | `validation/` | `validate_tql.py` (every surface checked against live `information_schema` + compiled), golden queries with pinned values, the dry-run playbook. |

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (property management / accounting / leasing; read-only is enough).
   Point Ana at any existing context you have too (dbt models, a rent-roll report, the asset-management
   workbook) — as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py` against
   your schema, fix what they find (usually just `ontology/schema.tql`). See `MIGRATION.md`.
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The terminology seeds are already in the repo, so the grouping logic (sector rollup, recoverable-charge
classification, CBSA geography) works with **zero writes to your warehouse** — Ana joins them in its
Python sandbox. See `ontology/notes/terminology-join-pattern.md`.

## Default model / dialect
Authored against a generic **property-management + accounting** model (keys `property_id` / `unit_id`
/ `lease_id` / `tenant_id`), ANSI/Spark-portable SQL. The semantic layer is fully separated from the
physical mapping: **every physical table name lives in `ontology/schema.tql`** as generic `core.*`
backings — so re-pointing to Yardi, MRI, RealPage, or Entrata is one file plus the `MIGRATION.md`
checklist, not a dozen edits across surfaces.

> **Status:** v1 — statically validated (`validation/validate_tql.py`): every `${ref}` resolves and all
> 9 governed surfaces render against the reference model. Not yet run on a live connector — confirm
> table and column names via the dry-run prompt before trusting a number.

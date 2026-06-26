# Wealth & Asset Management Ontology

A **document of expertise** for wealth- and asset-management data — the entity vocabulary, governed
metric definitions, classification crosswalks, MNPI/PII governance, and the hard-won *known failure
modes* of working with clients, households, portfolios, holdings, transactions, performance, flows,
allocation, risk, advisors, and fees.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or a
> form to fill out** — treating it that way is the fastest way to build a model nobody trusts. It is
> a warm-start *corpus* that Ana reads as context, and a head start on the model **you and Ana build
> against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how: connect your
> data and let **Ana scan it and propose your North Star and the use case that fits** — you just
> confirm or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. **Pointing it at your own warehouse?** [`MIGRATION.md`](MIGRATION.md) is the re-point
> checklist. For a deep technical tour, see [`DEEP_DIVE.md`](DEEP_DIVE.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy, and why each metric is shaped
the way it is. The `.tql` files are the **governed metric layer you grow into** — one file type among
many, not where you start. When you connect the repo to Ana, Ana reads all of it as context and
proposes its own additions back as git commits you review — a **malleable, self-maintaining semantic
layer** (see `NORTH_STAR.md` → *Why this works*), not a static template.

> 🧭 **Scope.** This is **Wealth & Asset Management** specifically — a portfolio/custody book of
> record (clients, portfolios, holdings, performance). It is a **sibling** of the *Banking &
> Payments* and *Healthcare* starters, not a catch-all "FinServ" model: a deposit/loan spine or an
> insurance policy/claims spine is a different ontology. Same six-layer framework, different spine.

> 🔒 **No customer data.** Built from public standards + a generic reference model. Ships only
> free/public classification (asset-class taxonomy, GICS sector *names*, OpenFIGI, ISO 4217/3166);
> licensed systems (CUSIP, the per-security GICS mapping) are modeled **structurally** and sourced
> from the customer's licensed feed. See `LICENSING.md`. Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Client, Household, Account/Portfolio, Position, Security, Transaction, Advisor, Benchmark, Fee. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: AUM, net flows, time-weighted return, asset allocation, active return, concentration, advisor book, effective fee rate, attrition. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | Asset-class taxonomy, GICS structure, FIGI identifier crosswalk — as dimensions, filters & seeds. |
| **4 — Governance** | `ontology/notes/governance-mnpi-pii.md`, `config/org_context.md` | PII, small-cell suppression, MNPI / information barriers, GIPS, suitability. |
| **5 — Decision records** | `ontology/notes/` | Why each metric is defined as it is; TWR vs MWR; grain; identity; glossary. |
| **6 — Validation** | `validation/` | `validate_tql.py` (every surface checked vs information_schema + compiled), golden queries, dry-run prompt. |

`STANDARDS.md` maps the model to FIBO / ISO 20022 / OpenFIGI / GICS; `SOURCES.md` cites every source.

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then let Ana
   scan it and draft what this ontology is *for* and the use case that fits; you confirm or redirect
   (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (custody / portfolio accounting; read-only is enough). Point Ana at any
   existing context you have too (dbt, LookML, a metrics wiki, IPS templates) — as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py` against your
   schema, fix what they find (usually just `ontology/schema.tql`). See `MIGRATION.md`.
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**. The
   model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The classification crosswalks (asset class, GICS structure, FIGI) are already in the repo, so the
grouper logic works with **zero writes to your warehouse** — Ana joins them federated. See
`ontology/notes/terminology-join-pattern.md`.

## Default model / dialect

Authored against a generic **custody + portfolio-accounting** model (join keys `client_id` /
`account_id` / `security_id`), ANSI SQL. The semantic layer is fully separated from the physical
mapping: **every physical table name lives in `ontology/schema.tql`** and surfaces reference logical
`${name}` backings — so re-pointing to your warehouse is one file plus the `MIGRATION.md` checklist.

> **Status:** v1 — **validated on a synthetic wealth warehouse (Databricks, 2026-06-17)**: 7/9
> governed surfaces run with pinned, internally-consistent values; 2 surfaces hit genuine dataset
> gaps (no benchmark-return series; undated closures), not ontology bugs. Golden values in
> `validation/golden-queries.md`; the exact `dim_*`/`fact_*` mapping in `validation/schema-mapping.md`.
> The shipped `schema.tql` keeps the generic template; repoint per `MIGRATION.md`.

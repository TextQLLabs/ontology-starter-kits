# Insurance Ontology (P&C + Life)

A **document of expertise** for P&C / carrier insurance data — the entity vocabulary, governed
metric definitions, NAIC/peril classification, PII & fair-pricing governance, and the hard-won
*known failure modes* of working with policyholders, policies, coverage, premium, claims, reserves,
loss ratios, frequency/severity, retention, and production.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (loss-ratio/reserving parity, underwriting/pricing, or claims ops) — you just confirm or redirect
> — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. **Pointing it at your own warehouse?** [`MIGRATION.md`](MIGRATION.md) is the re-point
> checklist. For a deep technical tour, see [`DEEP_DIVE.md`](DEEP_DIVE.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy (written vs. earned premium,
case-incurred vs. ultimate, accident vs. calendar year), and why each metric is shaped the way it
is. The `.tql` files are the **governed metric layer you grow into** — one file type among many, not
where you start. When you connect the repo to Ana, Ana reads all of it as context and proposes its
own additions back as git commits you review — a **malleable, self-maintaining semantic layer** (see
`NORTH_STAR.md` → *Why this works*), not a static template.

> 🧭 **Scope.** This is **Insurance (P&C-leaning, life/health-extensible)** specifically — a
> policy/claims book of record. It is a **sibling** of the *Banking & Payments*, *Wealth & Asset
> Management*, and *Healthcare* starters, not a catch-all "FinServ" model: a deposit/loan spine or a
> portfolio/AUM spine is a different ontology. Same six-layer framework, different spine.

> 🔒 **No customer data.** Built from public standards + a generic reference model. Ships only
> free/public classification (NAIC lines, a peril taxonomy, FIPS/ISO); licensed systems (ISO peril/
> cause-of-loss codes, PCS catastrophe codes) are modeled **structurally** and sourced from the
> customer's licensed feed. See `LICENSING.md`. Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Policyholder, Policy, Coverage, Premium (earned), Claim, Claim transaction, Producer. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: earned premium, loss ratio, combined ratio, claim frequency, claim severity, reserve position, retention rate, new business, policies in force. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | NAIC line-of-business + peril/cause-of-loss taxonomy + geography — as dimensions, filters & seeds. |
| **4 — Governance** | `ontology/notes/governance-pii.md`, `config/org_context.md` | PII, small-cell suppression, fair-pricing/redlining, medical-claim sensitivity, reserve MNPI. |
| **5 — Decision records** | `ontology/notes/` | Loss-ratio (incurred/earned/accident-year), written-vs-earned, case-vs-IBNR reserves, frequency×severity, grain, identity, glossary. |
| **6 — Validation** | `validation/` | `validate_tql.py` (surfaces checked vs information_schema + compiled), golden queries, dry-run prompt. |

`STANDARDS.md` maps the model to ACORD / NAIC / FIBO; `SOURCES.md` cites every source.

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (policy admin / claims / actuarial; read-only is enough).
   Point Ana at any existing context you have too (dbt, a rating manual, the reserving workbook) —
   as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py` against
   your schema, fix what they find (usually just `ontology/schema.tql`). See `MIGRATION.md`.
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

## Default model / dialect
Authored against a generic **policy-admin + claims** model (keys `policy_id` / `policyholder_id` /
`claim_id`), ANSI/Spark-portable SQL. The semantic layer is fully separated from the physical
mapping: **every physical table name lives in `ontology/schema.tql`** and surfaces reference logical
`${name}` backings — so re-pointing is one file plus the `MIGRATION.md` checklist.

> **Status:** v1 — **validated on a synthetic P&C carrier warehouse (Databricks, 2026-06-18)**: all
> 9 governed surfaces run with pinned, internally-consistent values (loss ratio 0.547, combined
> 0.797, frequency/severity/reserves/retention tie out). Golden values in
> `validation/golden-queries.md`; mapping + deterministic generation in
> `validation/schema-mapping.md`. The shipped `schema.tql` keeps the generic template.

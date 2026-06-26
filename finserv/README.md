# Financial Services Ontology

A **document of expertise** for banking and financial-services data — the entity vocabulary,
governed metric definitions, classification crosswalks, PII/MNPI governance, and the hard-won
*known failure modes* of working with customers, accounts, transactions, loans, cards, payments,
balances, margin, credit risk, and growth.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> — you just confirm or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. For a deep technical tour of everything inside, see [`DEEP_DIVE.md`](DEEP_DIVE.md).

> **Scope.** This starter defaults to **retail + commercial banking, payments, and lending** —
> the broadest, most universal FinServ core. The same six-layer pattern extends to **insurance,
> capital markets, and wealth/asset management**; see `STANDARDS.md` for how to branch into those.

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy, and why each metric is
shaped the way it is. The `.tql` files are the **governed metric layer you grow into** — one file
type among many, not where you start. When you connect the repo to Ana, Ana reads all of it as
context and proposes its own additions back as git commits you review — a **malleable, self-
maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*), not a static template.

> ⚠️ **Code-system scope.** Ships **free / public** classification systems (MCC merchant
> categories, NAICS industry codes, ISO 4217 currency, ISO 3166 country, GLEIF LEI) — so the
> reference layer is yours to keep and extend. Licensed systems (GICS, CUSIP/ISIN, rating-agency
> scales) are modeled **structurally** and joined to your licensed copy. See `LICENSING.md`.

> 🔒 **No customer data.** Built entirely from publicly available standards (card-network MCC / US
> Census NAICS / ISO / GLEIF). It contains no customer data — and connecting it never uses your data
> to build or improve the template. When connected it runs **read-only**, and each customer's
> adaptations live in their own repo, never back in this template.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Customer, Account, Transaction, Loan, Card, Payment, Merchant, Product. |
| **2 — Metrics** | `ontology/queries/` | Governed surfaces: deposit balances, net interest margin, delinquency, charge-offs, attrition, cross-sell, transaction volume, fraud rate. |
| **3 — Reference / classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | MCC & NAICS hierarchies + delinquency buckets / CECL stages as dimensions, filters & crosswalks. |
| **4 — Governance & PII** | `ontology/notes/governance-pii.md`, `config/org_context.md` | GLBA, PCI-DSS (PAN masking), BSA/AML, fair-lending (ECOA), need-to-know. |
| **5 — Decision records** | `ontology/notes/` | Why each metric is defined the way it is; the definitional choices. |
| **6 — Validation** | `validation/` | Golden queries + the dry-run playbook. |

`STANDARDS.md` maps the model to the industry standards it aligns with (FIBO, BIAN, ISO 20022).

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your data warehouse** — read-only is enough. Point Ana at any existing context you
   have too (dbt, LookML, a metrics wiki, the regulatory-reporting spec) — as corpus, not migration.
3. **Validate before you trust** — run `validation/dry-run-prompt.md` against your schema and fix
   what it finds (usually just the backings in `ontology/schema.tql`).
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The MCC/NAICS reference crosswalks live in the repo, so classification logic works with **no
writes to your warehouse** — Ana joins them in its Python sandbox. See
`ontology/notes/terminology-join-pattern.md`.

## Default connector / dialect

Authored **Redshift-first** against a generic core-banking model (join key `customer_id` /
`account_id`), with BigQuery equivalents noted inline. Repoint the table backings in
`ontology/schema.tql` to your tables; the metric logic stays put.

> **Status:** **validated (synthetic core-banking warehouse via fde-workbench MCP, 2026-06-12)** —
> schema discovered, backings repointed, all 8 governed metrics executed and pinned agent-only
> (`run_eval_set` 8/8; invariants pass; `diff_vs_target` regression 8/8 at tolerance 0.0001).
> ⚠️ The pinned golden values in `validation/golden-queries.md` are **demo-warehouse values** —
> they prove the loop, not a customer's numbers. **Per-customer revalidation still uses
> `validation/dry-run-prompt.md`.**

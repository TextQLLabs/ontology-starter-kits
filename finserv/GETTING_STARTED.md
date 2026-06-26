# Getting Started

This guide takes you from *"I have this ontology repo and nothing else"* to *"I'm asking Ana
governed questions about my own data"* — mostly without leaving the Ana chat window.

The whole idea: **you talk to Ana, Ana does the work.** You connect a few things once, then
everything else — exploring your data, validating the model, customizing metrics — happens by
asking Ana in plain English.

---

## What this is

An **ontology** is a shared definition of how your organization thinks about its data: the business
objects (customers, accounts, transactions, loans), the metrics (deposit balances, net interest
margin, delinquency, fraud), and the rules (how a merchant category is classified, who can see
what). It's **just files** (Markdown + `.tql`) in a git repo.

When you connect that repo to Ana, **Ana reads it and treats it as ground truth.** Ask "what's our
30-day delinquency rate?" and instead of guessing, Ana uses the governed definition and writes the
exact, consistent SQL every time.

## Why it matters for financial-services teams

- **Raw codes are unusable.** A 4-digit MCC on every transaction means nothing on its own — this
  ontology maps them into spend categories (dining, travel, fuel), and industries via NAICS, so Ana
  groups them consistently.
- **Everyone gets the same number.** Delinquency, NIM, and churn can each be computed several ways;
  the ontology pins one governed definition, so Risk, Finance, and the line of business stop
  disagreeing.
- **Compliance is the default.** PII/PCI masking (card PANs to last 4), GLBA need-to-know, BSA/AML
  gating, and fair-lending (ECOA) guardrails are on by default.

---

## Setup: two connections, then you're in Ana

### 1. Connect the ontology repo to Ana

In TextQL, add a **Git connector** and point it at this repo. Ana now has the entire model — every
metric definition, every note, every classification rule — as a reference it reads on demand.

### 2. Connect your data warehouse

Add the connector for the warehouse holding your core-banking / transaction / loan data (Redshift,
BigQuery, Snowflake, …). **Read-only is enough.**

### 3. (Optional) Bring in your own documents

Policies, metric definitions, product specs, risk methodologies — upload them in chat, or connect
Google Drive / SharePoint. Ana reads them alongside the ontology and can fold them into the model.

---

## Use it: just ask Ana

### 4. Let Ana validate the model against your data

Have Ana check that the ontology's assumptions match your tables — no SQL from you:

> **You:** *"Look at the ontology repo, then inspect my warehouse. Pull the information schema for my
> core-banking tables and tell me where the ontology's expected table and column names don't match
> what I actually have. Propose the exact changes to `ontology/schema.tql`."*

Ana diffs your schema against the ontology and hands you a precise fix list; say *"make those changes
and open a PR"* and it does. A ready-made version is in `validation/dry-run-prompt.md`.

### 5. Classification — already included, nothing to load

The MCC (merchant category) and NAICS (industry) crosswalks **ship inside this repo**. When a
question needs them, **Ana joins them in its Python sandbox against a read-only pull of your data** —
so your warehouse stays untouched: no schema, no load, no writes. Spend-category and industry
questions just work once the repo is connected. (`ontology/notes/terminology-join-pattern.md`.)

### 6. Start asking questions

> *"What's our 30-day delinquency rate this quarter, dollar-weighted?"*
> *"Show deposit balance growth by region."*
> *"Break card spend down by merchant category."*
> *"Which customers are single-product vs multi-product?"*

Ana names the governed definition it used and shows the SQL — every answer is traceable.

---

## Customize it — by talking to Ana

- **Adjust a definition:** *"We report delinquency on accounts, not dollars. Update the governed
  default and open a PR."*
- **Add a classification:** *"Map our internal product codes to families and add it to the product
  dimension."*
- **Fold in a document:** upload your charge-off policy and say *"update the charge-off note and
  surface to match."*
- **Add a metric:** *"Create a governed surface for net new accounts per month."*

Ana makes a **targeted edit and opens a pull request** — small, reviewable, yours.

---

## Where to look next
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/notes/classification.md`** — how MCC/NAICS resolve (the core idea).
- **`ontology/notes/governance-pii.md`** — the PII/PCI/fair-lending rules that stay on by default.
- **`STANDARDS.md`** — how this maps to FIBO/BIAN/ISO 20022, and how to branch to insurance /
  capital markets / wealth.
- **`LICENSING.md`** — what's bundled vs. fetched with your own license.

**Want a hand?** A TextQL FDE can sit with your team for a half-day and have you running governed
questions against your own data by the end.

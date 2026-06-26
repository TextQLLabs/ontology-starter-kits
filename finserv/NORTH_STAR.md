# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to banking, point it at your warehouse, and ship.
That is the same mistake as building a rigid semantic layer in a BI tool, just faster to
make: you bake in decisions before you know which questions actually matter, and you end
up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the PII/MNPI governance, the [known failure modes](#known-failure-modes), the
classification crosswalks (MCC, NAICS) — exists so that **Ana can read it as context** and
so that *you* start a conversation already knowing where this domain gets hard. It is a
warm start, not a finished model.

The model you actually ship is the one **you and Ana build against real questions**, in
your warehouse, committed to git as you go. This repo is the corpus you start from.

**And you won't fill anything out.** There's no questionnaire, no menu to pick from, no
homework. Ana does the work: it scans the data you've connected, proposes your North Star
and the use case that fits, and you confirm or redirect. Start there.

## Let Ana tailor this to you (the actual first step)

Connect your data and any context you have (dbt models, dashboards, docs) to a thread,
then paste this to Ana:

```
Look at the data connected to this thread and any context I've attached (dbt models, dashboards, docs). Based on what you actually see — not assumptions:
1. Summarize in 3-4 lines what we have: the key tables, the grain, and the domains it covers.
2. Ask me 5-7 sharp scoping questions to pin down what we're really doing — who will use this, what decision it changes on Monday morning, which use case fits, what "working" looks like in 30 days, and where our data is messiest. A few at a time, not all at once.
3. From my answers plus the data, recommend the use case that fits and draft our North Star: one short paragraph on what this ontology is for, plus the 6-8 questions it must answer in 30 days.
4. Save it as north_star.md in the ontology and propose it as a reviewed change, so every later step builds toward it.
```

That's the whole flow: **Ana scans → proposes a North Star → asks only what it can't infer
from the data → you confirm or redirect.** It takes minutes, not a survey, and it produces a
North Star grounded in *your* tables rather than a generic template. Everything else in this
repo exists to make that proposal sharper and to give you the vocabulary to refine it.

## What a North Star looks like (examples to spark yours)

Most banking / financial-services teams land on a North Star adjacent to one of the three
below. These are **common examples, not a menu to pick from** — yours might be one of these,
a blend, or something next to them. Ana drafts yours from your data; the value of reading
these is the "lead with" hints, which tell you which surfaces, terminology, and governance
in this repo become relevant once your North Star is set.

### A. Risk & regulatory reporting parity — "match the credit numbers the board already trusts"
**For:** credit-risk and finance teams who already report delinquency, charge-offs, and
provisioning, and want Ana to answer in natural language *and reconcile to the numbers in
the board pack and regulatory filings.*
**Lead with:** `queries/delinquency_rate.tql`, `queries/charge_off_rate.tql`; the decision
records `notes/delinquency-definition.md` (dollar-weighted, 30+ DPD default) and the
CECL/IFRS-9 staging logic in `notes/classification.md`; reconcile against a pinned number
in `validation/golden-queries.md`.
**The win:** the first time Ana hits the exact dollar-weighted 30+ DPD rate the risk
committee expects, you have trust.
**Failure mode to avoid:** quoting an account-count rate when the board reports
dollar-weighted, or a 90+ number against a 30+ benchmark — same word, different number,
trust gone on day one. Govern the basis and threshold; reconcile *first*, govern *second*.

### B. Deposit & relationship profitability — "see balances, margin, and depth without a ticket"
**For:** treasury, finance, and retail-banking teams managing deposit balances, net
interest margin, cross-sell, and customer retention.
**Lead with:** `queries/deposit_balance.tql` (average-daily-balance default),
`queries/net_interest_margin.tql`, `queries/products_per_customer.tql`,
`queries/customer_attrition.tql`; the decision records `notes/balance-definition.md`,
`notes/nim-definition.md`, and `notes/churn-definition.md`.
**The win:** a deposit, margin, and relationship-depth view the desk can pull every
morning, with the ADB vs. point-in-time choice and the earning-assets scope made explicit.
**Failure mode to avoid:** reporting a point-in-time snapshot where the convention is
average daily balance (they will not reconcile), or quietly changing what's in the NIM
denominator. Pin the basis; document what's in "earning assets."

### C. Payments, card & fraud monitoring — "watch spend and fraud, classified the right way"
**For:** payments, card, and financial-crime teams monitoring transaction volume, spend
mix, and confirmed-fraud rates.
**Lead with:** `queries/transaction_volume.tql`, `queries/fraud_rate.tql`; the MCC/NAICS
classification logic in `notes/classification.md` and `dimensions/merchant.tql` /
`filters/transaction.tql`; the federated-join pattern in `notes/terminology-join-pattern.md`.
**The win:** spend volume by category and a confirmed-fraud rate (count and dollar, with
bps) that classifies merchants through MCC instead of guessing from free-text names.
**Failure mode to avoid:** classifying spend or industry from merchant-name strings (it's
wrong and unauditable), or conflating *flagged* with *confirmed* fraud. Classify through
the code sets; govern what "fraud" counts.

*(Other common ones: liquidity/funding, capital & Basel asset classes, AML transaction
monitoring. Same idea — name it, then lead with the surfaces that serve it; add the Basel
and securities layers from `notes/code-systems-overview.md` when needed.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Loan delinquency as of a date, dollar-weighted at 30+ DPD, with paid-off/charged-off
  loans correctly out of the denominator. → `delinquency_rate.tql`
- Net charge-off rate for a period, annualized, with recoveries handled the right way. →
  `charge_off_rate.tql`
- Total deposit balances on an average-daily-balance basis, trended, with the ADB vs.
  point-in-time choice made explicit. → `deposit_balance.tql`
- Net interest margin for a period, decomposed into interest income vs. expense, with
  "earning assets" defined. → `net_interest_margin.tql`
- Average product families per customer and the share holding ≥2 — cross-sell counted by
  family, not raw accounts. → `products_per_customer.tql`
- Customer attrition for a period (closed or inactive basis), at customer grain. →
  `customer_attrition.tql`
- Transaction volume and spend by category, classified through MCC instead of merchant
  free-text. → `transaction_volume.tql`, `dimensions/merchant.tql`
- Confirmed-fraud rate by count and in bps — *confirmed*, not flagged-for-review. →
  `fraud_rate.tql`
- Any metric above, stratified by segment / product / geography, with small-cell
  suppression and no protected-class proxies. → `notes/governance-pii.md`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, LookML, a metrics wiki, the
regulatory-reporting spec, the spreadsheet where someone defined "active customer."
**Point Ana at all of it as additional context.** You are not migrating it into a rigid
schema; you are giving Ana more to read. This repo + your existing definitions together
are the starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover, Ana explores the frontier, answers,
and **proposes a write-back** — a new metric, a discovered join, a corrected filter — as a
git commit you review. Over time the model gets more complete and exploration shrinks
toward a "novelty floor" instead of being re-paid on every question. (This is the
[*malleable semantic layer*](#why-this-works) idea — discovery paid once, amortized across
every future question, with git provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana proposes**
via normal git review. High-stakes definitions (anything in `governance-pii.md` scope, or
core financial metrics — which fall under SOX change control) go through human review
before merge — see `STANDARDS.md`.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| Balance: point-in-time vs. average daily | Deposit/NIM numbers that don't reconcile | `notes/balance-definition.md` |
| NIM: what's in "earning assets" + accrual basis | Materially wrong margin | `notes/nim-definition.md` |
| Delinquency: dollar vs. account, DPD threshold | Same word, different rate | `notes/delinquency-definition.md` |
| Churn: closed vs. inactive, customer vs. account grain | Attrition that can't be agreed | `notes/churn-definition.md` |
| Classifying merchant/industry from free text | Wrong, unauditable spend/sector cuts | `notes/classification.md` |
| Code-system tuple (MCC / NAICS / licensed GICS, CUSIP) | Mismatched groupers, license gaps | `notes/code-systems-overview.md` |
| PII / PAN / MNPI exposure & fair-lending proxies | Compliance breach, ECOA violation | `notes/governance-pii.md` |

Lead a stakeholder conversation with these and you are immediately the most credible
person in the room. That is what this repo is *for*.

## Why this works

The approach behind this repo is documented in TextQL's research:
**"Malleability Is All You Need: A Self-Maintaining Semantic Layer for Data Agents"**
(Baumstark, Tomitsuka, Ma — VLDB 2026). The short version: agents that re-discover a
warehouse on every question pay an "amnesia tax" — most of their tokens go to rediscovery,
results aren't reproducible, and nothing carries across engines. A version-controlled,
agent-writable semantic layer inverts that: read what's known → explore only the frontier
→ answer → commit. The measured result is a ~30% token reduction and a model that gets
*cheaper and more reliable* the more it's used.

This repo is a head start on that layer for financial services — not a substitute for
building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

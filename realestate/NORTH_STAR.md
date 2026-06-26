# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to real estate, point it at your warehouse, and
ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the fair-housing & tenant-PII governance, the [known failure modes](#known-failure-modes),
the glossary, the property/charge/market classification — exists so that **Ana can read it
as context** and so that *you* start a conversation already knowing where this domain gets
hard. It is a warm start, not a finished model.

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

Most real-estate / property-operations teams land on a North Star adjacent to one of the three
below. These are **common examples, not a menu to pick from** — yours might be one of these, a
blend, or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, terminology, and governance in this repo become
relevant once your North Star is set.

### A. Portfolio / asset reporting parity — "match the asset-management numbers we already trust"
**For:** asset management, fund reporting, and finance teams who already produce NOI and occupancy
reporting, and want Ana to answer in natural language *and reconcile to the numbers they know.*
**Lead with:** `queries/noi.tql`, `occupancy_rate.tql`, `operating_expense_ratio.tql`; the reasoning
in `notes/noi-definition.md` and `notes/occupancy-rent.md`; and `validation/golden-queries.md`
(reconcile against a number someone already trusts).
**The win:** the first time Ana returns the exact property-level NOI the asset manager expected —
with the above-the-line / below-the-line split stated explicitly — you have trust.
**Failure mode to avoid:** folding debt service, capex, or depreciation into NOI (it's an *operating*
result), or mixing physical occupancy with economic occupancy. Reconcile *first*, govern *second*.

### B. Revenue & collections — "see what we billed, what we actually collected, and what's at risk"
**For:** property accounting, revenue, and credit teams managing the rent roll, cash collection, and
arrears.
**Lead with:** `queries/rent_roll.tql`, `collections_rate.tql`, `delinquency_rate.tql`; the
billed-vs-collected and arrears reasoning in `notes/collections.md` and the in-force-at-a-date logic
in `notes/occupancy-rent.md`.
**The win:** an in-place rent roll that ties to the ledger, with collections rate and past-due
outstanding stated *as-of the reporting date* — so revenue, ops, and asset management stop
disagreeing on "what we're owed."
**Failure mode to avoid:** treating billed as collected (the rent roll is contractual; the ledger is
cash), or computing delinquency without anchoring to the due date and reporting date. Govern the
*basis* and the *as-of*.

### C. Operations & leasing — "stay ahead of rollover, retention, and the maintenance backlog"
**For:** operations, leasing, and property-management teams managing expirations, renewals, and the
work-order queue.
**Lead with:** `queries/work_order_resolution.tql`, `lease_expirations.tql`, `renewal_rate.tql`; the
leasing and operations reasoning in `notes/leasing.md` and `notes/operations.md`.
**The win:** a rollover-exposure window (count *and* rent of expiring leases) paired with the renewal
rate and the open work-order backlog — so the team acts on the re-leasing risk before it shows up in
occupancy.
**Failure mode to avoid:** counting renewals against the wrong base (leases up for renewal, not all
active leases), or running any leasing / pricing / screening cut on protected-class tenant attributes
— that is **Fair Housing Act** regulated. Read `notes/governance-pii-fairhousing.md` before any
tenant-facing cut.

*(Other common ones: market/sector concentration — lead with `dimensions/property.tql` and
`dimensions/geography.tql`; owner/fund segregated reporting — lead with the `owner` dimension and
`notes/governance-pii-fairhousing.md`. Same idea — Ana drafts this from your data; you refine it,
then lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Physical occupancy for a sector or market, with down/offline units correctly excluded from the
  denominator. → `occupancy_rate.tql`
- The in-place rent roll (monthly + annualized) for leases in force at the reporting date. →
  `rent_roll.tql`, `notes/occupancy-rent.md`
- Collections rate (collected / billed) over a window, and past-due outstanding as-of the reporting
  date. → `collections_rate.tql`, `delinquency_rate.tql`
- Property-level NOI and NOI margin — operating result only, debt/capex/depreciation excluded. →
  `noi.tql`, `notes/noi-definition.md`
- Operating-expense ratio as the cost-efficiency complement to NOI margin (opex_ratio + noi_margin ≈ 1).
  → `operating_expense_ratio.tql`
- Lease rollover exposure: count and rent of active leases expiring in a window, by property type. →
  `lease_expirations.tql`
- Renewal / retention rate, weighted by lease count *or* by rent (dollar retention). →
  `renewal_rate.tql`
- The maintenance backlog: open work orders, average resolution days, and total cost over a window. →
  `work_order_resolution.tql`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, the asset-management reporting workbook,
a rent-roll export, the spreadsheet where someone defined "occupied." **Point Ana at all of it as
additional context.** You are not migrating it into a rigid schema; you are giving Ana more to read.
This repo + your existing definitions together are the starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover — your economic-occupancy fact, your loss-to-lease
calculation, your CAM-reconciliation logic — Ana explores the frontier, answers, and **proposes a
write-back** as a git commit you review: a new surface, a discovered join, a corrected basis. Over
time the model gets more complete and exploration shrinks toward a "novelty floor" instead of being
re-paid on every question. (This is the [*malleable semantic layer*](#why-this-works) idea —
discovery paid once, amortized across every future question, with git provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana proposes** via
normal git review. High-stakes definitions (anything in `governance-pii-fairhousing.md` scope —
fair housing, tenant PII, owner/fund segregation — or the core NOI/occupancy surfaces) go through
human review before merge.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| Lease vs. ledger vs. property-financial grain | Counts fan out; rent roll mixed with cash | `notes/glossary.md` |
| Unit status: point-in-time vs. period | Occupancy that doesn't match any as-of | `notes/occupancy-rent.md` |
| Billed vs. collected | Rent roll mistaken for cash received | `notes/collections.md` |
| Physical vs. economic occupancy | Two different numbers, silently swapped | `notes/occupancy-rent.md` |
| Which expenses count in NOI | Debt/capex/depreciation folded into an operating result | `notes/noi-definition.md` |
| Fair housing & tenant PII | Protected-class cuts; name/SSN exposure | `notes/governance-pii-fairhousing.md` |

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

This repo is a head start on that layer for real estate — not a substitute for building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

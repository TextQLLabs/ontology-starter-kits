# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to wealth/asset management, point it at your
custody warehouse, and ship. That is the same mistake as building a rigid semantic layer
in a BI tool, just faster to make: you bake in decisions before you know which questions
actually matter, and you end up with a model that is 10% useful and 90% noise that nobody
trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the MNPI/PII governance, the [known failure modes](#known-failure-modes), the
glossary, the classification crosswalks — exists so that **Ana can read it as context**
and so that *you* start a conversation already knowing where this domain gets hard. It is
a warm start, not a finished model.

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

Most wealth / asset-management teams land on a North Star adjacent to one of the three below.
These are **common examples, not a menu to pick from** — yours might be one of these, a blend,
or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, classification, and governance in this repo
become relevant once your North Star is set.

### A. BI parity — "match the AUM, flows, and book numbers we already report"
**For:** finance, COO, and sales-ops teams who already have custody / portfolio-accounting
reports and want Ana to answer in natural language *and reconcile to the numbers they know.*
**Lead with:** `queries/aum.tql`, `net_flows.tql`, `advisor_book.tql`, `effective_fee_rate.tql`;
`validation/golden-queries.md` (reconcile against a number someone already trusts).
**The win:** the first time Ana hits the exact firm AUM and net-flows the COO expected — to
the dollar — you have trust.
**Failure mode to avoid:** redefining a metric a hair differently than their existing report
(point-in-time vs. average-12m AUM, AUM vs. AUA/AUS, which mandates count) and eroding trust
on day one. Reconcile *first*, govern *second* — see `notes/aum-definition.md`.

### B. Portfolio risk & concentration — "find the exposure before it finds us"
**For:** risk, compliance, and CIO-office teams managing single-position / single-issuer
concentration, allocation drift, and benchmark-relative performance.
**Lead with:** `queries/concentration_risk.tql`, `asset_allocation.tql`,
`benchmark_relative_return.tql`; the classification layer (`notes/asset-classification.md`,
`dimensions/asset_class.tql`, `dimensions/sector.tql`) and `notes/concentration-definition.md`.
**The win:** a breach list — accounts over the house concentration limit, with the weight and
the as-of date visible and defensible — that a risk officer can act on.
**Failure mode to avoid:** a concentration threshold that silently miscomputes. This kit
carries a real scar here (`notes/grain.md` + the `concentration_risk.tql` header + the golden
file): a bare `DECIMAL` cast is `DECIMAL(10,0)` on Spark, which rounded the `0.10` threshold to
`0` and flagged *every* holding. Govern the *definition* (threshold, look-through, denominator),
not a guess — and pin the number in golden queries so the next regression is caught.

### C. Household / relationship rollup & suitability — "report at the relationship, not the account"
**For:** wealth-management and advisory teams who segment, bill, and review at the
**household/relationship** level, and who feed suitability / best-interest reviews.
**Lead with:** `queries/advisor_book.tql`, `client_attrition.tql`, `aum.tql` (by segment);
`notes/identity-resolution.md` (the `household_grain` resolution layer in `schema.tql`),
`notes/governance-mnpi-pii.md` (suitability, MNPI, small-cell suppression).
**The win:** AUM, flows, and attrition rolled up to the *resolved* household — counted once,
across custodians — so segmentation and book reviews are trustworthy.
**Failure mode to avoid:** counting on a raw custodian `client_id` and double-counting the same
investor who appears under several ids (post-M&A books, joint/trust accounts, multi-custodian).
Resolve identity *before* you count — the governance here exists because regulators and clients
both ask you to show your work.

*(Other common ones: organic-growth / net-new-money analytics, fee-economics / revenue-quality,
GIPS-aligned performance reporting. Same idea — Ana drafts this from your data; you refine it,
then lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Firm-wide AUM as of a date, and the *average* AUM over a period (the billing/KPI basis) —
  point-in-time vs. average decided, not guessed. → `aum.tql`
- Net flows (net new money) for a period, decomposed into gross inflows vs. outflows, with
  market movement excluded. → `net_flows.tql`
- Time-weighted return for a book over a period, kept distinct from the money-weighted return
  of what *this client's* dollars actually did. → `time_weighted_return.tql`
- Active return vs. a benchmark, with the benchmark matched to the mandate and cadences
  aligned. → `benchmark_relative_return.tql`
- Holdings or accounts over the house concentration limit right now, with the weight and as-of
  date visible and defensible. → `concentration_risk.tql`
- Asset-class and GICS-sector allocation of a book, filtered to one as-of date so AUM doesn't
  multiply. → `asset_allocation.tql`
- AUM, account count, and client count per advisor — the book of business. → `advisor_book.tql`
- AUM, flows, and attrition rolled up to the *resolved* household, counted once across
  custodians. → `advisor_book.tql` + `client_attrition.tql` + `notes/identity-resolution.md`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, LookML, a metrics wiki, the IPS
templates, the spreadsheet where someone defined "managed AUM." **Point Ana at all of it as
additional context.** You are not migrating it into a rigid schema; you are giving Ana more to
read. This repo + your existing definitions together are the starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and then
start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover, Ana explores the frontier, answers, and
**proposes a write-back** — a new metric, a discovered join, a corrected filter — as a git
commit you review. Over time the model gets more complete and exploration shrinks toward a
"novelty floor" instead of being re-paid on every question. (This is the
[*malleable semantic layer*](#why-this-works) idea — discovery paid once, amortized across every
future question, with git provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North Star,
seed it with this corpus, start asking real questions, and ratify what Ana proposes** via normal
git review. High-stakes definitions (anything in `governance-mnpi-pii.md` scope, or core metrics
like AUM and return) go through human review before merge — see `STANDARDS.md`.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| Position snapshot vs. series | Summing every snapshot multiplies AUM | `notes/grain.md` |
| Identity / householding | One investor counted as many; wrong relationship rollup | `notes/identity-resolution.md` |
| Concentration threshold precision | `DECIMAL(10,0)` rounds `0.10`→`0`, flags every holding | `notes/concentration-definition.md` + `concentration_risk.tql` |
| TWR vs. MWR | Mixing manager skill with the client's dollar experience | `notes/return-definition.md` |
| Point-in-time vs. average AUM | KPI/billing basis disagrees with the snapshot | `notes/aum-definition.md` |
| The security-identifier tuple (id + system + version) | CUSIP/ISIN/FIGI mismatches, wrong joins | `notes/coding-tuple.md` |
| Asset-class / GICS look-through & version | A fund hides its underlying exposure; revised taxonomies | `notes/asset-classification.md` |
| MNPI / information barriers | Position-level surfaces become a side channel | `notes/governance-mnpi-pii.md` |

Lead a stakeholder conversation with these and you are immediately the most credible person in
the room. That is what this repo is *for*.

## Why this works

The approach behind this repo is documented in TextQL's research:
**"Malleability Is All You Need: A Self-Maintaining Semantic Layer for Data Agents"**
(Baumstark, Tomitsuka, Ma — VLDB 2026). The short version: agents that re-discover a warehouse on
every question pay an "amnesia tax" — most of their tokens go to rediscovery, results aren't
reproducible, and nothing carries across engines. A version-controlled, agent-writable semantic
layer inverts that: read what's known → explore only the frontier → answer → commit. The measured
result is a ~30% token reduction and a model that gets *cheaper and more reliable* the more it's
used.

This repo is a head start on that layer for wealth & asset management — not a substitute for
building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

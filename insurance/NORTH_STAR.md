# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to insurance, point it at your warehouse, and
ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the PII/fair-pricing governance, the [known failure modes](#known-failure-modes),
the glossary, the NAIC/peril classification — exists so that **Ana can read it as
context** and so that *you* start a conversation already knowing where this domain gets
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

Most P&C / carrier teams land on a North Star adjacent to one of the three below. These are
**common examples, not a menu to pick from** — yours might be one of these, a blend, or
something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, terminology, and governance in this repo
become relevant once your North Star is set.

### A. Loss-ratio & reserving parity — "match the actuarial numbers we already trust"
**For:** actuarial, reserving, and finance teams who already produce loss ratios and
reserve positions, and want Ana to answer in natural language *and reconcile to the
numbers they know.*
**Lead with:** `queries/loss_ratio.tql`, `combined_ratio.tql`, `reserve_position.tql`;
the reasoning in `notes/loss-ratio-definition.md` and `notes/reserve-definition.md`; and
`validation/golden-queries.md` (reconcile against a number someone already trusts — the
synthetic book pins loss ratio **0.5469**, combined **0.7969**).
**The win:** the first time Ana returns the exact accident-year loss ratio the actuary
expected — stated *incurred / earned / accident-year, by LOB* — you have trust.
**Failure mode to avoid:** quoting a loss ratio on the wrong basis (paid instead of
incurred, written instead of earned premium, calendar instead of accident year) and
eroding trust on day one. Reconcile *first*, govern *second*.

### B. Underwriting & pricing — "see frequency and severity before the loss ratio does"
**For:** underwriting, pricing, and product teams managing rate adequacy and the mix of
the book.
**Lead with:** `queries/claim_frequency.tql`, `claim_severity.tql`; the
frequency × severity ≈ pure-premium logic in `notes/frequency-severity.md`; the LOB and
peril rollups in `dimensions/line_of_business.tql` and `dimensions/peril.tql`.
**The win:** a per-LOB frequency-and-severity read that shows *which lever moved* — more
small claims vs. fewer large ones — in time to re-rate, not a blended loss ratio that
hides it.
**Failure mode to avoid:** blending severity across lines (a workers-comp claim ≠ an auto
glass claim), using policies-in-force as the exposure denominator when an earned-exposure
fact exists, or running geography/protected-class cuts that trip filed-rate and
fair-pricing rules. Govern the *exposure basis* and read `notes/governance-pii.md` §2
before any pricing-facing cut.

### C. Claims operations — "manage the open inventory and the reserve position"
**For:** claims leadership managing open-claim inventory, case reserve adequacy, and the
paid/incurred position.
**Lead with:** `queries/reserve_position.tql`, `claim_severity.tql`,
`claim_frequency.tql`; the grain discipline in `notes/grain.md`; the layered reserve
vocabulary in `notes/reserve-definition.md`.
**The win:** an honest case-incurred and reserve-ratio view of the open book (synthetic:
case **$32.3M**, paid **$12.9M**, incurred **$45.3M**, reserve ratio **0.7143**) that the
claims org can act on — with the paid/case/incurred/ultimate distinction made explicit.
**Failure mode to avoid:** treating case-incurred as ultimate, or counting
`claim_transaction` rows as claims (a claim has many transactions). The reserve note is
explicit that IBNR is *not* in raw claims — state that when reporting recent accident
periods, or the number is indefensible.

*(Other common ones: production/retention growth — lead with `policies_in_force.tql`,
`new_business_premium.tql`, `retention_rate.tql`; catastrophe & peril concentration —
lead with `dimensions/peril.tql`. Same idea — Ana drafts this from your data; you refine
it, then lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Earned premium for a line over a period, trended monthly — *never* summed off written
  premium (the ~12× inflation trap). → `earned_premium.tql`, `notes/premium-definition.md`
- Loss ratio for a line and accident year, on the right basis: incurred / earned /
  accident-year. → `loss_ratio.tql`
- Combined ratio decomposed into loss ratio + expense ratio — are we underwriting at a
  profit? → `combined_ratio.tql`
- Which lever moved — frequency or severity — for a line, in time to re-rate (not a
  blended ratio that hides it). → `claim_frequency.tql`, `claim_severity.tql`
- The open-claim reserve position: case, paid-to-date, incurred, reserve ratio, with the
  paid/case/ultimate distinction explicit. → `reserve_position.tql`
- Policy and premium (dollar-weighted) retention for a line and period. →
  `retention_rate.tql`
- Incurred losses by peril *group* (not raw cause-of-loss), and the cat vs. non-cat
  share. → `dimensions/peril.tql`
- Distinct insureds (not policies), and the multi-policy / cross-sell rate per household
  — counted on the resolved party. → `notes/identity-resolution.md`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, the actuarial reserving
workbook, a rating manual, the spreadsheet where someone defined "in force." **Point Ana
at all of it as additional context.** You are not migrating it into a rigid schema; you
are giving Ana more to read. This repo + your existing definitions together are the
starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover — your exposure fact, your reinsurance
treaty structure, your actuarial ultimate/IBNR table — Ana explores the frontier,
answers, and **proposes a write-back** as a git commit you review: a new surface, a
discovered join, a corrected basis. Over time the model gets more complete and
exploration shrinks toward a "novelty floor" instead of being re-paid on every question.
(This is the [*malleable semantic layer*](#why-this-works) idea — discovery paid once,
amortized across every future question, with git provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana
proposes** via normal git review. High-stakes definitions (anything in
`governance-pii.md` scope — fair pricing, reserve MNPI, medical-claim sensitivity — or
the core ratio surfaces) go through human review before merge — see `STANDARDS.md`.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| Written vs. earned premium | Every ratio distorted in a growing/shrinking book; ~12× inflation if summed off the earned series | `notes/premium-definition.md` |
| Policy vs. coverage vs. claim vs. transaction grain | Counts fan out and multiply | `notes/grain.md` |
| Paid vs. case-incurred vs. ultimate / IBNR | Mis-stated profitability and solvency | `notes/reserve-definition.md` |
| Accident year vs. calendar year | A different number, silently mixed | `notes/loss-ratio-definition.md` |
| Frequency without earned exposure | Biased rate; PIF ≠ exposure | `notes/frequency-severity.md` |
| Multi-policy / multi-system insured identity | One insured counted as many; broken retention | `notes/identity-resolution.md` |
| Raw cause-of-loss / free-text LOB | Wrong peril/line rollups | `notes/coding-tuple.md` |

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

This repo is a head start on that layer for insurance — not a substitute for building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to your brand, point it at your warehouse, and
ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the HCP/PII governance, the [known failure modes](#known-failure-modes), the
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

Most biopharma **commercial** teams land on a North Star adjacent to one of the three below.
These are **common examples, not a menu to pick from** — yours might be one of these, a blend,
or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, classification, and governance in this repo
become relevant once your North Star is set.

### A. Brand-performance parity — "match the Rx and revenue numbers we already report"
**For:** brand, commercial-analytics, and finance teams who already have a licensed Rx
feed and reports, and want Ana to answer in natural language *and reconcile to the numbers
they know.*
**Lead with:** `queries/rx_volume.tql`, `market_share.tql`, `sales_revenue.tql`,
`gross_to_net.tql`; the metric decision records `notes/rx-metrics.md` (TRx/NRx/NBRx) and
`notes/gross-to-net.md`; reconcile against `validation/golden-queries.md`.
**The win:** the first time Ana hits the exact NBRx share and net-sales figure the brand
lead expected, you have trust.
**Failure mode to avoid:** reporting TRx where they mean NBRx, or gross where they mean
net — and eroding trust on day one. The two each differ enough to start an argument
(GTN erosion runs 40–70%). Name the metric, basket, period, and *Rx data vintage* first;
govern second.

### B. Market access / payer — "see where coverage helps or hurts the brand"
**For:** market-access, payer-strategy, and contracting teams managing formulary position
and the gross-to-net consequences of rebate deals.
**Lead with:** `queries/formulary_access.tql` (favorable access weighted by plan lives)
and `gross_to_net.tql` *cut by channel*; the channel logic in `notes/gross-to-net.md` and
the lives-weighting trap in `notes/grain.md`.
**The win:** a favorable-access percentage by channel that ties to the contracts, with the
GTN erosion each channel carries made explicit (Medicaid/340B erode far more than
commercial).
**Failure mode to avoid:** counting plans instead of *lives* (one big plan ≠ one tiny
plan), or quoting a blended GTN that hides the channel mix. Weight by `payer_plan.lives`;
cut GTN by channel — `notes/grain.md`, `notes/gross-to-net.md`.

### C. Field-force effectiveness — "deploy the field where it actually moves scripts"
**For:** sales operations and field leadership managing targeting, call plans, and sample
spend across territories.
**Lead with:** `queries/decile_coverage.tql`, `reach_frequency.tql`, `rx_per_call.tql`,
`sample_to_script.tql`; the targeting decision record `notes/targeting.md` and the
prescriber-identity rules in `notes/identity-resolution.md`.
**The win:** a decile-coverage and reach/frequency read on the *target* list a sales ops
lead can act on, with named-prescriber detail correctly gated.
**Failure mode to avoid:** treating `rx_per_call` / `sample_to_script` as *causal* (they
are correlational response proxies — `notes/targeting.md`), or double-counting prescribers
across vendor feeds before resolving identity (`notes/identity-resolution.md`). Report
against the target list, not all HCPs; isolate lift with a proper test/control.

*(Other common ones: launch tracking, payer-pull-through, specialty-pharmacy channel
analytics. Same idea — Ana drafts this from your data; you refine it, then lead with the
surfaces that serve it. **RWE** (patient outcomes, adherence, line-of-therapy) is a
deliberate extension that reuses the sibling healthcare-claims starter's spine and HIPAA
governance rather than duplicating it — see `notes/glossary.md` and `STANDARDS.md`.
**Clinical-trials/R&D (CDISC), genomics, and medtech telemetry are out of scope** —
separate future siblings, by design.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- TRx / NRx / NBRx for a brand over a period, trended monthly — with NBRx leading and TRx
  lagging called out correctly. → `rx_volume.tql`, `notes/rx-metrics.md`
- TRx or NBRx **share** in a market basket, with the basket treated as a governed business
  call rather than a free-text guess. → `market_share.tql`, `notes/rx-metrics.md`
- Units, gross, and net sales for a brand — with gross vs net named explicitly so the
  number doesn't overstate revenue 2–3×. → `sales_revenue.tql`, `gross_to_net.tql`
- Gross-to-net erosion cut **by channel** (Medicaid / 340B vs commercial), not a blended
  number that hides the mix. → `gross_to_net.tql`, `notes/gross-to-net.md`
- Favorable formulary access weighted by **covered lives** (not plan count), by channel. →
  `formulary_access.tql`, `notes/grain.md`
- Decile coverage of high-value (8–10) prescribers and reach/frequency on the *target*
  list. → `decile_coverage.tql`, `reach_frequency.tql`, `notes/targeting.md`
- Rx-per-call and sample-to-script as directional response proxies — flagged as
  correlational, not causal. → `rx_per_call.tql`, `sample_to_script.tql`
- Any cut with named-prescriber / small-cell detail correctly gated (suppression, PDMA,
  Sunshine Act). → `notes/governance-hcp-pii.md`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. The brand plan, the IQVIA/Symphony data
dictionary, the spreadsheet where someone defined "the oncology market basket," the deck
where finance pinned the net-sales basis, the MLR-approved claims library. **Point Ana at
all of it as additional context.** You are not migrating it into a rigid schema; you are
giving Ana more to read. This repo + your existing definitions together are the starting
corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover, Ana explores the frontier, answers,
and **proposes a write-back** — a new metric, a discovered join, the market-basket
definition you just agreed on — as a git commit you review. Over time the model gets more
complete and exploration shrinks toward a "novelty floor" instead of being re-paid on
every question. (This is the [*malleable semantic layer*](#why-this-works) idea —
discovery paid once, amortized across every future question, with git provenance on every
change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana proposes**
via normal git review. High-stakes definitions (anything in `governance-hcp-pii.md` scope,
the governed Rx metric, the net-revenue basis, or the market basket) go through human
review before merge — see `ana.md` for the ORG / persona / personal change process.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| TRx vs NRx vs NBRx | Wrong demand signal; lagging vs leading | `notes/rx-metrics.md` |
| Market basket definition | Share that's meaningless or gamed | `notes/rx-metrics.md` |
| Gross vs net (gross-to-net) | Revenue overstated 2–3× | `notes/gross-to-net.md` |
| Licensed-Rx restatement | Last quarter's number changes next month | `notes/grain.md` |
| Mixed fact grains (rx vs sales vs calls) | Silent fan-out, double-counting | `notes/grain.md` |
| Formulary weighted by plans, not lives | Access % that doesn't reflect reality | `notes/grain.md` |
| Prescriber identity across vendor IDs | One HCP counted as many | `notes/identity-resolution.md` |
| Call/sample metrics read as causal | "Promotion works" that doesn't replicate | `notes/targeting.md` |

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

This repo is a head start on that layer for biopharma commercial — not a substitute for
building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

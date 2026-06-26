# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to your CTMS/EDC, point it at your warehouse, and
ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the blinding/PII governance, the [known failure modes](#known-failure-modes), the
glossary, the classification crosswalks — exists so that **Ana can read it as context**
and so that *you* start a conversation already knowing where trial operations gets hard.
It is a warm start, not a finished model.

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

Most clinical-trial-operations teams land on a North Star adjacent to one of the three below.
These are **common examples, not a menu to pick from** — yours might be one of these, a blend,
or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, terminology, and governance in this repo
become relevant once your North Star is set.

### A. Enrollment & site performance — "are we going to hit our timeline?"
**For:** clinical operations, study/program leads, and CRAs who own recruitment and
site-startup timelines, and want enrollment, screen-fail, and site parity across studies
in plain language *that reconciles to the numbers the ops dashboard already shows.*
**Lead with:** `queries/enrollment_vs_target.tql`, `screen_fail_rate.tql`,
`enrollment_rate.tql`, `site_activation.tql`; `notes/enrollment.md`; reconcile against a
number ClinOps already trusts (`validation/golden-queries.md`).
**The win:** the first time Ana hits the exact enrolled-vs-target the ops lead expected —
and answers "which sites are below velocity?" — you have trust, and a forecast.
**Failure mode to avoid:** counting "enrolled" a hair differently than their existing
report (consent vs. screened vs. randomized/first-dose), or dividing velocity by *all*
sites instead of *activated* ones. Reconcile the funnel definition *first*, govern *second*
(`notes/enrollment.md`, `notes/glossary.md`).

### B. Safety monitoring — "what is the safety/quality signal, without unblinding?"
**For:** medical monitors, pharmacovigilance ops, and QA watching AE/SAE incidence and
protocol-deviation trends across a blinded study.
**Lead with:** `queries/ae_rate.tql`, `sae_rate.tql`, `protocol_deviation_rate.tql`;
`notes/safety.md` and — read first — `notes/governance-blinding-pii.md`; the CTCAE/MedDRA
classification (`dimensions/adverse_event.tql`, `notes/coding-tuple.md`).
**The win:** an arm-agnostic AE/SAE incidence and deviation trend a monitor can act on,
with severity-vs-seriousness kept straight and blinding intact.
**Failure mode to avoid:** splitting any safety metric *by arm* and unblinding the study,
or conflating CTCAE **severity** (grade 1–5) with **seriousness** (the SAE flag). The
governance here exists precisely because these mistakes are not recoverable
(`notes/governance-blinding-pii.md` §1, `notes/safety.md`).

### C. Data quality & cleaning — "is the database getting to lock-ready?"
**For:** clinical data management leads driving query resolution and database-lock
readiness.
**Lead with:** `queries/query_aging.tql`, `discontinuation_rate.tql`;
`notes/data-management.md`; the data-cut discipline in `notes/grain.md`.
**The win:** an open-query backlog and aging view — measured to the data cut, not the
wall clock — that tells DM which sites need CRA follow-up before lock.
**Failure mode to avoid:** aging queries against `CURRENT_DATE` instead of the
`analysis_end_date` data cut, so every duration drifts; or treating the query backlog as a
measure of data *correctness* (it's a discrepancy-resolution backlog, not SDV).

*(Other common ones: cross-study pooled operations, retention/discontinuation deep-dives,
inspection-readiness reviews. Same idea — Ana drafts this from your data; you refine it, then
lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Enrolled vs. planned for a study as % of target, and which sites are furthest below their
  expectation. → `enrollment_vs_target.tql`, `enrollment_rate.tql`
- Months-to-target at current velocity — using *activated* sites and a steady-state rate, not
  a blended since-FSI average. → `enrollment_rate.tql` + `notes/enrollment.md`
- Screen-fail rate for a study and the full screened → randomized → completed funnel, each
  stage on its own denominator. → `screen_fail_rate.tql` + `notes/enrollment.md`
- AE/SAE incidence (subjects affected) *and* burden (event count), arm-agnostic, with severity
  vs. seriousness kept straight. → `ae_rate.tql`, `sae_rate.tql` + `notes/safety.md`
- The SAE incidence trend a medical monitor watches each morning — without unblinding anyone. →
  `sae_rate.tql` + `notes/governance-blinding-pii.md`
- Protocol-deviation rate and the major-deviation share, with sites whose deviation rate is
  rising. → `protocol_deviation_rate.tql`
- The open-query backlog and aging view — measured to the *data cut*, not the wall clock — so
  DM knows which sites to chase before lock. → `query_aging.tql` + `notes/data-management.md`
- Any subject count stratified by site or region, suppressed below the small-cell threshold and
  never split by treatment arm. → `notes/governance-blinding-pii.md`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. The SDTM mapping spec, the EDC edit-check
library, a study-startup tracker, the SAP, the spreadsheet where someone defined "enrolled"
for this protocol. **Point Ana at all of it as additional context.** You are not migrating
it into a rigid schema; you are giving Ana more to read. This repo + your existing
definitions together are the starting corpus.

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
via normal git review. High-stakes definitions (anything in `governance-blinding-pii.md`
scope — blinding, PII, the safety-reporting boundary — or core metrics) go through human
review before merge — see `STANDARDS.md`.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| Subject vs. visit/event grain (fan-out) | One subject counted as many; inflated rates | `notes/grain.md` |
| Screened vs. enrolled vs. randomized | Wrong recruitment denominator | `notes/enrollment.md` |
| Splitting any metric by treatment arm | Unblinding a blinded study | `notes/governance-blinding-pii.md` |
| Severity (CTCAE grade) vs. seriousness (SAE) | Mislabeled safety signal | `notes/safety.md` |
| Subject identity across EDC / IRT / USUBJID | Double-counting subjects; re-screen collisions | `notes/identity-resolution.md` |
| The coding tuple (term + dictionary + version) | MedDRA SOC shifts, half-cited safety numbers | `notes/coding-tuple.md` |
| Data-cut vs. wall clock | Every duration/aging metric drifts | `notes/data-management.md`, `notes/grain.md` |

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

This repo is a head start on that layer for clinical-trial operations — not a substitute
for building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

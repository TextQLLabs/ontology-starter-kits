# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to a medical-device business, point it at your
warehouse, and ship. That is the same mistake as building a rigid semantic layer in a BI
tool, just faster to make: you bake in decisions before you know which questions actually
matter, and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary (product, account, sales transaction, device, service order,
complaint), the governed metric *definitions and the reasoning behind them*, the FDA
post-market quality governance (21 CFR 820 / 803), the [known failure modes](#known-failure-modes),
the product / device-class / complaint-type classification — exists so that **Ana can read
it as context** and so that *you* start a conversation already knowing where this domain gets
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

Most medical-device / diagnostics teams land on a North Star adjacent to one of the three below.
These are **common examples, not a menu to pick from** — yours might be one of these, a blend,
or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, terminology, and governance in this repo become
relevant once your North Star is set.

### A. Commercial performance — "grow the install base and the consumable pull-through behind it"
**For:** commercial / sales leadership, marketing, and the finance partners who own bookings, the
placed-unit count, and recurring revenue per device — the razor / razor-blade growth story.
**Lead with:** `queries/product_revenue.tql`, `installed_base.tql`, and `attach_rate.tql`; cut by
`dimensions/product.tql` (`product_family`, `category` capital/consumable/service, `modality`) and
`dimensions/geography.tql` (`region`, `account_type`, `segment`); the category / modality rollup in
`reference/terminology/product_category.csv`.
**The win:** one governed view where capital revenue, the *active* installed base, and consumable
attach (consumable revenue per active device) all reconcile to the same device denominator and the
same as-of date — so commercial, marketing, and finance stop arguing about how many units are really
in the field and what each one pulls through.
**Failure mode to avoid:** computing attach against *all* devices ever shipped instead of the *active*
installed base (decommissioned units inflate the denominator and crush the rate), or mixing capital
and consumable revenue into one "revenue" number that hides the recurring engine.

### B. Post-market quality & safety — "see complaint and reportable-event signals before the regulator does"
**For:** RAQA (regulatory affairs / quality assurance), post-market surveillance, and the complaint-
handling unit who own complaint intake, MDR reportability, and the safety-escalation picture.
**Lead with:** `queries/complaint_rate.tql`, `mdr_rate.tql`, `serious_event_rate.tql`, and
`complaint_closure_days.tql`; the complaint grouping in `reference/terminology/complaint_type.csv`
and the device-class risk in `reference/terminology/device_class.csv`; the regulated-record reasoning
in the header of `ontology/relations/complaint.tql`.
**The win:** a complaint rate per 1,000 active installed units, the MDR-reportable share, the
serious-event rate, and complaint-handling cycle time — all on one governed footing, normalized to
the same installed base — so RAQA can spot a rising signal by product family before it becomes a
field action.
**Failure mode to avoid:** filtering complaints on the *event* date instead of the *received* date
(complaint-handling timelines and MDR clocks run from intake), reading a raw complaint *count* without
normalizing by installed base, or treating "MDR-reportable" as fixed when reportability is a regulated
determination with its own 21 CFR 803 timing. These are auditable records — see
`ontology/relations/complaint.tql` and the `schema.tql` governance header.

### C. Field service & reliability — "keep the fleet up and resolve on the first visit"
**For:** field-service / technical-service operations and the reliability engineers who own the
service-order queue, dispatch efficiency, and installed-base uptime.
**Lead with:** `queries/service_resolution.tql` and `device_availability.tql`; the service-order
grain and the corrective / first-time-fix flags in `ontology/relations/service_order.tql`.
**The win:** field-service resolution time and first-time-fix rate paired with fleet availability
(the share of the active installed base *not* currently down on an open corrective order) — so the
service org can see where dispatch is slow, where repeat visits are eating margin, and which product
families are dragging uptime.
**Failure mode to avoid:** defining first-time-fix loosely (it's resolution on the *first* dispatch,
the `first_visit_resolved` flag — not "closed eventually"), or computing availability against the
full ship history rather than the *active* installed base. State the basis before you state the rate.

*(Other common ones: territory / segment performance comparisons — lead with `dimensions/geography.tql`
(`region`, `segment`, `account_type`); device-class risk profiling of the portfolio — lead with
`dimensions/product.tql` (`device_class`, `risk_class`) and `reference/terminology/device_class.csv`.
Same idea — Ana drafts this from your data; you refine it, then lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Product revenue, units, and distinct buying accounts over a window, by product family and channel
  (direct vs. distributor). → `queries/product_revenue.tql`
- The *active* installed base as of the reporting date — the denominator behind attach, complaint, and
  availability rates. → `queries/installed_base.tql`
- Consumable attach: consumable revenue per active installed device — the razor / razor-blade pull-
  through KPI. → `queries/attach_rate.tql`
- Post-market complaint rate per 1,000 active installed units over a received-date window. →
  `queries/complaint_rate.tql`
- MDR-reportable share of complaints per 21 CFR 803 — the auditable escalation signal. →
  `queries/mdr_rate.tql`
- Serious-event rate (injury / death / serious deterioration) per 1,000 active devices. →
  `queries/serious_event_rate.tql`
- Complaint-handling cycle time: complaints received, how many remain open, average days to close
  (auditable under 21 CFR 820.198). → `queries/complaint_closure_days.tql`
- Field-service resolution: orders opened, open count, average resolution days, first-time-fix rate. →
  `queries/service_resolution.tql`
- Installed-base availability: the share of active devices *not* currently down on an open corrective
  order. → `queries/device_availability.tql`

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate.

| Trap | Where it bites | Anchor |
|---|---|---|
| Active vs. decommissioned installed base | Counting retired units as in-field inflates the base and skews every rate | `relations/device.tql` (`status`), `queries/installed_base.tql` |
| Attach / rate denominator = active devices | Dividing by all units ever shipped (not the active base) crushes attach, complaint, and availability rates | `queries/attach_rate.tql`, `queries/complaint_rate.tql`, `queries/device_availability.tql` |
| Complaint *received* window vs. event date | Filtering on when the event happened, not when the complaint was received — breaks handling timelines and MDR clocks | `relations/complaint.tql` (`received_date`), `queries/complaint_rate.tql` |
| MDR reportability timing | Treating `is_mdr` as static; reportability is a regulated 21 CFR 803 determination with its own clock | `queries/mdr_rate.tql`, `relations/complaint.tql` |
| Per-1k-device rate basis | Reporting a raw complaint / serious-event *count* without normalizing by active installed base | `queries/complaint_rate.tql`, `queries/serious_event_rate.tql` |
| First-time-fix definition | "Closed eventually" counted as a first-time fix; it's resolution on the *first* dispatch | `relations/service_order.tql` (`first_visit_resolved`), `queries/service_resolution.tql` |

Lead a stakeholder conversation with these and you are immediately the most credible
person in the room. That is what this repo is *for*.

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, the commercial dashboard, a complaint-
trending report out of the QMS, the spreadsheet where someone defined "active installed base."
**Point Ana at all of it as additional context.** You are not migrating it into a rigid schema; you
are giving Ana more to read. This repo + your existing definitions together are the starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover — your warranty-status logic, your distributor
sell-through reconciliation, your complaint-to-CAPA linkage — Ana explores the frontier, answers, and
**proposes a write-back** as a git commit you review: a new surface, a discovered join, a corrected
basis. Over time the model gets more complete and exploration shrinks toward a "novelty floor" instead
of being re-paid on every question. (This is the [*malleable semantic layer*](#why-this-works) idea —
discovery paid once, amortized across every future question, with git provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana proposes** via
normal git review. High-stakes definitions (anything touching the regulated complaint / MDR surfaces,
or the core installed-base / attach denominators) go through human review before merge.

## Why this works

The approach behind this repo is documented in TextQL's research:
**"Malleability Is All You Need: A Self-Maintaining Semantic Layer for Data Agents"**
(Baumstark, Tomitsuka, Ma — VLDB 2026). The short version: agents that re-discover a
warehouse on every question pay an "amnesia tax" — most of their tokens go to rediscovery,
results aren't reproducible, and nothing carries across engines. A version-controlled,
agent-writable semantic layer inverts that: read what's known → explore only the frontier
→ answer → commit. The measured result is a ~30% token reduction and a model that gets
*cheaper and more reliable* the more it's used.

This repo is a head start on that layer for medical-device operations — not a substitute for
building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

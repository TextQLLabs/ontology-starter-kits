# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to a hospital, point it at your warehouse, and
ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary (patient, encounter, provider, facility, department, bed
census, OR case, appointment, charge), the governed metric *definitions and the reasoning
behind them*, the HIPAA PHI & small-cell governance, the [known failure modes](#known-failure-modes),
the MS-DRG / service-line / discharge-disposition classification — exists so that **Ana can
read it as context** and so that *you* start a conversation already knowing where this domain
gets hard. It is a warm start, not a finished model.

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

Most health-system operations teams land on a North Star adjacent to one of the three below.
These are **common examples, not a menu to pick from** — yours might be one of these, a blend,
or something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, terminology, and governance in this repo become
relevant once your North Star is set.

### A. Capacity & patient flow — "keep beds, the ED, and discharges moving"
**For:** the COO / operations office, capacity-management and nursing leadership, and the daily
flow huddle — the people who own throughput across the hospital.
**Lead with:** `queries/length_of_stay.tql`, `bed_occupancy.tql`, `ed_throughput.tql`, and
`discharge_volume.tql` — the operational flow dashboard: how long patients stay, how full we are,
how the ED is moving, and how many we're discharging.
**The win:** one governed view where average length of stay, midnight bed occupancy, ED LOS, and
discharge volume all reconcile to the same encounter grain and the same as-of date — so ops,
nursing, and finance stop arguing about whose number is right in the morning huddle.
**Failure mode to avoid:** summing a midnight *census snapshot* as if it were patient-level
bed-days, or computing ED length of stay with a date difference (it's sub-day — it needs a
timestamp difference, and the function is dialect-specific). State the grain and the dialect first.

### B. Surgical & acuity performance — "run the ORs and read the case mix by service line"
**For:** perioperative leadership, the OR committee, and service-line chiefs who own block time and
surgical throughput, plus anyone normalizing volume for acuity.
**Lead with:** `queries/or_utilization.tql` and `case_mix_index.tql`, cut by service line via
`dimensions/encounter.tql` (`service_line`, reached through `relations/department.tql`) and the
`reference/terminology/service_line.csv` rollup; DRG weights from `reference/terminology/ms_drg.csv`.
**The win:** prime-time OR utilization (actual in-room minutes over allocated block) paired with the
case mix index by service line — so you can see which lines are running hot, which blocks are
under-used, and whether a volume change is really an acuity change.
**Failure mode to avoid:** trusting CMI against published benchmarks while running on a stale or
abbreviated DRG-weight table — the weights re-base every federal fiscal year, so pin the current FY
before you compare (`reference/terminology/README.md`).

### C. Revenue cycle & access — "protect the clean-claim rate and the schedule"
**For:** revenue-cycle / patient-financial-services leadership and ambulatory / clinic operations
managing denials and the appointment book.
**Lead with:** `queries/denial_rate.tql` (denied billed dollars over total billed, by payer) and
`appointment_no_show_rate.tql` (no-show and cancellation rates over scheduled appointments).
**The win:** a denial rate stated as denied dollars over billed dollars *by payer type*, alongside
a no-show / cancellation rate by clinic — the two leakage signals that quietly drain capacity and
cash, on one governed footing.
**Failure mode to avoid:** mixing the charge-count denial rate with the billed-dollar denial rate
(they answer different questions), or reading a no-show rate without anchoring it to scheduled
appointments in the window rather than all slots ever booked.

*(Other common ones: 30-day readmission as an operational early-warning signal — lead with
`queries/readmission_rate.tql`, but read the operational-vs-CMS caveat below; multi-site flow
comparisons — lead with `dimensions/geography.tql` (`facility`, `region`). Same idea — Ana drafts
this from your data; you refine it, then lead with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- Average length of stay for inpatient discharges in a window, by service line, with the patient-day
  total behind it. → `queries/length_of_stay.tql`
- Inpatient bed occupancy from the midnight census — occupied bed-days over available bed-days, by
  facility. → `queries/bed_occupancy.tql`
- ED throughput: encounter volume, average ED length of stay in hours, and the left-without-being-seen
  (LWBS) rate over an arrival window. → `queries/ed_throughput.tql`
- Prime-time OR utilization — actual in-room minutes over allocated block minutes, by facility. →
  `queries/or_utilization.tql`
- Case mix index across inpatient discharges, by service line, on current-FY DRG weights. →
  `queries/case_mix_index.tql`
- 30-day all-cause readmission as an *operational* early-warning rate (not the CMS risk-adjusted
  measure). → `queries/readmission_rate.tql`
- Discharge / encounter volume by type and service line — the throughput counter that pairs with
  ALOS and CMI. → `queries/discharge_volume.tql`
- Revenue-cycle denial rate by payer type, in dollars and in charge counts. → `queries/denial_rate.tql`
- Appointment no-show and cancellation rates by clinic / department. → `queries/appointment_no_show_rate.tql`

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate.

| Trap | Where it bites | Anchor |
|---|---|---|
| Census snapshot vs. bed-days | Summing a point-in-time midnight census as if it were patient rows | `relations/bed_census.tql`, `queries/bed_occupancy.tql` |
| ED LOS is sub-day | A date difference returns 0; needs a timestamp diff, and the function is dialect-specific | `queries/ed_throughput.tql` (dialect note) |
| Observation vs. inpatient boundary | Observation stays counted as inpatient (or vice versa) skew ALOS, CMI, and volume | `relations/encounter.tql` (`encounter_type`), `queries/length_of_stay.tql` |
| Operational vs. CMS risk-adjusted readmission | This repo's readmission is operational; it is **not** the risk-adjusted CMS measure | `queries/readmission_rate.tql` (the payer/CMS measure lives in the healthcare-payer sibling) |
| CMI needs current-FY DRG weights | DRG weights re-base annually; a stale seed mis-states acuity vs. benchmarks | `reference/terminology/ms_drg.csv`, `reference/terminology/README.md` |
| PHI / minimum-necessary | `patient_id` / `mrn` are join keys, never outputs; emit age-band not DOB; small-cell suppression | `relations/patient.tql` |

Lead a stakeholder conversation with these and you are immediately the most credible
person in the room. That is what this repo is *for*.

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. dbt models, the capacity dashboard, an Epic
WorkBench report, the spreadsheet where someone defined "discharge." **Point Ana at all of it as
additional context.** You are not migrating it into a rigid schema; you are giving Ana more to read.
This repo + your existing definitions together are the starting corpus.

## Use it, and let the model accrete

This is the part the rigid-tool playbook gets wrong. **You do not finish the ontology and
then start asking questions. You ask questions, and the ontology grows from the answers.**

When you ask Ana something this repo doesn't cover — your observation-stay logic, your case-cancellation
rate, your payer-specific denial-reason rollup — Ana explores the frontier, answers, and **proposes a
write-back** as a git commit you review: a new surface, a discovered join, a corrected basis. Over time
the model gets more complete and exploration shrinks toward a "novelty floor" instead of being re-paid
on every question. (This is the [*malleable semantic layer*](#why-this-works) idea — discovery paid
once, amortized across every future question, with git provenance on every change.)

Your job is not to author the whole model up front. Your job is to **establish the North
Star, seed it with this corpus, start asking real questions, and ratify what Ana proposes** via
normal git review. High-stakes definitions (anything PHI / minimum-necessary, the readmission
operational-vs-CMS boundary, or the core LOS / occupancy / CMI surfaces) go through human review
before merge.

## Why this works

The approach behind this repo is documented in TextQL's research:
**"Malleability Is All You Need: A Self-Maintaining Semantic Layer for Data Agents"**
(Baumstark, Tomitsuka, Ma — VLDB 2026). The short version: agents that re-discover a
warehouse on every question pay an "amnesia tax" — most of their tokens go to rediscovery,
results aren't reproducible, and nothing carries across engines. A version-controlled,
agent-writable semantic layer inverts that: read what's known → explore only the frontier
→ answer → commit. The measured result is a ~30% token reduction and a model that gets
*cheaper and more reliable* the more it's used.

This repo is a head start on that layer for health-system operations — not a substitute for
building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.

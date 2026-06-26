# Start here: your North Star

> **Read this before you read anything else in this repo.** It is the most important
> file here — more important than `schema.tql`, more important than any `.tql` metric.

## This is not a form to fill out

The biggest mistake you can make with this repo is to treat it as a schema to deploy —
to skim it, decide it's "close enough" to genomics, point it at your LIMS/variant store,
and ship. That is the same mistake as building a rigid semantic layer in a BI tool, just
faster to make: you bake in decisions before you know which questions actually matter,
and you end up with a model that is 10% useful and 90% noise that nobody trusts.

**A domain starter is a document of expertise, not a destination.** Everything in this
repo — the entity vocabulary, the governed metric *definitions and the reasoning behind
them*, the genomic-data governance, the [known failure modes](#known-failure-modes), the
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

Most genomics-lab teams land on a North Star adjacent to one of the three below. These are
**common examples, not a menu to pick from** — yours might be one of these, a blend, or
something next to them. Ana drafts yours from your data; the value of reading these is the
"lead with" hints, which tell you which surfaces, classification, and governance in this
repo become relevant once your North Star is set.

### A. Variant yield & diagnostic yield — "trust the variant numbers"
**For:** variant-analysis / pipeline teams who report yield and the clinical positive rate
and want one governed definition instead of a per-analyst PASS filter.
**Lead with:** `queries/variant_yield.tql`, `queries/pathogenic_variant_rate.tql`;
`dimensions/variant.tql`, `filters/variant.tql`; `notes/variant-analysis.md` and
`notes/coding-tuple.md`.
**The win:** the first time variants-per-sample and diagnostic yield reconcile to a number
the team already trusts — PASS-only, VUS excluded, build and ClinVar version named — you
have trust. (Golden values are pinned: 13.43 PASS variants/sample, 0.32 diagnostic yield.)
**Failure mode to avoid:** counting non-PASS/no-call records or mixing genome builds and
ClinVar vintages, so yield drifts for a reason nobody can explain. Govern the *PASS filter
and the citation*, not a guess.

### B. Cohort / biobank feasibility — "who do we have, and can we run this study?"
**For:** translational / biobank / study-feasibility teams asking "how many subjects meet
these criteria?" across samples, assays, and variants.
**Lead with:** `queries/pathogenic_variant_rate.tql` (the `gene_symbol` param scopes to a
gene of interest), `queries/assay_mix.tql`; `notes/identity-resolution.md` (subject vs.
sample grain — the make-or-break of feasibility counts) and `dimensions/sample.tql`.
**The win:** a defensible subject count meeting clinical/genomic criteria — counting
*people*, not samples — with small-cell suppression applied so a lone rare-variant carrier
is never identifiable.
**Failure mode to avoid:** counting samples when you mean subjects (re-draws and
tumor/normal pairs inflate the count), or emitting subject-linked variant lists. The
governance here exists precisely because a handful of variants re-identifies a person.

### C. Assay / sequencing QC & TAT — "is the lab healthy?"
**For:** lab directors and ops running a CLIA/CAP lab to throughput, QC, and TAT SLAs.
**Lead with:** `queries/qc_pass_rate.tql`, `queries/turnaround_time.tql`,
`queries/coverage_adequacy.tql`, `queries/call_rate.tql`, `queries/qc_fail_rerun_rate.tql`,
`queries/sample_throughput.tql`; `notes/lab-ops.md` and `dimensions/assay.tql`.
**The win:** a morning operational view — pass rate, p90 TAT against SLA, rework rate — that
the lab director reads without filing a ticket. (Pinned: QC pass 0.88, p90 TAT 26 days,
coverage adequacy 0.91, rerun rate 0.08.)
**Failure mode to avoid:** blending thresholds across assay types — a single coverage or
call-rate cut across WGS and targeted panels is meaningless — or computing TAT over
in-flight samples that have no `result_date`. Segment by `assay_type`; anchor TAT on
resulted samples only.

*(Other common ones: panel coverage completeness, platform/instrument comparison, sample-
type QC profiling. Same idea — Ana drafts this from your data; you refine it, then lead
with the surfaces that serve it.)*

## A few things this starter is great at

Flavor to spark ideas — **not homework, and not a list to work through.** When Ana proposes
your North Star, it'll pull from the kind of questions this repo already knows how to govern:

- QC pass rate for a period, broken out by assay type (criteria differ per assay — don't
  blend). → `qc_pass_rate.tql` + `dimensions/assay.tql`
- Average and p90 turnaround time against SLA, on *resulted* samples only. → `turnaround_time.tql`
- PASS variant yield per sequenced sample, with the PASS filter and genome build named. →
  `variant_yield.tql` + `filters/variant.tql`
- Diagnostic yield — share of sequenced samples with ≥1 PASS P/LP variant, VUS excluded,
  ClinVar version cited. → `pathogenic_variant_rate.tql`
- How many *subjects* (not samples) carry a PASS P/LP variant in a gene of interest —
  aggregate and small-cell suppressed. → `pathogenic_variant_rate.tql` (`gene_symbol` param)
- % of samples meeting minimum coverage depth, and average call rate, segmented by assay. →
  `coverage_adequacy.tql`, `call_rate.tql`
- Assay mix (share of WGS / WES / panel / RNA) and how it's shifted over a period. →
  `assay_mix.tql`
- Any subject-level count stratified by ancestry, sex, or cohort — aggregate only, with
  small-cell suppression so a lone rare-variant carrier is never identifiable. →
  `notes/governance-genomic-pii.md`

## Feed your existing context as a corpus (don't migrate)

You already have ontology — it's just scattered. A bioinformatics pipeline config, a LIMS
QC-threshold spreadsheet, the doc where someone defined "reportable," the panel-design
sheets. **Point Ana at all of it as additional context.** You are not migrating it into a
rigid schema; you are giving Ana more to read. This repo + your existing definitions
together are the starting corpus.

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
via normal git review. High-stakes definitions (anything in `governance-genomic-pii.md`
scope, or core metrics) go through human review before merge — see `STANDARDS.md`.

## Known failure modes (where naive implementations break)

This is the expertise that makes the repo worth more than a blank slate. Each has a note:

| Trap | Where it bites | Note |
|---|---|---|
| Subject vs. sample grain | Counting specimens as people (re-draws, tumor/normal) | `notes/identity-resolution.md` |
| The variant tuple (build + coords + ref/alt + version) | GRCh37/GRCh38 mismatch, un-poolable calls | `notes/coding-tuple.md` |
| PASS-only filtering | No-call/low-conf records inflate yield & pathogenic rate | `notes/variant-analysis.md` |
| Significance reclassification | Diagnostic yield not comparable across ClinVar vintages | `notes/variant-analysis.md` |
| Gene symbol vs. approved HGNC symbol | Aliases collide; renamed symbols silently drop rows | `notes/coding-tuple.md` |
| Blended thresholds across assays | Meaningless coverage/call-rate cuts (WGS vs. panel) | `notes/lab-ops.md` |
| TAT over in-flight samples | Understated turnaround (no `result_date`) | `notes/lab-ops.md` |
| Subject-linked variant output | Re-identification + relative disclosure | `notes/governance-genomic-pii.md` |

Lead a stakeholder conversation with these and you are immediately the most credible person
in the room. That is what this repo is *for*.

> **A real lesson from this kit's own validation.** When the surfaces were validated
> end-to-end, `pathogenic_variant_rate`'s optional gene parameter was named `gene` — which
> latently **shadowed the `gene` backing** in `schema.tql`. It was renamed to `gene_symbol`
> (see `validation/golden-queries.md` → *Fix applied*). The gene-symbol layer is exactly
> where genomics ontologies get subtle: symbol vs. stable id, alias vs. approved symbol,
> and now parameter-vs-backing name collisions. Watch it.

## Why this works

The approach behind this repo is documented in TextQL's research:
**"Malleability Is All You Need: A Self-Maintaining Semantic Layer for Data Agents"**
(Baumstark, Tomitsuka, Ma — VLDB 2026). The short version: agents that re-discover a
warehouse on every question pay an "amnesia tax" — most of their tokens go to rediscovery,
results aren't reproducible, and nothing carries across engines. A version-controlled,
agent-writable semantic layer inverts that: read what's known → explore only the frontier
→ answer → commit. The measured result is a ~30% token reduction and a model that gets
*cheaper and more reliable* the more it's used.

This repo is a head start on that layer for genomics — not a substitute for building it.

---

**Next:** let Ana propose your North Star from your data (the prompt above), then head to
[`GETTING_STARTED.md`](GETTING_STARTED.md) to connect Ana and start building toward it.
</content>
</invoke>

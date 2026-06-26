# Provider / Health-System Operations Ontology

A **document of expertise** for acute-care hospital operations data — the entity vocabulary,
governed metric definitions, MS-DRG / service-line / discharge-disposition classification, HIPAA PHI
& small-cell governance, and the hard-won *known failure modes* of working with patients, encounters,
providers, facilities, departments, the bed census, OR cases, appointments, and the revenue-cycle
charge ledger. This is the **provider / delivery side** — throughput, capacity, quality, access, and
revenue cycle — **not** payer claims.

> 🧭 **Read [`NORTH_STAR.md`](NORTH_STAR.md) first.** This repo is **not a schema to deploy or
> a form to fill out** — treating it that way is the fastest way to build a model nobody trusts.
> It is a warm-start *corpus* that Ana reads as context, and a head start on the model **you and
> Ana build against real questions**, committed to git as you go. `NORTH_STAR.md` shows you how:
> connect your data and let **Ana scan it and propose your North Star and the use case that fits**
> (capacity & patient flow, surgical & acuity performance, or revenue cycle & access) — you just
> confirm or redirect — then let the model accrete from use. No questionnaire to fill out.

> 🚀 **Ready to connect it?** [`GETTING_STARTED.md`](GETTING_STARTED.md) is the step-by-step
> walkthrough. For the file-by-file map, see [`NAVIGATION.md`](NAVIGATION.md).

It is **just files** — Markdown + `.tql` in a git repo. Most of what matters here is *prose and
reasoning*: definitions of what terms mean, where the data gets messy (census snapshot vs. bed-days,
observation vs. inpatient, operational vs. CMS readmission, billed vs. denied, encounter vs. charge
vs. census grain), and why each metric is shaped the way it is. The `.tql` files are the **governed
metric layer you grow into** — one file type among many, not where you start. When you connect the
repo to Ana, Ana reads all of it as context and proposes its own additions back as git commits you
review — a **malleable, self-maintaining semantic layer** (see `NORTH_STAR.md` → *Why this works*),
not a static template.

> 🧭 **Scope.** This is **acute-care health-system *operations*** specifically — the provider /
> delivery book of record (patient → encounter → provider / facility / department, plus the bed
> census, OR schedule, appointment book, and revenue-cycle charge ledger). It models **throughput,
> capacity, quality, access, and revenue cycle**. Payer-side **claims, membership, and CMS
> risk-adjusted measures are the separate sibling `healthcare-payer` starter**, not part of this
> spine. Same six-layer framework, different spine.

> 🔒 **No customer data.** Built from public conventions + a generic reference model; the synthetic
> reference is the only data shipped. Ships only free / public classification (an abbreviated CMS
> MS-DRG seed, a service-line rollup convention, and NUBC/UB-04 discharge dispositions); licensed
> clinical content (full groupers, coded content beyond public DRG/disposition) is modeled
> **structurally** and sourced from the customer's licensed feed. See `reference/terminology/README.md`.
> Runs **read-only**.

---

## The six layers

| Layer | Where | What |
|---|---|---|
| **1 — Entity spine** | `ontology/schema.tql`, `ontology/relations/` | Patient, Encounter (the spine), Provider, Facility, Department, Bed census, OR case, Appointment, Charge. |
| **2 — Metrics** | `ontology/queries/` | Nine governed surfaces: length of stay, bed occupancy, ED throughput, OR utilization, case mix index, readmission rate, discharge volume, denial rate, appointment no-show rate. |
| **3 — Classification** | `ontology/dimensions/`, `ontology/filters/`, `reference/terminology/` | MS-DRG → description/MDC/weight, service-line rollup, and UB-04 discharge-disposition grouping — as dimensions, filters & public seeds. |
| **4 — Governance** | `ontology/relations/patient.tql`, `config/` | HIPAA PHI minimum-necessary (`patient_id`/`mrn` are join keys only; emit age-band not DOB), small-cell suppression. |
| **5 — Decision records** | `ontology/notes/` | Why each metric is shaped this way: LOS, capacity, ED throughput, OR utilization, case mix, the operational-vs-CMS readmission boundary, denial, access, service line, grain, terminology join pattern. |
| **6 — Validation** | `validation/` | `validate_tql.py` (every surface checked against live `information_schema` + compiled) and golden queries with pinned values. |

---

## Quick start (full version in `GETTING_STARTED.md`)

0. **Let Ana propose your North Star from your data** — connect your data and context, then
   let Ana scan it and draft what this ontology is *for* and the use case that fits; you
   confirm or redirect (`NORTH_STAR.md` has the prompt). *Skip this and you'll build a model nobody trusts.*
1. **Connect this repo to Ana** via the Git connector — Ana now reads the whole corpus as context.
2. **Connect your warehouse** (Epic Clarity/Caboodle, Oracle Health/Cerner, MEDITECH, plus an ADT /
   scheduling / OR / revenue-cycle warehouse; read-only is enough). Point Ana at any existing context
   you have too (dbt models, a capacity dashboard, the rev-cycle report) — as corpus, not migration.
3. **Validate before you trust** — run the dry-run prompt + `validation/validate_tql.py` against
   your schema, fix what they find (usually just `ontology/schema.tql`).
4. **Ask your real questions** — Ana answers governed ones from the definitions (showing its SQL),
   explores the frontier for the rest, and **proposes write-backs as git commits you review**.
   The model accretes from use; you ratify it. That's the malleable loop, not a one-time deploy.

The terminology seeds are already in the repo, so the grouping logic (DRG description/weight,
service-line rollup, disposition grouping) works with **zero writes to your warehouse** — Ana joins
them in its Python sandbox by default. See `reference/terminology/README.md`.

## Default model / dialect
Authored against a generic acute-care operations model (join keys `patient_id` / `encounter_id` /
`provider_id` / `facility_id` / `department_id`), ANSI/Spark-portable SQL. The semantic layer is fully
separated from the physical mapping: **every physical table name lives in `ontology/schema.tql`** as
generic `core.*` backings — so re-pointing to Epic Clarity/Caboodle, Oracle Health/Cerner, or MEDITECH
is one file, not a dozen edits across surfaces.

> ⚠️ **Dialect note.** Two surfaces use engine-specific time functions, flagged inline: ED length of
> stay (`ed_throughput.tql`) is sub-day and uses a timestamp difference (`unix_timestamp` is
> Spark/Databricks; Redshift / BigQuery equivalents are in the file), and the readmission window
> (`readmission_rate.tql`) uses `date_add`. Confirm and swap these when you re-point.

> **Status:** v1 — statically validated (`validation/validate_tql.py`): every `${ref}` resolves and all
> 9 governed surfaces render against the reference model. Confirm table and column names via the
> dry-run prompt before trusting a number on a live connector.

# Getting Started

From *"I have this ontology repo and nothing else"* to *"I'm asking Ana governed questions about our
hospital operations"* — mostly without leaving the Ana chat.

The idea: **you talk to Ana, Ana does the work.** Connect a few things once, then exploring,
validating, and customizing all happen by asking Ana in plain English.

## Step 0: let Ana propose your North Star (do this first)
Before you connect anything else, read **`NORTH_STAR.md`** and run the Ana-tailor flow: connect your
data and any context to a thread and paste the scoping prompt there. Ana scans your tables, asks a few
sharp questions, and drafts *what this ontology is for* and the use case that fits — you confirm or
redirect. Everything below builds toward that North Star. *Skip it and you'll build a model nobody
trusts.*

## What this is
An **ontology** is a shared definition of how your health system thinks about its data: the business
objects (patients, encounters, providers, facilities, departments, the bed census, OR cases,
appointments, charges), the metrics (length of stay, bed occupancy, ED throughput, OR utilization,
case mix, denials, no-shows), and the rules (census snapshot vs. bed-days, observation vs. inpatient,
who may see patient PHI). It's **just files** (Markdown + `.tql`) in git. Connect it to Ana and it
treats the definitions as ground truth.

## Why it matters for health-system operations teams
- **Raw operational attributes are unusable.** "Encounter" spans inpatient, ED, outpatient, and
  observation; "discharge disposition" mixes home, SNF, AMA, transfer, and death; a midnight census is
  not a patient row. This pre-maps them (encounter-type discipline, MS-DRG → weight, service-line
  rollup, disposition grouping) so Ana answers consistently.
- **Everyone gets the same number.** Length of stay, occupancy, and readmission can each be computed
  several ways (which encounter type, point-in-time vs. window, operational vs. CMS readmission); the
  ontology pins one governed definition so ops, nursing, and finance stop disagreeing in the morning
  huddle.
- **Compliance is the default.** HIPAA minimum-necessary on patient identity (`patient_id` / `mrn` are
  join keys only; emit age-band, never raw birth_date) and small-cell suppression are built in
  (`ontology/relations/patient.tql`).

## Setup: three connections
1. **Connect the ontology repo to Ana** (Git connector). Ana now has the whole model.
2. **Connect your warehouse** (Epic Clarity/Caboodle, Oracle Health/Cerner, MEDITECH, plus ADT /
   scheduling / OR / revenue-cycle; read-only is enough).
   > ⚠️ Patient identity (`patient_id`, `mrn`, birth_date) is PHI — gate by persona, emit age-band not
   > DOB, and never output a raw identifier (`ontology/relations/patient.tql`).
3. **(Optional) Bring documents** — the capacity dashboard, an Epic WorkBench / rev-cycle report, dbt
   models, the spreadsheet where someone defined "discharge."

## Use it: just ask
### Validate the model against your data — REQUIRED before trusting a number
Your tables will differ (names, how encounter type is tracked, how the census is stored, how charges
split). Two cheap checks:
```bash
python3 validation/validate_tql.py             # static: every ${ref} resolves, every surface renders
python3 validation/validate_tql.py --check-sql # paste output into Ana; returned rows = missing columns
```
…and ask Ana to diff your schema against `ontology/schema.tql`. Re-pointing is usually just editing
`ontology/schema.tql` to point at Epic Clarity/Caboodle, Oracle Health/Cerner, or MEDITECH — plus
swapping the two dialect-specific time functions flagged inline in `ed_throughput.tql` and
`readmission_rate.tql`.

### Start asking
> *"What's our average inpatient length of stay by service line this year?"*
> *"Bed occupancy by facility from the midnight census — where are we running hottest?"*
> *"ED throughput last quarter: volume, average ED LOS in hours, and the LWBS rate."*
> *"Prime-time OR utilization by facility, and case mix index by service line."*
> *"Denial rate by payer type, and the no-show rate by clinic — where's the leakage?"*

Ana names the governed definition + basis (which encounter type, point-in-time vs. window, operational
vs. CMS readmission) + the as-of date, and shows the SQL.

## Customize by talking to Ana
- *"We track observation stays separately from inpatient. Add the definition and open a PR."*
- *"Add a persona for clinic managers that can see appointment status but not patient MRN."*
Each is a targeted edit → a reviewable PR in your git. Nothing changes silently.

## Where to look next
- **`NORTH_STAR.md`** — the most important file; let Ana tailor it to your data.
- **`NAVIGATION.md`** — the routing table Ana reads first.
- **`ontology/schema.tql`** — the one file you edit to re-point to your warehouse.
- **`ontology/queries/length_of_stay.tql`** — a representative governed surface (the core throughput idea).
- **`ontology/relations/patient.tql`** — the PHI / minimum-necessary governance defaults.

# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess definitions or split by treatment arm — the rules are here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against `databases/<schema>/`; resolve subject identity (`notes/identity-resolution.md`).
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **BLINDING:** never group/split by `subject.arm` — arm-level analysis is gated to unblinded roles
   (`notes/governance-blinding-pii.md`). Default surfaces are arm-agnostic.
4. **Enrolled ≠ screened**; **severity (CTCAE) ≠ seriousness (SAE)** — name which (`notes/enrollment.md`,
   `notes/safety.md`). Subjects = denominator, events = numerator; don't fan out (`notes/grain.md`).
5. **Data-cut, not wall clock** — ages/durations anchor on `analysis_end_date`. Name MedDRA/CTCAE version.
6. **Governance.** Small-cell suppression (< `min_cell_size`); subject ids/PII are join-keys-only.
7. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Enrollment vs target / recruitment** | `queries/enrollment_vs_target.tql` · `notes/enrollment.md` |
| **Screen-fail rate** | `queries/screen_fail_rate.tql` · `notes/enrollment.md` |
| **Enrollment velocity / speed** | `queries/enrollment_rate.tql` · `notes/enrollment.md` |
| **Site activation / startup** | `queries/site_activation.tql` |
| **Adverse-event rate** | `queries/ae_rate.tql` · `notes/safety.md` |
| **Serious AEs / safety signal** | `queries/sae_rate.tql` · `notes/safety.md` |
| **Dropout / discontinuation / retention** | `queries/discontinuation_rate.tql` |
| **Protocol deviations / GCP quality** | `queries/protocol_deviation_rate.tql` · `notes/safety.md` |
| **Open queries / database-lock readiness** | `queries/query_aging.tql` · `notes/data-management.md` |
| **Phase / therapeutic-area rollups** | `dimensions/study.tql` · `reference/terminology/` |
| **AE System Organ Class / CTCAE grade** | `dimensions/adverse_event.tql` · `notes/coding-tuple.md` |
| **Counting subjects / USUBJID / re-screening** | `relations/subject.tql` · `notes/identity-resolution.md` |
| **What a term means (enrolled vs randomized, severity vs serious)** | `notes/glossary.md` |
| **Why a subject/event count looks doubled** | `notes/grain.md` |
| **Anything about treatment arm / unblinding** | `notes/governance-blinding-pii.md` |
| **Setting up against a new warehouse / renaming tables** | `MIGRATION.md` · `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which systems are licensed vs public** | `LICENSING.md` · `notes/coding-tuple.md` |
| **Where a definition came from / cite a source** | `SOURCES.md` · `STANDARDS.md` |
| **How context is organized (org / persona / personal)** | `ana.md` |

## Repo map
```
ana.md                      context routing: org / persona / personal layers (read first)
config/org_context.md       agent instructions, per-deployment CONFIG, governance (incl. blinding)
SOURCES.md                  citation index — every standard/seed with URL
STANDARDS.md                data-model alignment (CDISC / MedDRA / ICH-GCP) + sibling convergence
MIGRATION.md                re-point the starter at a new warehouse (+ field lessons)
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns
  dimensions/               grouping expressions (study, adverse_event, geography, time)
  filters/                  reusable predicates (compare + subject)
  queries/                  governed query surfaces (the metrics)
  notes/                    decision records, glossary, enrollment/safety/DM/grain/identity/coding
reference/terminology/      public classification seeds (phase, CTCAE grade, subject status)
databases/ctms_core/        the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · dry-run prompt · golden-query fixtures
```

# Database: `ctms` (reference model) — NOT YET VALIDATED

The reference physical model the ontology is authored against — a generic **CTMS/EDC** clinical-trial
warehouse (CDISC/SDTM-aligned). ⚠️ This documents the *reference* model, not your warehouse; **copy
this folder shape and rewrite it for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render);
> **not yet run against a live clinical connector** — confirm via `validation/dry-run-prompt.md`.

## Join keys
- **study_id** · **site_id** · **subject_id** (→ CDISC USUBJID)

## Tables (expected) — with SDTM analog
| Table | Grain | SDTM | Key columns |
|---|---|---|---|
| `study` | 1 / protocol | TS | study_id, phase, therapeutic_area, indication, status, planned_enrollment, planned_sites, first_subject_in |
| `site` | 1 / site | — | site_id, study_id, country, region, status, activation_date, planned_activation_date |
| `subject` | 1 / participant | DM | subject_id, study_id, site_id, arm, status, screen_date, enrollment_date, discontinuation_date, discontinuation_reason |
| `visit` | 1 / subject visit | SV | subject_id, visit_name, planned_day, visit_date, status |
| `adverse_event` | 1 / AE | AE | ae_id, subject_id, ae_term, start_date, severity, serious, related, outcome |
| `protocol_deviation` | 1 / deviation | DV | deviation_id, subject_id, site_id, category, deviation_date, severity |
| `edc_query` | 1 / data query | — | query_id, subject_id, status, open_date, close_date |

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Data-cut date** → set `analysis_end_date` (ages/durations anchor here).
- **"Enrolled" semantics** — is `enrollment_date` randomization, first-dose, or consent? (`notes/enrollment.md`)
- **MedDRA version** of AE coding + **CTCAE version** of severity (`notes/coding-tuple.md`).
- **Arm column** present? — confirm it's gated/blinded (`notes/governance-blinding-pii.md`).
- **Subject identity** — USUBJID vs EDC/IRT ids (`notes/identity-resolution.md`).
- **Status/severity enums** — real values for subject.status, ae.serious, deviation.severity, query.status.

Per-table detail: add `tables/*.md` as you document the customer's real schema.

# Glossary — canonical clinical-trial terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Your definition* to your
sponsor/CRO's reality and keep the structure. One term → one governed definition → one place it resolves.

| Term | Starter definition | Resolves via | Variance to check |
|---|---|---|---|
| **Study / protocol** | a trial; grain `study_id`. | `relations/study.tql` | Master protocol / basket / platform designs add sub-studies. |
| **Site** | an investigator location on a study; `site_id`. | `relations/site.tql` | Site vs facility vs PI; site reactivation. |
| **Subject** | a participant; grain `subject_id` (→ USUBJID). | `relations/subject.tql` · `notes/identity-resolution.md` | Screened vs enrolled vs randomized; re-screening. |
| **Enrolled** | randomized / first-dose (`enrollment_date IS NOT NULL`). | `enrollment_vs_target.tql` · `notes/enrollment.md` | Some sponsors count "enrolled" at consent or randomization — pick one. |
| **Screen-fail rate** | screen failures / screened. | `screen_fail_rate.tql` | Denominator = consented vs screened. |
| **Enrollment velocity** | enrolled / activated site / month since FSI. | `enrollment_rate.tql` | Activated vs initiated site; FSI vs site-open anchor. |
| **AE / SAE** | adverse event / serious AE (death, life-threatening, hospitalization…). | `ae_rate.tql` · `sae_rate.tql` · `notes/safety.md` | Severity (CTCAE grade) ≠ seriousness. |
| **Discontinuation** | subject off-study before completion (`status='discontinued'`). | `discontinuation_rate.tql` | Withdrawal vs lost-to-followup vs discontinued; reason codes. |
| **Protocol deviation** | departure from protocol; major (reportable) vs minor. | `protocol_deviation_rate.tql` · `notes/safety.md` | Deviation vs violation; importance categories. |
| **EDC query** | data discrepancy/clarification request. | `query_aging.tql` · `notes/data-management.md` | Query types (auto edit-check vs manual). |
| **Arm** | treatment assignment — **BLINDED**; gated. | `relations/subject.tql` · `notes/governance-blinding-pii.md` | Open-label vs blinded; never default-group by arm. |

## Scope note
This starter is **clinical-trial operations + data management** (CDISC/SDTM-aligned), *not* efficacy
analysis (ADaM/statistical analysis — a biostatistics function) and *not* the regulated safety-
reporting (pharmacovigilance) or submission workflows. RWE / post-market is the biopharma + healthcare
siblings. Genomics/biomarker is the genomics sibling.

## How to override
1. Edit the row (or add one); reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.

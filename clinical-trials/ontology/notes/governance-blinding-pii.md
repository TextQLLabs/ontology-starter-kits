# Governance — fail-closed rules for clinical-trial data

**Status:** Adopted (TEMPLATE — tune §0 + thresholds to YOUR regime) · **Owner:** Clinical
Operations + Biostatistics + QA/Compliance · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. Clinical-trial data is **patient PII under a regulated, often BLINDED**
regime. Tighten freely; loosen only by reviewed, attributable decision with the appropriate roles.

## 0. Direct-identifier inventory (fill in per warehouse)
| Identifier (typical columns) | Role | Rule |
|---|---|---|
| `subject_id` / USUBJID | **JOIN KEY ONLY** | study pseudonym; allowed in joins, not a chart label where re-identifiable |
| subject initials, DOB, MRN, site patient id | **NEVER OUTPUT** | PII/PHI; exclude from SELECT |
| investigator (PI) name, contact | **AGGREGATE/INTERNAL** | site-level ops only; not patient-linked output |

## 1. BLINDING — the trial-specific rule (read this first)
During a blinded trial, **treatment-arm assignment (`subject.arm`) is confidential.** Surfacing
metrics *by arm* — AE rates by arm, discontinuation by arm, efficacy signals — can **unblind** the
study and compromise its integrity and regulatory acceptability.
- **Default surfaces are arm-AGNOSTIC** (the shipped safety/enrollment surfaces never group by arm).
- **Arm-level analysis is gated** to **unblinded roles only** (DSMB, unblinded statistician,
  pharmacovigilance) via persona/RBAC (`ana.md`) — never a default analyst persona.
- Treat `arm` like an MNPI column: present but locked.

## 2. Patient privacy (HIPAA / GDPR / ICH-GCP)
Subjects are patients. `min_cell_size` suppression on subject counts; never emit PII (§0); honor the
informed-consent scope for secondary use. Cross-border subject data follows the trial's data-transfer
agreements.
> **`min_cell_size` = 5** (starter default — sites/cohorts are small). Configure in `config/org_context.md`.

## 3. Safety reporting is regulated (not analytics)
SAE expedited reporting (to regulators/IRBs, E2B) is a **pharmacovigilance** function with legal
timelines. The `sae_rate` surface is an operational aggregate — it does **not** replace the
safety-reporting workflow, and individual-SAE narratives are gated.

## 4. GCP / data integrity (21 CFR Part 11, ALCOA+)
Source data is auditable and attributable; the ontology runs **read-only** and never mutates EDC
data. Database-lock and DM decisions (`query_aging`) are governed processes; analytics is descriptive.

## 5. Audit
Every governed change is proposed → reviewed → approved → audited (like code).

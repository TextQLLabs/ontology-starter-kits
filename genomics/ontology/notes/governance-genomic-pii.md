# Governance — fail-closed rules for genomic data

**Status:** Adopted (TEMPLATE — tune §0 + thresholds to YOUR regime) · **Owner:** Privacy/Compliance
+ Lab Director + Genetic Counseling · **Enforced via:** `config/org_context.md`

Non-negotiable defaults. **Genomic data is inherently identifying and among the most sensitive data
that exists** — a genome can re-identify an individual and implicates blood relatives. Tighten freely.

## 0. Direct-identifier inventory + the genomic-specific risk
| Item | Role | Rule |
|---|---|---|
| `subject_id`, name, MRN, DOB | **JOIN KEY ONLY** | pseudonym; never an output column/label |
| **raw variant calls (HGVS, genotype)** | **SENSITIVE — gated** | a set of variants is itself identifying + reveals relatives' risk; aggregate only, gate subject-linked calls |
| ancestry, sex | **AGGREGATE ONLY** | small subgroups re-identify |

A handful of variants can re-identify a person — treat subject-linked variant lists like raw PII,
not like ordinary analytic columns. Default surfaces are **aggregate** (rates/counts), never
subject-linked call lists.

## 1. Small-cell suppression
Never report a subject/sample count < `min_cell_size`; show `<{n}` or suppress. Applies hard to
rare-variant / rare-gene cuts (a single carrier of a rare pathogenic variant is identifiable).
> **`min_cell_size` = 5** (starter default). Configure in `config/org_context.md`.

## 2. Consent scope & secondary use
Genomic analysis is bounded by the participant's **consent** (research vs clinical, primary vs
secondary findings, data-sharing). Don't surface analyses outside the consented scope. **Incidental
/ secondary findings** (e.g. ACMG SF list) have a distinct return-of-results policy — gated to
genetic counseling, not open analytics.

## 3. GINA + anti-discrimination
The Genetic Information Nondiscrimination Act (and equivalents) restrict use of genetic information
in employment/insurance. Genomic results must never feed those uses; keep analytics descriptive and
access-controlled.

## 4. Clinical vs research (CLIA/CAP)
Only **CLIA/CAP-validated** pipelines produce clinically reportable results. A research-grade variant
call is **not** a clinical result — label the context; do not present research calls as clinical.

## 5. Family implications
A finding implicates biological relatives who never consented. Aggregate reporting + counseling
gating protect against inadvertent disclosure. Read-only; never mutate the validated pipeline output.

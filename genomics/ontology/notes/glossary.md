# Glossary — canonical genomics terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Your definition* to your lab's
reality and keep the structure. One term → one governed definition → one place it resolves.

| Term | Starter definition | Resolves via | Variance to check |
|---|---|---|---|
| **Subject** | an individual; grain `subject_id`. | `relations/sample.tql` · `notes/identity-resolution.md` | One subject → many samples (re-draws, tumor/normal). |
| **Sample** | a biospecimen; grain `sample_id`. The lab-ops denominator. | `relations/sample.tql` | Sample type (blood/FFPE/cfDNA) changes QC expectations. |
| **Assay** | a library/test on a sample (WGS/WES/panel/RNA). | `relations/assay.tql` · `dimensions/assay.tql` | Thresholds are per assay type. |
| **QC pass** | sample meets QC criteria (`qc_status='pass'`). | `qc_pass_rate.tql` · `notes/lab-ops.md` | Pass criteria differ by assay. |
| **Coverage** | mean sequencing depth. | `coverage_adequacy.tql` | 30x WGS vs 100x+ panel — not comparable. |
| **Call rate** | fraction of targeted sites confidently genotyped. | `call_rate.tql` | Threshold (0.95 default) per assay. |
| **TAT** | collection → result days (avg + p90). | `turnaround_time.tql` | Collection vs accession start; SLA definition. |
| **Variant** | a called genomic change; analyze **PASS** only. | `relations/variant.tql` · `notes/variant-analysis.md` | Caller/filter conventions; genome build. |
| **Variant yield** | PASS variants per sequenced sample. | `variant_yield.tql` | Per assay; build-dependent. |
| **Pathogenic rate / diagnostic yield** | % samples with ≥1 PASS P/LP variant. | `pathogenic_variant_rate.tql` · `notes/variant-analysis.md` | ClinVar version; VUS excluded by default. |
| **Clinical significance** | ClinVar/ACMG 5-tier; reportable = P/LP. | `dimensions/variant.tql` · `notes/coding-tuple.md` | Versioned + reclassified; name the vintage. |
| **Gene** | HGNC approved symbol. | `relations/gene` (schema.tql) · `notes/coding-tuple.md` | Symbol renames; map aliases. |

## Scope note
This starter is **genomics lab operations + variant/QC analytics**. It is **not** the bioinformatics
pipeline itself (alignment/calling), clinical variant *interpretation* (a curated, regulated process),
or RWE/genotype-phenotype research (reuse the healthcare/clinical-trials siblings). Clinically
reportable results require a CLIA/CAP-validated pipeline (`notes/governance-genomic-pii.md` §4).

## How to override
1. Edit the row (or add one); reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.

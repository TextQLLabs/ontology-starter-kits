# Database: `genomics` (reference model) — NOT YET VALIDATED

The reference physical model the ontology is authored against — a generic **genomics LIMS +
secondary/tertiary-analysis** warehouse. ⚠️ This documents the *reference* model, not your
warehouse; **copy this folder shape and rewrite it for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render);
> **not yet run against a live genomics connector** — confirm via `validation/dry-run-prompt.md`.

## Join keys
- **sample_id** · **subject_id** · **run_id**

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `subject` | 1 / individual | subject_id, sex, ancestry, consent_scope |
| `sample` | 1 / specimen | sample_id, subject_id, sample_type, collection_date, received_date, status |
| `assay` | 1 / library | assay_id, sample_id, run_id, assay_type, panel_id, library_prep |
| `sequencing_run` | 1 / run | run_id, instrument, platform, run_date, status |
| `qc_metric` | 1 / sample | sample_id, mean_coverage, call_rate, q30_pct, contamination_pct, qc_status, result_date |
| `variant` | 1 / variant call | variant_id, sample_id, gene_symbol, hgvs_c, variant_type, zygosity, vaf, clinical_significance, filter |
| `gene` | 1 / gene | gene_symbol (HGNC), chromosome, gene_id |
| `panel_target` | 1 / (panel, gene) | panel_id, gene_symbol, target_coverage_min |

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Genome build** (GRCh37/GRCh38) + **ClinVar version** — pin both (`notes/coding-tuple.md`).
- **PASS convention** — is `variant.filter = 'PASS'` how your caller marks passing variants?
- **Per-assay thresholds** — coverage + call-rate minimums per assay type (`notes/lab-ops.md`).
- **QC/status enums** — real values for `qc_status`, `sample.status`, `clinical_significance`.
- **Sample vs subject** — distinct keys; re-draws / tumor-normal mapping (`notes/identity-resolution.md`).
- **Consent scope** — where consent / reportability is recorded (`notes/governance-genomic-pii.md`).

Per-table detail: add `tables/*.md` as you document the customer's real schema.

# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never emit subject-linked variant calls — the rules are here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against `databases/<schema>/`; resolve sample-vs-subject identity (`notes/identity-resolution.md`).
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **PASS-only** for variants; **single genome build**; thresholds are **per assay**
   (`notes/variant-analysis.md`, `notes/lab-ops.md`).
4. **Samples = denominator, variants = numerator** — DISTINCT, don't fan out (`notes/grain.md`).
5. **Name the ClinVar version + genome build**; VUS is not a positive finding (`notes/coding-tuple.md`).
6. **Governance.** Default to aggregate; never output subject-linked variant calls; suppress counts
   < `min_cell_size`, strictly for rare variants/genes (`notes/governance-genomic-pii.md`).
7. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Lab volume / throughput** | `queries/sample_throughput.tql` · `notes/lab-ops.md` |
| **QC pass rate** | `queries/qc_pass_rate.tql` · `notes/lab-ops.md` |
| **Turnaround time / TAT / SLA** | `queries/turnaround_time.tql` · `notes/lab-ops.md` |
| **Variant yield per sample** | `queries/variant_yield.tql` · `notes/variant-analysis.md` |
| **Pathogenic rate / diagnostic yield** | `queries/pathogenic_variant_rate.tql` · `notes/variant-analysis.md` |
| **Coverage / sequencing depth** | `queries/coverage_adequacy.tql` · `notes/lab-ops.md` |
| **Call rate / genotyping quality** | `queries/call_rate.tql` · `notes/lab-ops.md` |
| **QC failures / rework / reruns** | `queries/qc_fail_rerun_rate.tql` · `notes/lab-ops.md` |
| **Assay mix / portfolio** | `queries/assay_mix.tql` |
| **Variant significance / type / gene rollups** | `dimensions/variant.tql` · `reference/terminology/` · `notes/coding-tuple.md` |
| **Counting samples vs subjects / re-draws** | `relations/sample.tql` · `notes/identity-resolution.md` |
| **What a term means (PASS, VUS, coverage, TAT)** | `notes/glossary.md` |
| **Why a sample/variant count looks doubled** | `notes/grain.md` |
| **Anything subject-linked / privacy / GINA / consent** | `notes/governance-genomic-pii.md` |
| **Setting up against a new warehouse / renaming tables** | `MIGRATION.md` · `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which systems are licensed/large vs public** | `LICENSING.md` · `notes/coding-tuple.md` |
| **Where a definition came from / cite a source** | `SOURCES.md` · `STANDARDS.md` |
| **How context is organized (org / persona / personal)** | `ana.md` |

## Repo map
```
ana.md                      context routing: org / persona / personal layers (read first)
config/org_context.md       agent instructions, per-deployment CONFIG, governance (genomic privacy)
SOURCES.md                  citation index — every standard/seed with URL
STANDARDS.md                data-model alignment (GA4GH / VCF / HGVS / HGNC / ClinVar / SO) + convergence
MIGRATION.md                re-point the starter at a new warehouse (+ field lessons)
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns
  dimensions/               grouping expressions (variant, assay, sample, time)
  filters/                  reusable predicates (compare + variant)
  queries/                  governed query surfaces (the metrics)
  notes/                    decision records, glossary, lab-ops/variant/grain/identity/coding
reference/terminology/      public classification seeds (ClinVar tiers, variant type, assay type)
databases/lims_core/        the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · dry-run prompt · golden-query fixtures
```

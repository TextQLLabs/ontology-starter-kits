# reference/terminology — public classification seeds

Seeds that turn raw variant/assay attributes into analyzable concepts. The `.tql` dimensions/filters
join to them. **Only free / public classification ships here**; large reference resources (full
ClinVar, HGNC, GENCODE) are fetched/structural (`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.clinical_significance` | ClinVar 5-tier → ordinal + reportable | ACMG/ClinVar (public scheme) | clinical_significance, ordinal, is_reportable |
| `terminology.variant_type` | variant class → group + SO term | Sequence Ontology (public) | variant_type, variant_group, so_term |
| `terminology.assay_type` | assay → category | seed (override per lab) | assay_type, category, description |
| `terminology.hgnc` | gene symbol → HGNC id/name | HGNC (public, free) | gene_symbol, hgnc_id, name |

## Public but large — fetch, don't hand-bundle the full resource
- **ClinVar** (full variant-level significance) — public/free but large + **versioned + reclassified**;
  fetch the release and pin the version (`notes/coding-tuple.md`). We ship only the 5-tier *scheme*.
- **HGNC** gene symbols, **GENCODE** annotations, **Sequence Ontology** — public; fetch current
  releases. We ship the small classification structure, not the full annotation.

## Why ship the structure, not the resource
Variant/gene rows + full annotations come from the customer's pipeline + public releases (pinned to
a build, e.g. GRCh38); we provide the small, public **classification logic** (significance tiers,
variant groups, assay categories). Same pattern as the healthcare starter.

## Build / refresh
```bash
python load_terminology.py            # writes clinical_significance.csv + variant_type.csv + assay_type.csv
python load_terminology.py --refs     # note public ClinVar / HGNC / SO release sources (not bundled)
```

# Schema mapping — validated against a synthetic genomics warehouse

The genomics ontology was validated **2026-06-23** against a synthetic genomics LIMS + variant
warehouse on Databricks (`wealth_advisory_demo.genomics_demo`), generated server-side with
deterministic SQL. The shipped `schema.tql` keeps the generic `genomics.*` template; this is the
validation overlay.

## Backing mapping
Column names match the ontology contract exactly → pure schema-prefix swap
(`genomics.*` → `wealth_advisory_demo.genomics_demo.*`):

| Logical backing | Physical | Notes |
|---|---|---|
| `sample` | `sample` (20,000) | ~85% reported, ~10% sequenced, ~5% failed; collection/received dates |
| `qc_metric` | `qc_metric` (20,000; 1:1 with sample) | coverage 20–129x, call_rate 0.90–0.999, qc_status pass/warn/fail; result_date = received + 10–24d |
| `assay` | `assay` (20,000) | WGS/WES/panel/RNA (panel weighted) |
| `variant` | `variant` (300,000) | over ~18k samples; ClinVar 5-tier (~3% P/LP); ~85% PASS; SNV/indel/CNV/SV |
| `analysis_end_date` | — | `DATE '2024-12-31'` |

`subject` / `gene` / `panel_target` / `sequencing_run` are referenced in schema.tql but not touched
by any surface, so they were not generated. Generation: `/tmp/gen_genomics.py` (deterministic).

## Hygiene fix applied (param shadowing)
Renamed `pathogenic_variant_rate`'s optional param `gene` → `gene_symbol` so it can never shadow the
`gene` table backing — applying the lesson from the clinical-trials validation (where a `study` param
shadowing the `study` table backing was a real bug). Genomics didn't actually collide (no surface
references the `${gene}` table), but the rename removes the latent risk.

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with realistic, internally-consistent values and the invariants held (assay-mix shares
sum to 1.0; QC pass+fail+warn ≈ 1; pathogenic samples ≤ sequenced; p90 TAT ≥ avg; variant yield
PASS-only). No subject-linked variant calls are emitted (privacy invariant).

## Validator note
`validate_tql.py`'s column manifest parses 2-part `schema.table`, not 3-part Databricks
`catalog.schema.table` (static `${ref}` resolution still passes). The live SQL run validated
columns/compilation.

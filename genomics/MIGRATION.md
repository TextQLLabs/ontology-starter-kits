# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any genomics LIMS / sequencing-ops / variant warehouse (Snowflake, Redshift, Databricks,
BigQuery). Budget: a half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, the **genome build + ClinVar version**, QC/status enums, assay types, and the extract date.

## Step 1 — Pin the genome build + ClinVar version (before editing)
Which reference build (GRCh37/GRCh38) were variants called on, and which ClinVar release classifies
them? Read `notes/coding-tuple.md` + `notes/variant-analysis.md`. Numbers aren't comparable across
builds/versions — pin both.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`subject`, `sample`, `assay`, `sequencing_run`, `qc_metric`, `variant`,
`gene`, `panel_target`). Set `analysis_end_date` to your extract date (Step 0).

## Step 3 — Resolve sample-vs-subject identity
Confirm sample_id vs subject_id are distinct and how samples map to subjects (re-draws,
tumor/normal); find any cross-system subject crosswalk (`notes/identity-resolution.md`). Record in
`databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.

## Step 5 — Fix dataset-specific literals & per-assay thresholds
- `qc_status`, `sample.status`, `variant.filter`, `clinical_significance`, `variant_type` enums
  (dry-run) → relations + filters.
- **Coverage + call-rate thresholds are per assay** (30x WGS vs 100x+ panels) — set them, don't
  blend (`notes/lab-ops.md`).
- Confirm `filter = 'PASS'` is the right PASS convention for your caller.

## Step 6 — Set privacy entitlements & governance
`config/org_context.md` CONFIG (`min_cell_size`) + `governance-genomic-pii.md` §0 identifier
inventory. **Define the gate**: which persona(s) may see subject-linked / rare-variant detail under
consent (genetic counseling / clinical reporting) vs aggregate-only defaults. Lab director + privacy sign off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: the reportable-finding policy (VUS in/out), per-assay thresholds, sample-type
taxonomy, the diagnostic-yield denominator. Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a lab-ops/bioinformatics owner, pin in `validation/golden-queries.md`
(`unverified` → `verified`) **with the genome build + ClinVar version + extract date**. Re-run on
every extract / ClinVar refresh; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **PASS-only or yield is garbage** — no-call/filtered records inflate counts. → `notes/variant-analysis.md`.
2. **ClinVar reclassifies** — diagnostic yield moves with the release; pin the version. → `notes/coding-tuple.md`.
3. **Genome build mismatches** make variants non-comparable — pin GRCh37/GRCh38. → `notes/coding-tuple.md`.
4. **Samples ≠ subjects** — re-draws and tumor/normal pairs fan out; pick the grain. → `notes/grain.md`.
5. **Thresholds are per assay** — a blended coverage/call-rate cut is meaningless. → `notes/lab-ops.md`.
6. **Validate mechanically, not by stakeholder.** → `validation/validate_tql.py`, Step 4 mandatory.

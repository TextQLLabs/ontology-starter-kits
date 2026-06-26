# Dry-run validation prompt (reusable, per warehouse)

The step that turns this ontology from *model-accurate* into *runs-on-your-data*: confirm real
table/column names, the genome build + ClinVar version, QC/filter enums, and the extract date, then
re-point `ontology/schema.tql`. Run once per connector — Step 0 of `MIGRATION.md`.

**How to use:** paste into a TextQL/Ana thread with the warehouse connector set. Replace `<SCHEMA>`
and adjust the table list. Paste output back into `validation/golden-queries.md`.

---

## Prompt to paste into Ana
```
Run each query against the <SCHEMA> connector and paste the raw result rows as text (no charts).

0) Data-extract date:
   SELECT MAX(result_date) FROM <SCHEMA>.qc_metric;

1) Tables present:
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>' ORDER BY 1;

2) Columns for the core entities (adapt names to step 1):
   SELECT table_name, column_name, data_type FROM information_schema.columns
   WHERE table_schema='<SCHEMA>'
     AND table_name IN ('subject','sample','assay','sequencing_run','qc_metric','variant','gene','panel_target')
   ORDER BY table_name, ordinal_position;

3) Sample vs subject (grain):
   SELECT COUNT(*) samples, COUNT(DISTINCT subject_id) subjects FROM <SCHEMA>.sample;

4) QC + sample status enums:
   SELECT qc_status, COUNT(*) FROM <SCHEMA>.qc_metric GROUP BY qc_status;
   SELECT status, COUNT(*) FROM <SCHEMA>.sample GROUP BY status;

5) Variant filter + significance + type values (analyze PASS only):
   SELECT filter, COUNT(*) FROM <SCHEMA>.variant GROUP BY filter ORDER BY 2 DESC LIMIT 10;
   SELECT clinical_significance, COUNT(*) FROM <SCHEMA>.variant GROUP BY clinical_significance;
   SELECT variant_type, COUNT(*) FROM <SCHEMA>.variant GROUP BY variant_type;

6) Assay mix + coverage scale (thresholds are per assay):
   SELECT assay_type, COUNT(*) FROM <SCHEMA>.assay GROUP BY assay_type;
   SELECT MIN(mean_coverage), AVG(mean_coverage), MAX(mean_coverage) FROM <SCHEMA>.qc_metric;

7) Genome build + ClinVar version (ask the bioinformatics owner or check a metadata table):
   SELECT table_name FROM information_schema.tables WHERE table_schema='<SCHEMA>'
     AND (table_name ILIKE '%build%' OR table_name ILIKE '%clinvar%' OR table_name ILIKE '%ref%version%');
```

---

## What each verifies → what to fix
| Q | Confirms | If different → fix |
|---|---|---|
| 0 | extract date | set `analysis_end_date` in `schema.tql` |
| 1–2 | core tables + real columns | repoint backings in `schema.tql`; fix column refs |
| 3 | sample vs subject grain | pick the right denominator (`notes/grain.md`) |
| 4 | QC/status enums | adjust literals in QC/throughput surfaces |
| 5 | PASS convention + significance/type values | align filters (`notes/variant-analysis.md`) |
| 6 | assay mix + coverage scale | set per-assay coverage/call-rate thresholds (`notes/lab-ops.md`) |
| 7 | genome build + ClinVar version | pin both in goldens (`notes/coding-tuple.md`) |

## After the dry run
1. Apply fixes as a small PR (table renames → `schema.tql` only).
2. **Run the validator (required):** `python3 validation/validate_tql.py`, then `--check-sql` into
   Ana or `--dsn … --explain`. Iterate until clean.
3. Run the surfaces, record results in `golden-queries.md` (`unverified` → `verified`) **with the
   genome build + ClinVar version + extract date**.
4. Assert the invariants there (rates ∈ [0,1]; pathogenic ≤ sequenced; PASS-only; etc.).

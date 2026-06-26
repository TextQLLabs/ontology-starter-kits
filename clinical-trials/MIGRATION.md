# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any CTMS / EDC export / clinical warehouse (Snowflake, Redshift, Databricks, BigQuery).
Budget: a half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, the SDTM mapping, status/severity enums, the MedDRA version, and the **data-cut** date.

## Step 1 — Confirm the SDTM mapping + data-cut (before editing)
Which tables hold DM (subject), AE, SV/visits, DV (deviations), and the EDC query store? Is there a
clean `enrollment_date` (vs consent/screen)? What's the data-cut? Read `notes/enrollment.md` +
`notes/grain.md`. This shapes every denominator.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`study`, `site`, `subject`, `visit`, `adverse_event`, `deviation`, `query`).
Set `analysis_end_date` to your data-cut (Step 0).

## Step 3 — Resolve subject identity + the MedDRA version
Confirm the canonical subject key (USUBJID) and map EDC/IRT/lab ids (`notes/identity-resolution.md`).
Pin the **MedDRA version** for SOC-level safety (`notes/coding-tuple.md`). Record in
`databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.

## Step 5 — Fix dataset-specific literals
- `status` (subject), `severity`/`serious` (AE), `category`/`severity` (deviation), query `status`
  enums (dry-run) → relations + filters.
- "Enrolled" definition (randomization vs first-dose) → confirm `enrollment_date` semantics.
- `loss_date`-style accident dates n/a here; use the data-cut for ages.

## Step 6 — Set blinding entitlements & governance
`config/org_context.md` CONFIG (`min_cell_size`) + `governance-blinding-pii.md` §0 identifier
inventory. **Define the blinding gate**: which persona(s) may see arm-level / unblinded analysis
(usually only `unblinded_dsmb` / unblinded stats) in `ana.md` / `behaviors/<role>/`. QA/biostat sign off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: the "enrolled" definition, deviation importance categories, query types, status
codelist. Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a clin-ops/DM owner, pin in `validation/golden-queries.md`
(`unverified` → `verified`) **with the data-cut + MedDRA version**. Re-run on every data-cut; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **Enrolled ≠ screened ≠ randomized.** Most denominators are *enrolled*; screen-fail uses *screened*. → `notes/enrollment.md`.
2. **Severity (CTCAE) ≠ seriousness (SAE).** Different axes; don't conflate. → `notes/safety.md`.
3. **Subjects are the denominator, events the numerator** — DISTINCT subjects, don't fan out. → `notes/grain.md`.
4. **NEVER split by arm in a blinded trial** — it can unblind the study. Gate it. → `notes/governance-blinding-pii.md`.
5. **Ages anchor on the data-cut**, not the wall clock; MedDRA up-versions mid-study. → `notes/coding-tuple.md`.
6. **Validate mechanically, not by stakeholder.** → `validation/validate_tql.py`, Step 4 mandatory.

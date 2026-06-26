# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any policy-admin / claims / actuarial warehouse (Snowflake, Redshift, Databricks,
BigQuery). Budget: a half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, premium earning, claim/reserve fields, status enums, and the data horizon.

## Step 1 — Determine your premium & claim grain (before editing)
Is premium stored **earned** (a period series) or only **written** at inception (you must earn it
pro-rata)? Is "incurred" available as paid + case reserve? Read `notes/premium-definition.md` +
`notes/reserve-definition.md`. This shapes every ratio.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`policy`, `premium`, `claim`, `coverage`, `policyholder`, `producer`,
`claim_txn`). Set `analysis_end_date` to your data horizon (Step 0).

## Step 3 — Resolve identity
Find the party/household master; resolve multi-policy insureds before counting insureds
(`notes/identity-resolution.md`). Confirm whether renewal is a `renewal_status` flag or a
successor-policy link (affects `retention_rate`). Record verdicts in `databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.
Re-run until clean.

## Step 5 — Fix dataset-specific literals
- `line_of_business`, `status`, `renewal_status`, `cause_of_loss` enumerations (dry-run) → relations + filters.
- Premium earning: if only written premium exists, add an earned-premium derivation.
- `loss_date` vs `report_date` for accident-year vs calendar-year (`notes/loss-ratio-definition.md`).

## Step 6 — Tune governance & entitlements
`config/org_context.md` CONFIG (`min_cell_size`) + `governance-pii.md` §0 identifier inventory +
§2 fair-pricing. Define **persona entitlements** (who reaches claimant/medical/reserve grain) in
`ana.md` / `behaviors/<role>/`. Compliance signs off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: loss-ratio basis (net vs gross, w/ or w/o LAE), reserve definitions, retention
basis (policy vs premium), in-force definition. Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a business owner, pin in `validation/golden-queries.md`
(`unverified` → `verified`). Re-run on every schema/seed change; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **Written-vs-earned distorts ratios.** Using written premium as the loss-ratio denominator
   flatters a growing book. → `notes/premium-definition.md`.
2. **Paid-only understates losses.** Incurred (paid + case reserve) is governed; and even incurred
   excludes IBNR. → `notes/reserve-definition.md`.
3. **Coverage fan-out doubles policy counts.** A policy has many coverages — anchor on policy.
   → `notes/grain.md`.
4. **Counting insureds by policyholder_id overcounts** multi-policy customers. → `notes/identity-resolution.md`.
5. **Validate mechanically, not by stakeholder.** `information_schema` + a compile test catch the
   structural bugs. → `validation/validate_tql.py`, Step 4 mandatory.

# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any property-management / asset-management book of record (Yardi, MRI, RealPage, Entrata)
on any warehouse (Snowflake, Redshift, Databricks, BigQuery). Budget: a half-day with warehouse
access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, the rent basis (contractual vs market), the billed/paid ledger fields, status/renewal
enums, NOI inputs, and the data horizon. Yardi exports differ from MRI which differ from RealPage —
discover, don't assume.

## Step 1 — Determine your grain (before editing)
Is rent stored as **contractual in-place** rent on the lease (`monthly_rent`), or only as **market/
asking** rent on the unit (`market_rent`)? Is the ledger one row **per lease / period / charge**
(so `amount_billed`/`amount_paid` aggregate cleanly), or pre-aggregated? Is `property_financial` a
true monthly P&L with income and operating expense split out? Read `notes/occupancy-rent.md`,
`notes/collections.md`, and `notes/noi-definition.md`. This shapes every metric. Vendor notes:
Yardi GL/charge codes, MRI's commercial vs residential split, RealPage unit-status conventions,
Entrata's ledger model.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`property`, `unit`, `lease`, `tenant`, `ledger`, `property_financial`,
`work_order`, `owner`). Set `analysis_end_date` to your reporting horizon (Step 0) — it is the
as-of date, not the wall clock.

## Step 3 — Resolve joins & ownership
Confirm the hierarchy keys (`property_id` → `unit_id` → `lease_id`, `tenant_id`) and that the ledger
joins back to the lease. Find the owner/fund master and confirm whether you segregate by `owner_id`
before aggregating across managed portfolios. Confirm whether renewal is a `renewal_status` flag or
a successor-lease link (affects `renewal_rate`). Record verdicts in `databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.
Re-run until clean. (This is the step that catches a generator/ETL column-name mismatch like the
`billed` vs `amount_billed` bug found during synthetic validation — see `validation/golden-queries.md`.)

## Step 5 — Fix dataset-specific literals
- `property_type`, unit `status` (occupied/vacant/down), lease `status`, `renewal_status`,
  work-order `status`/`category` enumerations (dry-run) → relations + filters.
- Rent basis: keep **contractual** `lease.monthly_rent` (rent roll) distinct from **market**
  `unit.market_rent` (loss-to-lease) — `notes/occupancy-rent.md`.
- Charge classification (rent/CAM/utility/recoverable) → `reference/terminology/charge_type.csv`.

## Step 6 — Tune governance & entitlements
`config/org_context.md` CONFIG (`min_cell_size`) + `notes/governance-pii-fairhousing.md` identifier
inventory (tenant name/SSN/demographics) + **Fair Housing Act** guardrails (never analyze or output
protected-class attributes in leasing/pricing/screening). Define **persona entitlements** (who
reaches tenant/ledger-arrears grain) in `ana.md` / `behaviors/<role>/`, and **owner/fund
segregation** for multi-owner managers. Compliance signs off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: occupancy basis (physical vs economic), rent basis (contractual vs market),
NOI definition (what's in operating expense; debt/capex/depreciation below the line), collections
vs delinquency window, renewal basis (lease vs rent). Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a business owner (asset management / property accounting), pin in
`validation/golden-queries.md` (`unverified` → `verified`). Re-run on every schema/seed change;
alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **Contractual-vs-market rent distorts the rent roll.** Reporting `unit.market_rent` as the rent
   roll inflates a book with loss-to-lease. The rent roll is **in-place contractual** rent.
   → `notes/occupancy-rent.md`.
2. **Physical vs economic occupancy.** Physical occupancy counts occupied units; it is not the same
   as economic occupancy (rent collected / gross potential rent). Exclude `down`/offline units from
   the denominator. → `notes/occupancy-rent.md`.
3. **NOI excludes debt, capex, depreciation, tax.** Folding any below-the-line item into operating
   expense breaks NOI margin and the opex-ratio complement. → `notes/noi-definition.md`.
4. **Unit fan-out and ledger fan-out double counts.** A property has many units; a lease has many
   ledger rows — anchor each metric on its grain. → `notes/grain.md`.
5. **Validate mechanically, not by stakeholder.** `information_schema` + a compile test catch the
   structural bugs (e.g. a ledger column named `billed` instead of `amount_billed`).
   → `validation/validate_tql.py`, Step 4 mandatory.

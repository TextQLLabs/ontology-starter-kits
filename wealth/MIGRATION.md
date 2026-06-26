# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any custody / portfolio-accounting / book-of-record warehouse (Snowflake, Redshift,
Databricks, BigQuery). Budget: a half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, snapshot cadence, the flow column, currency, identifiers, and the data horizon.

## Step 1 — Determine your grain & cadence (before editing)
Daily vs month-end snapshots? Is `account_value` a clean series with isolated `net_external_flow`?
Read `ontology/notes/grain.md`. This shapes AUM and every return.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`client`, `account`, `account_value`, `position`, `security`, `transaction`,
`benchmark_return`, `fee`). Point `household_grain` at your relationship master if you have one.
Set `analysis_end_date` to your data horizon (Step 0).

## Step 3 — Resolve identity
Find the household/relationship layer; point `household_grain` and collapse on the resolved id
before counting clients or AUM (`ontology/notes/identity-resolution.md`). Record the verdict in
`databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.
Re-run until clean. This catches the typo'd-backing, wrong-alias, and missing-column bug classes
before they reach a stakeholder.

## Step 5 — Fix dataset-specific literals
- `txn_type` / `flow_type` values for flows (dry-run Q8) → `relations/transaction.tql`.
- `asset_class` / `account_type` / `mandate` enumerations → relations + filters.
- Identifier choice: prefer `figi`; if only CUSIP/ISIN, adjust joins (`notes/coding-tuple.md`).

## Step 6 — Tune governance & entitlements
`config/org_context.md` CONFIG (`min_cell_size`) + `governance-mnpi-pii.md` §0 identifier inventory.
Define **persona entitlements** (who reaches position grain / restricted lists) in `ana.md` /
`behaviors/<role>/`. Compliance signs off here.

## Step 7 — Localize the vocabulary
`ontology/notes/glossary.md`: AUM vs AUA inclusion, gross vs net return/fees, composite definitions,
benchmark assignments. Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a business owner, pin in `validation/golden-queries.md`
(`unverified` → `verified`). Re-run on every schema/seed change; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **The snapshot-grain trap.** Summing `position.market_value` across snapshot dates multiplies
   AUM. → `notes/grain.md` + the one-`as_of_date` discipline.
2. **Dirty flows void returns.** If `net_external_flow` mixes market movement with client cash, TWR
   and MWR are both wrong. → `notes/return-definition.md`.
3. **Ticker ≠ identity.** Joining feeds on `ticker` mismatches across venues and time. Join on FIGI.
   → `notes/coding-tuple.md`.
4. **Counting before resolving identity double-counts** clients/AUM across custodians & households.
   → `notes/identity-resolution.md`.
5. **Validate mechanically, not by stakeholder.** Every bug above is catchable from
   `information_schema` + a compile test. → `validation/validate_tql.py`, Step 4 mandatory.

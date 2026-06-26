# MIGRATION — re-point this starter at YOUR warehouse in 8 steps

This repo is built on one asymmetry seen across deployments: teams keep ~100% of the **structure**
and replace ~100% of the **data model**. The skeleton (taxonomy, routing, governed surfaces,
classification pattern, governance) is the asset; any hardcoded schema is a liability. So the
physical model is quarantined in **one file** — `ontology/schema.tql` — and this is the checklist.

Works for any commercial-analytics warehouse (Snowflake, Redshift, Databricks, BigQuery). Budget: a
half-day with warehouse access; most of it is verification.

## Step 0 — Discover (nothing trusted yet)
Attach the connector (read-only) and run `validation/dry-run-prompt.md`. It inventories tables/
columns, the Rx vendor + vintage, sales gross/net fields, status/tier enums, and the data horizon.

## Step 1 — Identify the licensed Rx feed + its vintage (before editing)
Which vendor (IQVIA/Symphony), what grain (prescriber×product×month?), and how is it **restated**
(projection factors, alignment vintage)? Read `notes/grain.md` + `notes/rx-metrics.md`. This shapes
volume, share, and every trend.

## Step 2 — Re-point `ontology/schema.tql` (the ONLY file with physical names)
Repoint each backing (`product`, `hcp`, `rx`, `sales`, `call_activity`, `formulary`, `payer_plan`,
`territory`, `rep`). Set `analysis_end_date` to your data horizon (Step 0).

## Step 3 — Resolve HCP identity + alignment
Find the HCP master / vendor-id crosswalk; resolve to a master HCP id before counting prescribers
(`notes/identity-resolution.md`). Pin the territory-alignment vintage. Record verdicts in
`databases/<schema>/README.md`.

## Step 4 — Validate before you trust (required)
```bash
python3 validation/validate_tql.py                 # static: every ${ref} resolves
python3 validation/validate_tql.py --check-sql      # paste into Ana: rows = missing columns
python3 validation/validate_tql.py --dsn "<dsn>" --explain   # live column check + compile test
```
Column renames → the affected `relations/*.tql` / `queries/*.tql`; table renames → `schema.tql` only.

## Step 5 — Fix dataset-specific literals & the market basket
- `is_own`, `market_id`, `therapeutic_area`, `target_tier`, `access_status` enums → relations + filters.
- **Define the market basket(s)** — the competitive set for share is a governed business decision
  (`notes/rx-metrics.md`); don't ship a guess.
- Rx metric availability: confirm TRx/NRx/NBRx are all present, or note which are missing.

## Step 6 — Tune governance & entitlements
`config/org_context.md` CONFIG (`min_cell_size`) + `governance-hcp-pii.md` §0 HCP-identifier
inventory. Define **persona entitlements** (who reaches prescriber-level Rx / samples / HCP spend)
in `ana.md` / `behaviors/<role>/`. Compliance + the Rx vendor's use-restrictions sign off.

## Step 7 — Localize the vocabulary
`notes/glossary.md`: the market basket, gross-vs-net basis, decile market, target-list definition,
favorable-access tiers. Keep the term → definition → source pattern.

## Step 8 — Pin golden values
Run each surface, confirm with a business owner, pin in `validation/golden-queries.md`
(`unverified` → `verified`) **with the data vintage**. Re-run on every schema/vintage change; alert on drift.

---

# Appendix — field lessons (deployment-agnostic)
1. **TRx vs NBRx hide turning points.** Flat TRx can mask collapsing NBRx. Name the metric. → `notes/rx-metrics.md`.
2. **Gross ≠ revenue.** GTN erosion is often 40–70%; report net. → `notes/gross-to-net.md`.
3. **Different grains don't join row-to-row.** Rx (prescriber), sales (territory), calls (events). → `notes/grain.md`.
4. **Licensed Rx is restated** — the same query gives different history next delivery. Pin the vintage. → `notes/grain.md`.
5. **Counting prescribers across feeds double-counts** without identity resolution. → `notes/identity-resolution.md`.
6. **Validate mechanically, not by stakeholder.** → `validation/validate_tql.py`, Step 4 mandatory.

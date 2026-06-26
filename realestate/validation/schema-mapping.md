# Schema mapping — validated against a synthetic `property_core` warehouse

The real-estate ontology was validated **2026-06-23** against a **synthetic property-management
warehouse** on Databricks (`wealth_advisory_demo.realestate_demo`), generated server-side with
deterministic SQL (hash-based pseudo-random). This records the mapping + generation so the run is
reproducible. The shipped `ontology/schema.tql` keeps the generic `core.*` template; this is the
validation overlay.

## Backing mapping
Column names were designed to match the ontology contract exactly, so the overlay is a pure
schema-prefix swap (no renaming subqueries):

| Logical backing (`schema.tql`) | Physical (`wealth_advisory_demo.realestate_demo`) |
|---|---|
| `property` | `property` (500; property_type/market mix, owner_id) |
| `unit` | `unit` (50k; ~100 units/property; status occupied/vacant/down) |
| `lease` | `lease` (60k; start/end terms, monthly_rent, status, renewal_status, lease_type) |
| `tenant` | `tenant` (residential/commercial mix) |
| `ledger` | `lease_ledger` (500k; 1 / lease / period / charge; amount_billed, amount_paid, due_date) |
| `property_financial` | `property_financial` (6k; 1 / property / month; rental_income, other_income, operating_expense) |
| `work_order` | `work_order` (80k; opened/closed dates, category, status, cost) |
| `owner` | `owner` (fund / sponsor) |
| `analysis_end_date` | `DATE '2024-12-31'` |

Generation script: `/tmp/gen_re.py` (deterministic; rerun to rebuild identically). The synthetic
schema is left in place as a reusable real-estate validation target (sibling of `wealth_advisory_demo`).

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values and the invariants held (opex_ratio + noi_margin ≈ 1;
all rates ∈ [0,1]; expiring leases ⊆ in-force rent roll; occupancy is physical, with `down` units
excluded from the denominator).

## Issue found & fixed during validation
- **The synthetic ledger generator emitted `billed` instead of `amount_billed`.** The ontology
  contract (`schema.tql`, `relations/ledger.tql`, and the `collections_rate` / `delinquency_rate`
  surfaces) references `${ledger}.amount_billed`. The live column check (`--check-sql`) returned the
  missing column, and the two ledger surfaces failed to compile until the generator was corrected to
  `amount_billed`. **The ontology was correct; the synthetic data was wrong** — the exact
  table-/column-exists bug class the validator is built to catch. Fixed in the generator; no
  ontology change.

## Validator note (Unity Catalog 3-part names)
`validate_tql.py`'s column manifest / `--check-sql` parses 2-part `schema.table` names; it does not
build a manifest for 3-part `catalog.schema.table` Databricks names (static `${ref}` resolution
still passes). The live run via the SQL API was used to validate columns/compilation here.

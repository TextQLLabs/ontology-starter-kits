# Schema mapping — validated against a synthetic P&C carrier warehouse

The insurance ontology was validated **2026-06-18** against a **synthetic P&C carrier warehouse** on
Databricks (`wealth_advisory_demo.pc_carrier_demo`), generated server-side with deterministic SQL
(hash-based pseudo-random). This records the mapping + generation so the run is reproducible. The
shipped `ontology/schema.tql` keeps the generic `policy.*` template; this is the validation overlay.

## Backing mapping
Column names were designed to match the ontology contract exactly, so the overlay is a pure
schema-prefix swap (no renaming subqueries):

| Logical backing | Physical (`wealth_advisory_demo.pc_carrier_demo`) |
|---|---|
| `policyholder` | `policyholder` (30k) |
| `producer` | `producer` (500) |
| `policy` | `policy` (50k; effective 2023-01…2024-12, 12-mo terms, renewal_status mix) |
| `coverage` | `coverage` (~100k; 1–3 perils/policy) |
| `premium` | `premium_earned` (600k; monthly earned = written/12, +commission 10%, +uw_expense 15%) |
| `claim` | `claim` (13k; loss_date 2024, ~30% open w/ case reserves, incurred = paid + reserve) |
| `analysis_end_date` | `DATE '2024-12-31'` |

Generation script: `/tmp/gen_pc.py` (deterministic; rerun to rebuild identically). The synthetic
schema is left in place as a reusable insurance validation target (sibling of `wealth_advisory_demo`).

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values and the invariants held (combined = loss + expense;
incurred ≥ paid; PIF identical across `claim_frequency` and `policies_in_force`; retention ∈ [0,1]).

## Issue found & fixed during validation
- **`earned_premium` summed `written_premium` off the monthly earned series → ~12× inflated**
  ($2.08B vs the true ~$173M). Written premium is booked once at inception and repeats per earned
  row. Fixed: `earned_premium.tql` now reports earned + distinct policies; written/in-force premium
  comes from the policy grain (`policies_in_force` / `new_business_premium`).

## Validator note (Unity Catalog 3-part names)
`validate_tql.py`'s column manifest / `--check-sql` parses 2-part `schema.table` names; it does not
build a manifest for 3-part `catalog.schema.table` Databricks names (static `${ref}` resolution
still passes). The live run via the SQL API was used to validate columns/compilation here.

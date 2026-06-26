# Schema mapping — validated against a synthetic commercial warehouse

The biopharma ontology was validated **2026-06-23** against a synthetic commercial warehouse on
Databricks (`wealth_advisory_demo.biopharma_demo`), generated server-side with deterministic SQL
(hash-based pseudo-random). The shipped `schema.tql` keeps the generic `commercial.*` template; this
is the validation overlay.

## Backing mapping
Column names match the ontology contract exactly, so the overlay is a pure schema-prefix swap
(`commercial.*` → `wealth_advisory_demo.biopharma_demo.*`):

| Logical backing | Physical | Notes |
|---|---|---|
| `product` | `product` (60) | 10 markets; ~20% `is_own` |
| `hcp` | `hcp` (5,000) | decile 1-10, target_tier A/B/C/no_see |
| `payer_plan` | `payer_plan` (200) | channel + lives |
| `rx` | `rx_fact` (600k) | hcp × product × month; trx, nrx=0.35·trx, nbrx=0.5·nrx; Rx touches ~70% of HCPs (realistic coverage) |
| `sales` | `sales_fact` (50k) | gross = units·WAC; net = gross·(1−gtn), gtn 0.30–0.59 |
| `call_activity` | `call_activity` (150k) | calls touch ~70% of HCPs |
| `formulary` | `formulary` (12k @ 2024-12-31) | tier + access_status; joined to payer_plan lives |
| `analysis_end_date` | — | `DATE '2024-12-31'` |

`market` / `hco` / `territory` / `rep` backings are referenced in schema.tql but not touched by any
surface (the metrics use the `market_id`/`territory_id` columns on the facts), so they were not
generated. Generation: `/tmp/gen_biopharma.py` (deterministic; rerun to rebuild).

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values; invariants held (nbrx ≤ nrx ≤ trx; net ≤ gross;
share/reach/coverage ∈ [0,1]; `sales_revenue` gross/net match `gross_to_net` exactly).

## Notes from the run
- Rx/calls were intentionally generated over a **~70% HCP subset** so `decile_coverage` (0.71) and
  `reach` (0.70) reflect realistic gaps rather than saturating at 1.0.
- `formulary_access` `covered_lives` is the sum over (product × plan) formulary rows (lives counted
  per product), not unique lives — the **ratio** (favorable/covered = 0.42) is the governed metric;
  on a real feed, weight by distinct plan lives per product.
- Validator note: `validate_tql.py`'s column manifest parses 2-part `schema.table`, not 3-part
  Databricks `catalog.schema.table` (static `${ref}` resolution still passes). The live SQL run
  validated columns/compilation.

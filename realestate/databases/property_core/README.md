# Database: `core` (reference model) — NOT YET VALIDATED

The reference physical model the ontology is authored against — a generic **property-management +
asset-management** book of record (the shape a Yardi/MRI/RealPage/Entrata export lands in). ⚠️ This
documents the *reference* model, not your warehouse; **copy this folder shape and rewrite it for
yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render) and
> **validated live against a synthetic `property_core` warehouse** (`validation/schema-mapping.md`,
> `validation/golden-queries.md`); **not yet run against a live customer connector** — confirm
> names/values via `validation/dry-run-prompt.md`.

## Join keys
- **property_id** · **unit_id** · **lease_id** · **tenant_id** (hierarchy: property → unit → lease)

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `property` | 1 / property | property_id, name, property_type, market, region, units_count, rentable_sqft, acquisition_date, status, owner_id |
| `unit` | 1 / leasable unit | unit_id, property_id, unit_type, sqft, market_rent, status (occupied/vacant/down) |
| `lease` | 1 / lease | lease_id, unit_id, property_id, tenant_id, start_date, end_date, monthly_rent, status, renewal_status, lease_type |
| `tenant` | 1 / tenant | tenant_id, tenant_type (residential/commercial), segment, move_in_date, move_out_date |
| `lease_ledger` | 1 / lease / period / charge | lease_id, period_month, charge_type, amount_billed, amount_paid, due_date |
| `property_financial` | 1 / property / month | property_id, period_month, rental_income, other_income, operating_expense |
| `work_order` | 1 / maintenance work order | work_order_id, property_id, unit_id, category, opened_date, closed_date, status, cost |
| `owner` | 1 / owner-fund | owner_id, fund, sponsor |

## Synthetic `property_core` validation estate (the live run)
The model was validated against a deterministic synthetic warehouse on Databricks
(`wealth_advisory_demo.realestate_demo`); row counts: property **500** / unit **50k** / lease **60k**
/ lease_ledger **500k** / property_financial **6k** / work_order **80k**. Horizon **2024-12-31**.
Mapping, generation, and the one bug found (synthetic generator emitted `billed` instead of
`amount_billed`; the ontology was correct) are recorded in `validation/schema-mapping.md` and
`validation/golden-queries.md`.

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Rent basis**: contractual in-place rent (`lease.monthly_rent`) for the rent roll; market/asking
  rent (`unit.market_rent`) for loss-to-lease — keep them distinct (`notes/occupancy-rent.md`).
- **Ledger**: are `amount_billed`, `amount_paid`, and `due_date` all present, one row per
  lease/period/charge? (`notes/collections.md`)
- **NOI inputs**: `rental_income` + `other_income` − `operating_expense`, with debt service / capex /
  depreciation / tax **excluded** from operating expense (`notes/noi-definition.md`).
- **Status / renewal enums**: real values for `unit.status` (occupied/vacant/down), `lease.status`,
  `lease.renewal_status`, `work_order.status`.
- **Renewal modeling**: a `renewal_status` flag, or a successor-lease link? (affects `renewal_rate`)
- **Ownership**: an owner/fund master for multi-owner managers? Segregate by `owner_id`
  (`notes/governance-pii-fairhousing.md`).
- **Licensed feeds**: where do CoStar/RealPage/Yardi Matrix market rents come from? (`LICENSING.md`)

Per-table detail: add `tables/*.md` as you document the customer's real schema.

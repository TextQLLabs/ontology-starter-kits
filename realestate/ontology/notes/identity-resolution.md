# Identity resolution — the property → unit → lease → tenant chain

**Status:** Adopted · **Applies to:** every join across the hierarchy · **Pairs with:** `notes/grain.md`

The model is a clean hierarchy held together by four join keys. Most fan-out bugs (`notes/grain.md`)
are really *which key joins to which, and is it 1:1 or 1:N*. Verify the keys and cardinalities on
re-point before trusting any cross-grain number.

## The join keys and the chains
| Key | Lives on (PK) | Referenced as FK by | Cardinality |
|---|---|---|---|
| `property_id` | `property` | `unit`, `lease`, `property_financial`, `work_order` | 1 property : N units / leases / months / WOs |
| `unit_id` | `unit` | `lease`, `work_order` (nullable) | 1 unit : N leases over time; ~1 in force at a date |
| `lease_id` | `lease` | `lease_ledger` | 1 lease : N ledger rows (period × charge) |
| `tenant_id` | `tenant` | `lease` | 1 tenant : N leases (renewals, multiple units) |
| `owner_id` | `owner` | `property` | 1 owner/fund : N properties (segregation key) |

**The chains:**
- `unit → property`: `unit.property_id = property.property_id` (every unit rolls to one property).
- `lease → unit → property`: `lease.unit_id = unit.unit_id`, and `lease` *also* carries
  `property_id` directly. Prefer the denormalized `lease.property_id` for property rollups (the
  surfaces do — e.g. `rent_roll.tql` joins `lease` to `property` directly); use `lease.unit_id` when
  you need unit attributes (`sqft`, `market_rent`).
- `ledger → lease (→ unit → property)`: `lease_ledger.lease_id = lease.lease_id`. The ledger has no
  `property_id`; reach property through `lease`.
- `work_order → property` directly; `work_order.unit_id` is **nullable** (property-level/common-area
  work) — don't INNER JOIN WOs to `unit` or you drop building-level work.

## What to do on re-point
1. **Confirm each PK is unique** (1 row per id) — a non-unique `unit_id` or `lease_id` silently
   fans out:
   ```sql
   SELECT unit_id, COUNT(*) c FROM core.unit GROUP BY unit_id HAVING COUNT(*) > 1;  -- expect 0 rows
   ```
2. **Verify FK overlap** — does every `unit.property_id` resolve to a `property`? Orphan FKs drop
   rows on INNER JOIN:
   ```sql
   SELECT COUNT(*) FROM core.unit u LEFT JOIN core.property p USING (property_id)
     WHERE p.property_id IS NULL;  -- expect 0
   ```
   Repeat for `lease.unit_id → unit`, `lease.tenant_id → tenant`, `ledger.lease_id → lease`,
   `property.owner_id → owner`.
3. **Confirm "one lease in force per unit at a date."** Multiple active leases on one unit covering
   the same date means data-quality (overlapping terms) or a different model (e.g. coworking/
   licenses) — `rent_roll.tql` and occupancy assume one. Check with the `in_force_at` predicate.
4. **Tenant identity across leases.** A returning/renewing tenant may appear under a new `tenant_id`
   per lease in some systems; if you need true tenant counts (retention by household, tenant LTV),
   confirm whether a tenant master / crosswalk resolves them — otherwise per-tenant metrics
   over-count, the same way insurance over-counts multi-policy insureds.

## Governance
`property_id`/`unit_id`/`lease_id`/`tenant_id`/`owner_id` are direct identifiers — join keys only,
never output (`notes/governance-pii-fairhousing.md` §0). Suppress tenant/unit/lease counts below `min_cell_size`.
`owner_id` additionally **partitions** access (§4), it is not a free grouping dimension.

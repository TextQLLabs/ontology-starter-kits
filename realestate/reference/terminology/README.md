# reference/terminology — public classification seeds

Seeds that turn raw property/charge attributes into analyzable concepts. The `.tql`
dimensions/filters join to them. **Only free / public classification ships here**; licensed market
data (CoStar, RealPage market analytics) is structural-only (`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.property_type` | property type → sector | public convention (override per portfolio) | property_type, sector, description |
| `terminology.charge_type` | charge type → revenue/recoverable grouping | public convention | charge_type, grouping, is_recoverable |
| `terminology.cbsa_market` | market → CBSA + region | US Census CBSA (public) | market, cbsa, region |

## Licensed — source from the customer's feed (DO NOT bundle)
- **CoStar / RealPage / Yardi Matrix** market rents, comps, and submarket analytics — vendor-licensed
  market data. Modeled structurally (e.g. `unit.market_rent` can come from the customer's licensed
  feed); we never bundle it.

## Why ship the structure, not the data
Property/unit/lease rows come from the customer's property-management system (Yardi/MRI/RealPage/
Entrata); we provide the small, public **grouping logic** (sector rollup, recoverable-charge
classification, CBSA geography). Same pattern as the healthcare starter.

## Build / refresh
```bash
python load_terminology.py            # writes property_type.csv + charge_type.csv
python load_terminology.py --cbsa     # note the public US Census CBSA source
```

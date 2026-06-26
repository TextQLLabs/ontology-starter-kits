# reference/terminology — public classification seeds

Seeds that turn raw instrument/counterparty/venue attributes into analyzable concepts. The `.tql`
dimensions/filters join to them. **Only free / public classification convention ships here**;
licensed market & reference data (Bloomberg, Refinitiv, rating-agency feeds) is structural-only
(`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.asset_class` | asset class → super-asset-class + desk grouping | public convention (override per division) | asset_class, super_asset_class, desk_grouping |
| `terminology.cpty_rating` | rating → grade (IG/HY) + numeric notch | public rating-scale convention | rating, grade, notch |
| `terminology.venue` | venue → venue type (lit/dark/OTC) + MIC region | public MIC convention | venue, venue_type, mic_region |

## Licensed — source from the customer's feed (DO NOT bundle)
- **Bloomberg / Refinitiv / rating-agency feeds** instrument reference, issuer hierarchies, and the
  authoritative rating mapping — vendor-licensed reference data. Modeled structurally (e.g.
  `instrument.issuer`, `counterparty.rating` can come from the customer's licensed feed); we never
  bundle it. The `cpty_rating` seed here is a generic public-scale convention, not an agency feed.

## Why ship the structure, not the data
Instrument / book / trade / position rows come from the customer's execution, position, and
reference systems; we provide the small, public **grouping logic** (super-asset-class rollup,
IG/HY classification, lit/dark/OTC venue typing). Same pattern as the healthcare & real-estate
starters.

## Build / refresh
```bash
python load_terminology.py            # writes asset_class.csv + cpty_rating.csv + venue.csv
```

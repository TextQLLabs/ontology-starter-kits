# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — `asset_class`, `cpty_rating`, `venue`) are **not**
written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins it to a
read-only warehouse pull in memory. Nothing is created or loaded in the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** trading/market-data connectors (execution stores, position/risk systems, P&L/PAA stores,
reference-data masters) are typically read-only, and a markets division does not want analytics
artifacts written into the book of record. Federation keeps it pristine and the grouping logic
versioned in git. It also keeps the licensed/regulated boundary clean — the seeds are **public
classification convention only**, never vendor reference data (`reference/terminology/README.md`,
`LICENSING.md`).

## What each seed adds (the rollups, not the facts)
| Seed (`schema.tql` backing) | Join | Adds |
|---|---|---|
| `asset_class_ref` (`terminology.asset_class`) | `ac.asset_class = i.asset_class` | `super_asset_class` (equities / fixed_income / macro rollup) + `desk_grouping` — the asset-class → super-asset-class cut (`dimensions/instrument.tql` `by_super_asset_class`) |
| `cpty_rating_ref` (`terminology.cpty_rating`) | `cr.rating = c.rating` | `grade` (IG / HY) + numeric `notch` — public rating-scale convention for IG/HY classification and rating-distribution cuts |
| `venue_ref` (`terminology.venue`) | `v.venue = t.venue` | `venue_type` (lit / dark / OTC) + `mic_region` (AMER / EMEA / APAC / GLOBAL) — execution-venue typing |

**Note on the default surfaces:** the shipped query surfaces filter and group on attributes **on the
fact / reference tables directly** (`instrument.asset_class`, `instrument.sector`, `book.desk`,
`trade.venue`, `counterparty.rating`), so they run with **zero terminology dependency**. The seeds
add the *rollups* — the super-asset-class grouping, the IG/HY grade, the lit/dark/OTC venue type —
which you join federated only when a question needs them. Mirrors the healthcare & real-estate
starters' seed-free default path.

## When to materialize instead (Path 2)
Only if the customer wants a seed as a real table for BI tools — run the loader
(`reference/terminology/load_terminology.py`) with write access. Default stays federated.

## These are public conventions, not licensed reference data
The `cpty_rating` seed is a **generic public IG/HY scale convention**, *not* a rating-agency feed; the
`asset_class` and `venue` seeds are public grouping/MIC conventions. **Override per division** — every
desk's super-asset-class rollup and desk grouping is bespoke. Licensed market & reference data
(Bloomberg / Refinitiv instrument reference, issuer hierarchies, authoritative agency ratings) is
modeled **structurally** (e.g. `instrument.issuer`, `counterparty.rating` can be fed from the
customer's licensed feed) but **never bundled** (`reference/terminology/README.md`, `LICENSING.md`).

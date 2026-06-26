# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — `property_type`, `charge_type`, `cbsa_market`) are
**not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins it
to a read-only warehouse pull in memory. Nothing is created or loaded in the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** property-management connectors (Yardi/MRI/RealPage/Entrata) are typically read-only, and
managers don't want analytics artifacts written into the book of record. Federation keeps it
pristine and the grouping logic versioned in git.

## What each seed adds (the rollups, not the facts)
| Seed (`schema.tql` backing) | Join | Adds |
|---|---|---|
| `property_type_ref` (`terminology.property_type`) | `pt.property_type = p.property_type` | `sector` rollup (residential / commercial / industrial) — `dimensions/property.tql` |
| `charge_type_ref` (`terminology.charge_type`) | `ct.charge_type = g.charge_type` | `grouping` (base_rent / recoverable / other_income) + `is_recoverable` — revenue/recovery classification (`notes/collections.md`) |
| `market_ref` (`terminology.cbsa_market`) | `m.market = p.market` | `cbsa` + `region` (US Census CBSA) — `dimensions/geography.tql` |

**Note on the default surfaces:** the shipped surfaces filter on attributes **on the fact**
(`property.property_type`, `property.market`, `lease_ledger.charge_type`), so they run with **zero
terminology dependency**. The seeds add the *rollups* — `sector`, CBSA `region`, recoverable-charge
`grouping` — which you join federated only when a question needs them. Mirrors the healthcare and
insurance starters' seed-free path.

## When to materialize instead (Path 2)
Only if the customer wants a seed as a real table for BI tools — run the loader with write access
(`reference/terminology/README.md`). Default stays federated.

## Licensed market data is NOT a seed
CoStar / RealPage / Yardi Matrix market rents, comps, and submarket analytics are vendor-licensed —
modeled **structurally** (e.g. `unit.market_rent` can be fed from the customer's licensed feed) but
never bundled (`reference/terminology/README.md`, `LICENSING.md`).

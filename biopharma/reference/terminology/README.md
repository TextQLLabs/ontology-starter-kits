# reference/terminology — public classification seeds

Seeds that turn raw product/prescriber attributes into analyzable concepts. The `.tql`
dimensions/filters join to them. **Only free / public classification ships here**; licensed data
(IQVIA/Symphony Rx, commercial NPI enrichment) is structural-only (`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.therapeutic_area` | molecule → therapeutic area + ATC class | seed (override per portfolio) | molecule, therapeutic_area, atc_class |
| `terminology.atc` | ATC level-1 anatomical main groups | WHO ATC (structure public) | atc_class, anatomical_main_group |
| `terminology.nucc_specialty` | HCP specialty → grouping | NUCC taxonomy (public) | specialty, specialty_group |
| `terminology.ndc` | NDC → product | FDA NDC directory (public) | ndc, product_id |

## Licensed — source from the customer's feed (DO NOT bundle)
- **IQVIA / Symphony Health Rx data** (TRx/NRx/NBRx, prescriber deciles) — the pharma analog of
  CPT/SNOMED; the single biggest licensed asset. Modeled structurally; join by key.
- **Full ATC↔molecule mapping & WHO-DDD** — the level-1 structure is public; the complete
  classification is WHO-licensed for redistribution.

## Why ship the structure, not the data
The brand/molecule/prescriber rows come from the customer's licensed commercial data; we provide the
small, public **grouping logic** (therapeutic area, ATC anatomy, specialty groups). Same pattern as
the healthcare starter (ships CCSR/HCC groupers, not licensed CPT/SNOMED).

## Build / refresh
```bash
python load_terminology.py            # writes therapeutic_area.csv + atc.csv (seeds)
python load_terminology.py --nucc     # note the public NUCC taxonomy source
```

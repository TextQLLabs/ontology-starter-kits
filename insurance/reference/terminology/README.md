# reference/terminology — public classification seeds

Seeds that turn raw policy/claim attributes into analyzable concepts. The `.tql` dimensions/filters
join to them. **Only free / public-domain classification ships here**; licensed systems (ISO peril
codes, PCS catastrophe codes) are structural-only (`../../LICENSING.md`).

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** The CSV lives in this repo;
Ana loads it into its Python sandbox and joins it to a read-only warehouse pull in-memory. Default.
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.naic_lob` | line of business → NAIC major line | NAIC annual-statement lines (public) | line_of_business, major_line, description |
| `terminology.peril` | cause of loss → peril group + cat flag | public taxonomy seed | peril, peril_group, is_catastrophe |
| `terminology.fips_state` | state → name/region | US Census/FIPS (public) | state_code, state_name, region |
| `terminology.iso_3166` | country codes | ISO (public) | country_code, country_name |

## Licensed — source from the customer's feed (DO NOT bundle)
- **ISO peril/cause-of-loss codes**, **PCS catastrophe codes**, **ISO rating territories** — modeled
  structurally; populate the per-claim/per-policy tag from the customer's licensed feed.

## Why ship the structure, not the codes
The granular cause/peril codes come from the customer's claims system; we provide the small, public,
reusable **grouping logic** (LOB → major line, peril → group). Same pattern as the healthcare starter
(ships CCSR/HCC groupers, not licensed CPT/SNOMED).

## Build / refresh
```bash
python load_terminology.py            # writes naic_lob.csv + peril.csv (seeds)
python load_terminology.py --iso      # + ISO 3166 / FIPS state reference (public)
```

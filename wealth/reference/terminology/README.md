# reference/terminology — public classification seeds

The seed tables that turn raw instrument attributes into analyzable concepts. The `.tql`
dimensions/filters join to them. **Only free / public-domain classification ships here** —
licensed systems (CUSIP, GICS per-security mapping) are structural-only (see `../../LICENSING.md`).

## Two ways to use these seeds

**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** The seed CSV lives in
this repo; Ana loads it into its Python sandbox and joins it to a read-only warehouse pull
in-memory. Nothing is written to the customer's database. Default. See
`../../ontology/notes/terminology-join-pattern.md`.

**Path 2 — Materialize in the warehouse (optional).** Only if the customer wants the seed as a
real table (e.g. for BI tools). Requires write access; run the loader's `load.sql`.

| Seed (loader output) | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.asset_class` | asset class → super-class rollup | public taxonomy (seed in repo) | asset_class, super_class, description |
| `terminology.gics_structure` | GICS sector → name + cyclical/defensive/sensitive group | GICS sector names are public (MSCI/S&P); **per-security mapping is licensed** | gics_sector, sector_name, sector_group |
| `terminology.figi` | ticker/ISIN → FIGI normalized id | **OpenFIGI** (Bloomberg, free API) | figi, ticker, isin, name |
| `terminology.iso_4217` | currency codes | ISO / public | currency_code, currency_name, minor_unit |
| `terminology.iso_3166` | country codes | ISO / public | country_code, country_name |

## Why ship the structure, not the security master

The full instrument list (with licensed CUSIP/GICS codes) comes from the customer's book of
record. What we provide is the small, public, reusable **classification structure** (asset-class
rollups, the 11 GICS sector names + groups, the FIGI fetch). The security→GICS mapping itself is
MSCI/S&P licensed — source it from the customer's licensed feed; we never bundle it. See
`../../LICENSING.md`.

## Build / refresh

```bash
pip install requests
python load_terminology.py            # writes asset_class.csv + gics_structure.csv (seeds)
python load_terminology.py --figi     # + fetch OpenFIGI sample crosswalk (needs OPENFIGI_API_KEY)
python load_terminology.py --iso      # + fetch ISO 4217 / 3166 reference
```

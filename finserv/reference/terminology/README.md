# reference/terminology — public classification crosswalks

The seed tables that turn raw codes into analyzable groups. The `.tql` dimensions/filters/queries
join to them. **Only free / public systems live here** — licensed systems (GICS, CUSIP, agency
ratings) are modeled structurally elsewhere. See `../../LICENSING.md`.

## Two ways to use them
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** The CSV lives in this repo;
Ana loads it into its Python sandbox and joins it to a read-only warehouse pull. Nothing is written
to the customer's database. See `../../ontology/notes/terminology-join-pattern.md`.

**Path 2 — Materialize in the warehouse (optional).** Only if the customer wants the crosswalk as a
table for BI tools. Requires write access.

| File | System | Source (free) | Notes |
|---|---|---|---|
| `mcc_codes.csv` | MCC merchant categories (ISO 18245) | public ISO-18245 list (Visa/IRS/USDA-derived) | **Full** — 981 codes; `category` is a coarse range rollup, refine to your taxonomy |
| `naics_codes.csv` | NAICS industry codes | US Census (public domain) | **Full** — 2,122 codes, 2–6 digit (NAICS 2022) |
| *(iso_4217, iso_3166)* | currency / country | ISO / public mirrors | add as needed |

The full crosswalks are **committed** (built by the loader from public sources), so the federated
join works out of the box. Rebuild them with the loader when the standards refresh (NAICS every 5
years; MCC as networks publish). The MCC `category` is our analytic rollup — swap in the customer's
reporting taxonomy if they have one.

## Build the full crosswalks (loader)
```bash
pip install requests pandas
python load_terminology.py --download    # fetches the full NAICS file from Census; see MCC note
```
- **NAICS**: the loader pulls the current 2–6 digit file from the Census Bureau.
- **MCC**: there is no single canonical free CSV; the loader documents the sources (card-network
  merchant-data manuals, IRS Pub. 1220 appendix). Drop the network's list in and normalize to
  `mcc,description,category`.

Each crosswalk should carry a `source_version` (source + year) when you load the full files.

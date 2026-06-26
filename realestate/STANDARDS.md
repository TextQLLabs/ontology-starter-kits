# Standards this ontology stands on

Aligned to the established real-estate / property-management data and reporting standards so it's
credible to an owner-operator's or fund's data team and portable across property-management systems.
The entity spine (property → unit → lease → tenant, ledger, property P&L, work order) is a
least-common-denominator you can map any of them onto.

## Data & reporting standards
- **BOMA** (Building Owners and Managers Association) — the area-measurement standards (rentable vs
  usable square footage). The `rentable_sqft` (property) / `sqft` (unit) basis and the
  occupancy denominator trace here. Use BOMA terms when reconciling rentable-area to a building's
  stacking plan.
- **NCREIF / NPI** (National Council of Real Estate Investment Fiduciaries / NCREIF Property Index) —
  the institutional benchmark; **NOI**, total return, and the property-sector taxonomy
  (apartment/office/retail/industrial) trace here (`notes/noi-definition.md`,
  `reference/terminology/property_type.csv`). The NOI definition (operating result, excluding debt
  service / capex / depreciation / tax) follows NCREIF/institutional convention.
- **IREM / NAA operating metrics** (Institute of Real Estate Management; National Apartment
  Association) — the operations KPI definitions: physical occupancy, economic occupancy, collections,
  delinquency, turnover, and the operating-expense ratio (`notes/occupancy-rent.md`,
  `notes/collections.md`). The IREM *Income/Expense Analysis* and NAA *Survey of Operating Income &
  Expenses* are the reference operating-ratio benchmarks.
- **OSCRE** (Open Standards Consortium for Real Estate) — the industry's data-standards body
  (Industry Data Model); an enterprise-ontology mapping target shared with the sibling FinServ
  starters. Map: Property→property, SpaceUnit→unit, Lease→lease, Party→tenant/owner.
- **MISMO** (Mortgage Industry Standards Maintenance Organization) — for any real-estate **lending**
  (acquisition / refinance debt, debt-service coverage). Not modeled in v1 (NOI is the operating
  result, above debt service); add a debt backing and map to MISMO if the warehouse carries loan
  data. → `LICENSING.md`.

## Why this matters
Asset managers, property accountants, and operations teams think in **ratios and classifications**
(occupancy, NOI margin, opex ratio, collections, delinquency, renewal/retention, rollover exposure),
not raw units or ledger rows. Anchoring to these standards lets us say "this NOI matches NCREIF
convention" or "occupancy is measured on BOMA rentable area" and reuse public classification.

## ANSI / Spark portability
The surfaces are authored in ANSI-/Spark-portable SQL so they run unmodified across Snowflake,
Redshift, Databricks, and BigQuery. The only dialect-sensitive idioms are isolated and easy to swap:
`DATEDIFF(end, start)` (work-order resolution / days-since) and `DATE_TRUNC` / `EXTRACT` /
`TO_CHAR` in `dimensions/time.tql`. Date literals use the portable `DATE '…'` form. Re-pointing is a
`schema.tql` edit; dialect tuning, if any, is confined to those functions.

## Convergence with the sibling starters
Shares the **framework** (six layers, `schema.tql` mapping layer, `validate_tql.py`, governance
template, `ana.md`) with the Healthcare, Insurance, Banking & Payments, and Wealth & Asset Management
starters. Same three structural patterns recur:
1. **A code is a tuple** (original + normalized + system + version) — applied to charge-type and
   property-type classification.
2. **Identity is resolved, not assumed** (tenant / owner-fund master) — multi-property tenants and
   multi-owner managers are resolved, not counted raw.
3. **Classification is externalized** (property-type / charge-type / CBSA seeds, not hard-coded) —
   `notes/terminology-join-pattern.md` (federated, zero warehouse writes).
The lease → ledger → property-P&L spine is a close cousin of the contract → transaction → financials
spine in the FinServ siblings.

## Sources & citations
Full provenance — every standard above with a stable URL and access date — is in **`SOURCES.md`**.
Cite from there, not from memory.

# Sources — citation index

Every external standard and classification this ontology stands on, with a stable URL and when we
last checked it. `LICENSING.md` governs redistribution; this file is about *provenance*. Cite from
here, not from memory.

> Access date: **2026-06-23**. Versioned artifacts (BOMA measurement revisions, NCREIF sector
> definitions, US Census CBSA delineations) shift — re-check on refresh.

## Classification & reference
| System | Authority | Source URL | Notes |
|---|---|---|---|
| Property-type → sector taxonomy | (this repo seed) | `reference/terminology/property_type.csv` | Public convention (multifamily/office/retail/industrial); override per portfolio. |
| Charge-type → revenue/recoverable grouping | (this repo seed) | `reference/terminology/charge_type.csv` | Public convention; align to the customer's GL/charge codes. |
| CBSA market → region | US Census | https://www.census.gov/geographies/reference-files.html | Public Core-Based Statistical Area delineation. |
| FIPS state / county | US Census | https://www.census.gov/library/reference/code-lists/ansi.html | Public. |
| CoStar / RealPage / Yardi Matrix market analytics | CoStar / RealPage / Yardi | https://www.costar.com/ · https://www.realpage.com/ · https://www.yardimatrix.com/ | **Licensed** — structural only (`unit.market_rent`). |

## Data models & reporting standards
| Standard | Steward | Source URL | Role here |
|---|---|---|---|
| BOMA area measurement | BOMA International | https://www.boma.org/standards | Rentable-vs-usable area; occupancy denominator + `rentable_sqft`. |
| NCREIF / NPI | NCREIF | https://www.ncreif.org/ | Institutional NOI / total-return convention + property-sector taxonomy. |
| IREM Income/Expense Analysis | IREM | https://www.irem.org/ | Operating-ratio benchmarks (occupancy, opex ratio, collections). |
| NAA Survey of Operating Income & Expenses | National Apartment Association | https://www.naahq.org/ | Multifamily operating-metric benchmarks. |
| OSCRE Industry Data Model | OSCRE International | https://www.oscre.org/ | Enterprise data-model mapping target (Property/Space/Lease/Party). |
| MISMO | MISMO (MBA) | https://www.mismo.org/ | Real-estate lending standard (debt-service coverage) — for any loan extension. |

## Regulatory references
| Topic | Authority | Source URL |
|---|---|---|
| Fair Housing Act (leasing/pricing/screening) | HUD | https://www.hud.gov/program_offices/fair_housing_equal_opp |
| Equal Credit Opportunity Act (tenant screening / credit) | CFPB | https://www.consumerfinance.gov/ |
| State/local rent-regulation & landlord-tenant law | state/municipal | (jurisdiction-specific) |

## Are we hitting the same sources? (cross-reference)
Yes — the classification traces to the same authorities the enterprise standards reference.
**OSCRE** and institutional owner data models organize around the same property/space/lease entities
and the **NCREIF** sector taxonomy we ship, and around **BOMA** rentable area (which the building's
stacking plan already encodes). Where models differ (a BOMA measurement revision, an NCREIF sector
re-definition, a Census CBSA update), that's a *version*, not a *source*. The licensed pieces
(CoStar/RealPage/Yardi Matrix market rents) are the same ones an owner already subscribes to; we
model `unit.market_rent` structurally and join by property/market, so our model and the licensed
feed agree by construction.

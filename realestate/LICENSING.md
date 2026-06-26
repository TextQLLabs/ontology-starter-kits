# Licensing — what ships vs. what you source

This starter ships **only free / public-domain** classification. Licensed systems are modeled
**structurally** (columns + join logic exist) but their data is **never bundled** — source it from
the owner's existing licensed feed and join by code. Same discipline as the healthcare sibling
(bundles ICD-10/CCSR/HCC, not CPT/SNOMED).

## Ships in this repo (public / redistributable)
| System | Form | Where |
|---|---|---|
| Property-type → sector taxonomy | seed CSV | `reference/terminology/property_type.csv` |
| Charge-type → revenue/recoverable grouping | seed CSV | `reference/terminology/charge_type.csv` |
| US Census CBSA market → region / FIPS | public reference | loader `--cbsa` |

## Structural only — source from the customer's licensed feed (DO NOT bundle)
| System | Why | How it's modeled |
|---|---|---|
| **CoStar market analytics** | CoStar license | `unit.market_rent` / submarket comps come from the customer's licensed feed; we model the column + join |
| **RealPage / Yardi Matrix market rents & comps** | vendor license | same — structural `market_rent`, the customer's feed supplies values |
| **CBSA submarket / trade-area analytics** | vendor license | geography rolls up via public CBSA; finer submarket from the licensed feed |
| Debt / loan terms (DSCR, refi) | lender / servicer | not modeled in v1 (NOI is the operating result, above debt service); add a debt backing + map to MISMO |
| Appraisal / valuation (cap-rate, market value) | appraiser / valuation vendor | not modeled in v1; add a valuation table as a backing if present |

## Rule of thumb
If a number could only be produced with a paid data subscription (market rent, comps, appraised
value), the **data** is the owner's and stays in their warehouse; we provide the **modeling logic**
(columns, joins, groupers). When a customer brings a licensed feed, note it here with **license +
effective date**, keep the data in their warehouse, and join by code. In-place contractual rent,
billed/paid ledger, and property P&L are operational data the customer already owns — those are
modeled fully.

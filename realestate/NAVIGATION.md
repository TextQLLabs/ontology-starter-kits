# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against `databases/property_core/`; verify the grain before counting.
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **Know the grain** — property vs. unit vs. lease vs. ledger (lease/period/charge) vs.
   property-financial (property/month). Don't fan-out counts; don't mix the rent roll (contractual)
   with the ledger (cash) (`notes/glossary.md`).
4. **NOI is an operating result** — (rental + other income) − operating expense; it EXCLUDES debt
   service, capex, depreciation, and tax (`notes/noi-definition.md`). Name physical vs. economic
   occupancy (`notes/occupancy-rent.md`).
5. **Point-in-time vs. period.** Rent roll and occupancy are as-of the reporting date
   (`${analysis_end_date}`); collections, NOI, and work orders are over a window. State which.
6. **Governance.** Tenant name/SSN are identifiers, never analyzed; any leasing/pricing/screening cut
   is Fair Housing regulated and protected-class attributes are off-limits; segregate by owner/fund;
   small-cell suppression (`notes/governance-pii-fairhousing.md`).
7. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Occupancy / vacancy** | `queries/occupancy_rate.tql` · `notes/occupancy-rent.md` |
| **Rent roll / in-place rent** | `queries/rent_roll.tql` · `notes/occupancy-rent.md` |
| **Collections / cash efficiency** | `queries/collections_rate.tql` · `notes/collections.md` |
| **Delinquency / arrears / past due** | `queries/delinquency_rate.tql` · `notes/collections.md` |
| **NOI / net operating income** | `queries/noi.tql` · `notes/noi-definition.md` |
| **Operating-expense ratio / cost efficiency** | `queries/operating_expense_ratio.tql` · `notes/noi-definition.md` |
| **Lease expirations / rollover exposure** | `queries/lease_expirations.tql` · `notes/leasing.md` |
| **Renewals / retention** | `queries/renewal_rate.tql` · `notes/leasing.md` |
| **Work orders / maintenance / backlog** | `queries/work_order_resolution.tql` · `notes/operations.md` |
| **Property-type / sector rollups** | `dimensions/property.tql` · `reference/terminology/` |
| **Charge-type / recoverable groupings** | `reference/terminology/charge_type.csv` · `relations/ledger.tql` |
| **Market / CBSA / region rollups** | `dimensions/geography.tql` · `reference/terminology/` |
| **Owner / fund segregated reporting** | `dimensions/property.tql` (`owner`) · `notes/governance-pii-fairhousing.md` |
| **What a business term means (physical vs economic occupancy, billed vs collected…)** | `notes/glossary.md` |
| **Why a unit / lease count looks doubled** | `notes/glossary.md` (grain) |
| **Tenant PII / fair housing** | `notes/governance-pii-fairhousing.md` · `relations/tenant.tql` |
| **Setting up against a new warehouse / renaming tables** | `MIGRATION.md` · `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which market data is licensed vs public** | `reference/terminology/README.md` |
| **How terminology seeds join (federated vs materialized)** | `notes/terminology-join-pattern.md` |

## Repo map
```
README.md                   what this is + the six layers + quick start
NORTH_STAR.md               READ FIRST — let Ana propose your North Star from your data
GETTING_STARTED.md          step-by-step: connect Ana, validate, start asking
config/                     per-deployment context, governance, agent instructions
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns
  dimensions/               grouping expressions (property/sector, market/geography, time)
  filters/                  reusable predicates (compare + property/lease)
  queries/                  governed query surfaces (the 9 metrics)
  notes/                    decision records, glossary, grain/occupancy/NOI/collections/governance
reference/terminology/      public classification seeds (property type, charge type, CBSA market)
databases/property_core/    the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · dry-run prompt · golden-query fixtures
```

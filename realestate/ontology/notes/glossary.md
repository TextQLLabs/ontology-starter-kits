# Glossary — canonical real-estate terms (OVERRIDE PER DEPLOYMENT)

**Status:** Starter defaults · **Owner:** the deploying team — edit *Your definition* to your
portfolio's reality and keep the structure. The durable asset is the pattern: one term → one
governed definition → one place it resolves. The property-type **variance** column matters: the same
word means different things across multifamily / office / retail / industrial.

| Term | Starter definition | Resolves via | Property-type variance |
|---|---|---|---|
| **Property** | An asset; grain `property_id`. Top of the hierarchy. | `relations/property.tql` | Multifamily = community/building; office/retail = building/center; industrial = facility/park. |
| **Unit** | A leasable space; grain `unit_id`. The occupancy grain. | `relations/unit.tql` | Multifamily = apartment; office = suite/floor; retail = store/bay; industrial = bay/whole building. |
| **Lease** | A contract for a unit; grain `lease_id`. | `relations/lease.tql` · `notes/identity-resolution.md` | Residential = short (12mo) gross; commercial = multi-year, gross vs NNN (`lease_type`). |
| **Tenant** | The leasing party; grain `tenant_id`. | `relations/tenant.tql` · `notes/governance-pii-fairhousing.md` | Residential = household (PII + fair housing); commercial = business entity (credit/industry segment). |
| **Occupancy (physical)** | Occupied units / rentable units, point-in-time (down units excluded). | `occupancy_rate.tql` · `notes/occupancy-rent.md` | All sectors by unit; retail/industrial may prefer occupied **sqft** over unit count. |
| **Occupancy (economic)** | In-place rent / gross potential rent — revenue capture, not space. | `notes/occupancy-rent.md` | Diverges from physical via concessions/free rent (multifamily, office TI periods). |
| **Rent roll** | Σ contractual `monthly_rent` for leases in force at the reporting date (+ annualized). The recurring-revenue base. | `rent_roll.tql` · `notes/occupancy-rent.md` | Multifamily = monthly rent; commercial often quoted **$/sqft/yr** — confirm the unit. |
| **Market rent** | Asking rent for a comparable vacant unit (`unit.market_rent`). Basis for loss/gain-to-lease. | `relations/unit.tql` | Often from a **licensed** feed (CoStar/RealPage/Yardi Matrix) — structural only (`LICENSING.md`). |
| **NOI (net operating income)** | (rental + other income) − operating expense. Excludes debt, capex, depreciation, tax. | `noi.tql` · `notes/noi-definition.md` | Recoverable/CAM treatment differs: NNN retail/industrial recover most opex; gross multifamily/office do not. |
| **Operating expense** | Property opex: taxes, insurance, utilities, R&M, mgmt fee. NOT debt/capex. | `relations/property_financial.tql` · `notes/noi-definition.md` | NNN leases pass much of this through as recoveries; gross leases absorb it. |
| **CAM (common area maintenance)** | Recoverable charge for shared-area costs. A `charge_type` grouped `recoverable`. | `reference/terminology/charge_type.csv` · `notes/collections.md` | Material in retail/office/industrial; rare/absent in residential. |
| **Recoverable** | An expense billed back to the tenant (CAM, tax, insurance, utility recovery). | `charge_type.csv` (`is_recoverable`) | Core to commercial NNN; minimal residential. |
| **Charge vs. billed vs. collected** | Charge = a ledger line by type; billed = `amount_billed`; collected = `amount_paid`. | `relations/ledger.tql` · `notes/collections.md` | Same across sectors; charge-type *mix* differs (residential rent-heavy, commercial recovery-heavy). |
| **Delinquency** | Past-due unpaid balance (billed − paid, past `due_date`) / billed. | `delinquency_rate.tql` · `notes/collections.md` | Aging conventions differ; commercial arrears can be larger but fewer. |
| **Renewal / retention** | Of leases up for renewal, share renewed (lease- or rent-weighted). | `renewal_rate.tql` | Multifamily = high turnover/short cycle; commercial = long terms, fewer events, rent-weighting matters more. |
| **Lease expiration / rollover** | Active leases expiring in a window — re-leasing risk. | `lease_expirations.tql` | Commercial = concentrated rollover risk (few large leases); multifamily = diffuse. |
| **Work order** | A maintenance request; grain `work_order_id`. Resolution time + cost. | `work_order_resolution.tql` · `relations/work_order.tql` | Multifamily = unit turns/R&M; commercial = base-building/common-area + tenant-requested. |
| **Owner / fund** | The asset owner; grain `owner_id` (fund/sponsor). Segregation key. | `schema.tql` (`owner` backing) · `notes/governance-pii-fairhousing.md` §4 | Same across sectors; the multi-owner-manager partition. |
| **Sector** | Property-type rollup: residential / commercial / industrial. | `dimensions/property.tql` · `reference/terminology/property_type.csv` | The rollup itself; override per portfolio convention. |

> **Scope note (from `schema.tql`):** this is the *property-operations* vertical. Construction-project
> and transportation/logistics are separate future siblings — don't stretch these terms onto them.

## How to override
1. Edit the row (or add one) with your portfolio's definition; reasoning in the linked note.
2. If data-backed, point the backing in `schema.tql`, verify with `validation/validate_tql.py`.
3. Treat it like code: PR, review, merge.

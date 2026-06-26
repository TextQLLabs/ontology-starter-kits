# Decision: how we classify transactions and customers (canonical grouping per question)

**Status:** Adopted · **Dimensions:** `dimensions/merchant.tql`, `dimensions/industry.tql` · **Filters:** `filters/transaction.tql`

## Principle
**Never guess merchant or industry from free-text names.** Classify through the standard code sets.
Which one depends on the question:

| Question is about… | Canonical system | Why |
|---|---|---|
| "What kind of spend / merchant" (card analytics) | **MCC** (ISO 18245) | the code on every card transaction; maps to spend categories |
| "What industry is this commercial customer / counterparty" | **NAICS** | standard hierarchical industry classification |
| "Currency / country" | **ISO 4217 / ISO 3166** | standard reference dimensions |

## MCC (merchant categories)
4-digit code (e.g. 5812 restaurants, 5411 groceries, 5541 fuel). Roll up to a **category** via the
crosswalk (`reference/terminology/mcc_codes.csv`). For demo/exploration, the seed-free spend sets in
`filters/transaction.tql` (`dining`, `groceries`, `fuel`, …) use inline MCC ranges. For reporting,
prefer the crosswalk category.

## NAICS (industry)
Hierarchical: 2-digit **sector** → 6-digit national industry. The 2-digit sector is a pure string op
(`LEFT(naics,2)`); finer labels come from `reference/terminology/naics_codes.csv`. Use the level that
matches the question — sector for portfolios, deeper for concentration analysis.

## Risk groupings (computed, not licensed data)
- **Delinquency buckets** — see `delinquency-definition.md`.
- **CECL / IFRS-9 stages** — Stage 1/2/3 from delinquency + rating (`relations/loan.tql`).

## Licensed systems
GICS, CUSIP/SEDOL, and rating-agency scales are **not** bundled — model structurally and join to the
customer's licensed copy (`code-systems-overview.md`, `LICENSING.md`).

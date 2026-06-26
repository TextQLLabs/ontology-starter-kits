# Code & classification systems — what's used where

A map of the classification / identifier systems this ontology touches. Licensing detail: `../../LICENSING.md`.

| System | Lives on | Used for | License |
|---|---|---|---|
| **MCC** (ISO 18245) | `transaction.mcc` | merchant/spend category | Public (networks/IRS) |
| **NAICS** | `customer.naics`, `merchant.naics`, `counterparty.naics` | industry classification | Public domain (Census) |
| **ISO 4217** | `account.currency`, `transaction.currency` | currency | Public |
| **ISO 3166** | `*.country` | country | Public |
| **LEI** (GLEIF) | `counterparty.lei` | legal-entity id | Open / free |
| **BIC / SWIFT** | payment routing | bank id | ⚙️ usage-restricted — structural |
| **GICS** | securities (capital-markets branch) | sector classification | ❌ licensed — structural |
| **CUSIP / ISIN / SEDOL** | securities | instrument id | ❌ licensed (CUSIP/SEDOL) — structural |
| **Rating-agency scales** | `loan.risk_rating` | credit rating | ❌ licensed — bucket logic only |

## Derived groupings (logic, public)
- **Delinquency buckets** — from `days_past_due` (`delinquency-definition.md`).
- **CECL / IFRS-9 stages** — Stage 1/2/3 from delinquency + rating (`relations/loan.tql`).
- **Basel asset classes** — for regulatory-capital views (add when needed).

## Per-customer additions
When a customer brings a licensed system (GICS, CUSIP, agency ratings) or an internal product/risk
taxonomy, note it here with **license + effective date**, keep the data in **their** warehouse, and
join by code only.

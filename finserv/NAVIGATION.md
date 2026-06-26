# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the user's intent in the
left column; open the files in the right column; never guess code/classification mappings — they
are defined here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL; confirm
   columns against `databases/core_banking/tables/*.md`.
2. **Dialect.** Default **Redshift**; BigQuery equivalents noted inline in each `.tql`.
3. **Classify, don't guess.** Resolve merchant categories through MCC and industries through NAICS
   (`ontology/dimensions/merchant.tql`, `industry.tql`, `filters/transaction.tql`). The canonical
   grouping per question is in `ontology/notes/classification.md`.
4. **Governance / PII (fail-closed).** Mask card PANs (last 4 only) and account numbers; need-to-know
   by role; never use protected-class attributes in credit logic (ECOA). See `notes/governance-pii.md`.
5. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files

| If the user asks about… | Open |
|---|---|
| **Deposits / balances / growth** | `queries/deposit_balance.tql` · `notes/balance-definition.md` |
| **Net interest margin / spread** | `queries/net_interest_margin.tql` · `notes/nim-definition.md` |
| **Delinquency / past due / DPD** | `queries/delinquency_rate.tql` · `notes/delinquency-definition.md` |
| **Charge-offs / loan losses** | `queries/charge_off_rate.tql` |
| **Customer attrition / churn / retention** | `queries/customer_attrition.tql` · `notes/churn-definition.md` |
| **Cross-sell / products per customer** | `queries/products_per_customer.tql` |
| **Transaction / payment volume, interchange** | `queries/transaction_volume.tql` |
| **Fraud** | `queries/fraud_rate.tql` |
| **"What kind of merchant is this MCC?"** | `dimensions/merchant.tql` · `reference/terminology/mcc_codes.md` |
| **Industry of a commercial customer / counterparty** | `dimensions/industry.tql` · `reference/terminology/naics.md` |
| **Customers / accounts / products** | `relations/customer.tql` · `relations/account.tql` · `dimensions/product.tql` |
| **Which classification systems / licensing** | `notes/code-systems-overview.md` · `LICENSING.md` |

## Repo map
```
config/org_context.md       agent system instructions, dialect + PII rules
ontology/
  schema.tql                central table backings
  relations/                per-entity modules (source + key columns + notes)
  dimensions/               grouping expressions (merchant/MCC, industry/NAICS, time, geo, product)
  filters/                  reusable predicates (compare + transaction classification)
  queries/                  governed metric surfaces
  notes/                    decision records + governance + classification rationale
reference/terminology/      public classification crosswalks (MCC, NAICS) + loaders
databases/core_banking/     schema overview + per-table docs
validation/                 golden-query fixtures + dry-run playbook
```

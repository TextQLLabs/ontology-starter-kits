# Database: `custody` (reference model) — NOT YET VALIDATED

The reference physical model the ontology is authored against — a generic **custody +
portfolio-accounting** book of record. ⚠️ This documents the *reference* model, not your warehouse;
**copy this folder shape and rewrite it for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render);
> **not yet run against a live connector** — table/column names and golden values must be confirmed
> via `validation/dry-run-prompt.md`.

## Join keys
- **client_id** (party) · **account_id** (portfolio) · **security_id** (instrument)

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `client` | 1 / client | client_id, household_id, segment, client_type, domicile_country, onboarded_date, closed_date |
| `advisor` | 1 / advisor | advisor_id, team, office, role, start_date, end_date |
| `account` | 1 / portfolio | account_id, client_id, advisor_id, account_type, custodian, mandate, target_model_id, inception_date, open_date, close_date, base_currency |
| `account_value` | 1 / account / date | account_id, as_of_date, market_value, net_external_flow |
| `security` | 1 / instrument | security_id, figi, cusip, isin, ticker, asset_class, gics_sector, issuer_id, currency |
| `position` | 1 / account / security / date | account_id, security_id, as_of_date, quantity, market_value, cost_basis |
| `transaction` | 1 / posting | account_id, security_id, txn_type, flow_type, trade_date, settle_date, quantity, price, gross_amount |
| `price` | 1 / security / date | security_id, price_date, close_price, currency |
| `benchmark` / `benchmark_return` | catalog / 1 per date | benchmark_id, name, asset_class · benchmark_id, as_of_date, period_return |
| `fee` | 1 / charge | account_id, fee_date, fee_amount, fee_type |

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Snapshot cadence** of `position` / `account_value` (daily vs month-end) — sets the analysis horizon.
- **`net_external_flow`** exists and isolates client flows from market movement (else returns are wrong).
- **Currency** — is `market_value` in one reporting currency? (`notes/grain.md`)
- **Identity** — is there a household/relationship master? (`notes/identity-resolution.md`)
- **Licensed feeds** — where do `cusip` / `gics_sector` / `price` / benchmark series come from? (`LICENSING.md`)

Per-table detail: add `tables/*.md` as you document the customer's real schema.

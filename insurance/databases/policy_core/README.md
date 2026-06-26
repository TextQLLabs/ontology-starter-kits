# Database: `policy` (reference model) — NOT YET VALIDATED

The reference physical model the ontology is authored against — a generic **policy-admin + claims**
book of record. ⚠️ This documents the *reference* model, not your warehouse; **copy this folder
shape and rewrite it for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render);
> **not yet run against a live carrier connector** — confirm names/values via `validation/dry-run-prompt.md`.

## Join keys
- **policy_id** · **policyholder_id** · **claim_id**

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `policyholder` | 1 / insured | policyholder_id, segment, state, client_type |
| `producer` | 1 / agent-broker | producer_id, channel, agency, appointment_status |
| `policy` | 1 / policy | policy_id, policyholder_id, producer_id, line_of_business, effective_date, expiration_date, status, written_premium, renewal_status |
| `coverage` | 1 / coverage line | coverage_id, policy_id, peril, coverage_limit, deductible |
| `premium_earned` | 1 / policy / month | policy_id, as_of_month, written_premium, earned_premium, commission, uw_expense, line_of_business |
| `claim` | 1 / claim | claim_id, policy_id, line_of_business, loss_date, report_date, status, cause_of_loss, paid_loss, case_reserve |
| `claim_transaction` | 1 / payment or reserve move | claim_id, txn_date, payment_amount, reserve_change |

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Premium**: earned series available, or only written at inception? (`notes/premium-definition.md`)
- **Incurred**: paid + case reserve present? Any actuarial ultimate/IBNR table? (`notes/reserve-definition.md`)
- **Accident vs report date**: is `loss_date` populated for accident-year views?
- **Status / renewal enums**: real values for `policy.status`, `policy.renewal_status`, `claim.status`.
- **Identity**: party/household master for multi-policy insureds? (`notes/identity-resolution.md`)
- **Licensed feeds**: where do ISO peril codes / PCS cat tags / rating territories come from? (`LICENSING.md`)

Per-table detail: add `tables/*.md` as you document the carrier's real schema.

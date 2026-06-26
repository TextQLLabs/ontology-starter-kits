# Database: `commercial` (reference model) — NOT YET VALIDATED

The reference physical model the ontology is authored against — a generic **biopharma commercial**
warehouse (Rx + sales + field + access). ⚠️ This documents the *reference* model, not your
warehouse; **copy this folder shape and rewrite it for yours** during the dry run (`MIGRATION.md`).

> **Status:** v1 reference model. Statically validated by `validate_tql.py` (9 surfaces render);
> **not yet run against a live commercial connector** — confirm names/values via `validation/dry-run-prompt.md`.

## Join keys
- **product_id** · **hcp_id** (prescriber) · **territory_id**

## Tables (expected)
| Table | Grain | Key columns |
|---|---|---|
| `product` | 1 / product | product_id, brand, molecule, therapeutic_area, ndc, market_id, is_own |
| `market` | 1 / competitive basket | market_id, name |
| `hcp` | 1 / prescriber | hcp_id, npi, specialty, decile, target_tier, hco_id, territory_id |
| `hco` | 1 / org account | hco_id, account_type |
| `payer_plan` | 1 / plan | plan_id, channel, lives |
| `territory` / `rep` | 1 / territory · 1 / rep | territory_id, rep_id, region, geography · rep_id, team, manager |
| `rx_fact` | prescriber × product × month | hcp_id, product_id, period_month, trx, nrx, nbrx, units |
| `sales_fact` | product × territory × month | product_id, territory_id, period_month, units, gross_sales, net_sales |
| `call_activity` | 1 / call-detail | rep_id, hcp_id, product_id, call_date, details, samples_dropped |
| `formulary` | product × plan × month | product_id, plan_id, as_of_month, tier, access_status |

## Structural facts to confirm on YOUR warehouse (dry-run)
- **Rx vendor + vintage**: IQVIA/Symphony? grain? restatement/alignment basis? (`notes/grain.md`)
- **Rx metrics**: are TRx, NRx, NBRx all present?
- **Sales**: gross AND net columns? channel breakouts for GTN? (`notes/gross-to-net.md`)
- **HCP identity**: master / vendor-id crosswalk; NPI vs internal id (`notes/identity-resolution.md`)
- **Enums**: real values for `target_tier`, `access_status`, `is_own`, `market_id`.
- **Lives**: where does `payer_plan.lives` come from (for access weighting)?

Per-table detail: add `tables/*.md` as you document the customer's real schema.

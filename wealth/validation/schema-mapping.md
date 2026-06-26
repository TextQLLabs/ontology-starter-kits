# Schema mapping — validated against a synthetic wealth warehouse

The wealth ontology was validated **2026-06-17** against a synthetic wealth-management warehouse on
**Databricks** (Kimball star schema, catalog `…wealth_management`, ~234 tables, horizon 2026-05-31).
This records the exact logical-backing → physical-table mapping used, so the run is reproducible and
the next deployer sees a worked example. The shipped `ontology/schema.tql` keeps the **generic**
`custody.*` template; this is the validation overlay.

## Backing mapping (edit `schema.tql` to these for the synthetic warehouse)

| Logical backing | Physical | Column adaptations (renamed in the backing subquery) |
|---|---|---|
| `client` | `dim_client` | — (client_id, household_id, segment present) |
| `account` | `dim_account` | `close_date := CASE WHEN status='CLOSED' THEN <sentinel> ELSE NULL END` (no real close date) |
| `account_value` | `fact_account_aum_monthly` | `as_of_date:=as_of_month`, `market_value:=ending_aum`, `net_external_flow:=net_flow` |
| `position` | `fact_positions_monthly` | — (account_id, security_id, as_of_date, market_value present) |
| `security` | `dim_security` | `gics_sector:=sector`, `issuer_id:=security_id` (no issuer grain), no figi/isin/currency |
| `fee` | `fact_advisory_fees` | `fee_date:=billing_quarter`, `fee_type:=NULL` |
| `advisor` | `dim_advisor` | — |
| `analysis_end_date` | — | `DATE '2026-05-31'` |
| `benchmark_return` | *(absent)* | no benchmark-return series in this dataset |

## Two dataset gaps found (genuine, not ontology bugs)
1. **No benchmark-return series** → `benchmark_relative_return` is unsupported here. Portfolio return
   (TWR) works; active return needs a `benchmark_return` table. (The dataset has `dim_model_portfolio`
   *target* weights but no realized index returns.)
2. **Closure is an undated status flag** (`status='CLOSED'`, 7,660 accounts) → date-windowed
   `client_attrition` returns 0. Count by status, or derive churn from the `account_value` series
   (present at window start, absent at end). See the note in `client_attrition.tql`.

## Portability fix applied during validation
Databricks/Spark rejects the Redshift-style `::DECIMAL` cast → changed to ANSI `CAST(x AS DOUBLE)`
in `asset_allocation`, `concentration_risk`, `effective_fee_rate`. (Worth back-porting to the
banking + healthcare siblings.)

## Window note
The AUM/flow facts span **2025-06-30 → 2026-05-31** (12 monthly snapshots). The surfaces' default
param windows (calendar-2024) returned zero rows until pointed at the real window
`2025-06-01 … 2026-05-31`. Always set windows from the data horizon (dry-run Step 0).

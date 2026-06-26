# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated (synthetic wealth warehouse on Databricks, 2026-06-17).** 7/9 surfaces run
> with sane, internally-consistent values (below). 2 surfaces hit genuine **dataset** gaps (no
> benchmark-return series; closures are undated) — not ontology bugs; see `schema-mapping.md`.
> Mapping = the `dim_*`/`fact_*` star schema; horizon **2026-05-31**; window **2025-06-01 …
> 2026-05-31** (the data's 12-month span). The shipped `schema.tql` stays on the generic template.

| # | Surface | Call (params) | Expected (synthetic warehouse) | Status |
|---|---|---|---|---|
| 1 | `aum` | `basis="point_in_time"` | AUM **$60,372,722,173** · open_accounts **102,340** | ✅ verified |
| 2 | `aum` | `basis="average_12m"` | ≈ avg of 12 monthly book totals (≈ $58.6B, matches fee avg-AUM) | ✅ runs |
| 3 | `net_flows` | window 2025-06-01…2026-05-31 | net **−$1,672,009,009** (in $648,148,543 · out −$2,320,157,552) | ✅ verified |
| 4 | `time_weighted_return` | `definition="time_weighted"`, same window | **0.1015** (+10.15%) | ✅ verified |
| 5 | `time_weighted_return` | `definition="money_weighted"` | runs (Modified Dietz; differs from TWR with flows) | ✅ runs |
| 6 | `asset_allocation` | `by="asset_class"` | US_EQUITY **0.4436** · FIXED_INCOME **0.3446** · INTL_EQUITY **0.1571** · CASH **0.0547** (Σ=1.000) | ✅ verified |
| 7 | `concentration_risk` | `threshold="0.10"`, `scope="position"` | **201,120** holdings >10% (of 303,448 total) · **60,701** accounts · max_weight **0.8601** | ✅ verified (re-run after threshold-cast fix) |
| 8 | `advisor_book` | all | runs; top advisor ADV000271 = $156.4M / 63 accts / 33 clients | ✅ verified |
| 9 | `effective_fee_rate` | same window | fee_revenue **$306,644,253** / avg_aum **$58,582,267,503** = **52.34 bps** | ✅ verified |
| — | `benchmark_relative_return` | — | **N/A** — no benchmark-return series in this dataset (`schema-mapping.md`) | ⚠️ dataset gap |
| — | `client_attrition` | window | **0** dated (closure is undated `status='CLOSED'`); status-based = **7,660** closed / 110,000 (6.96%) | ⚠️ dataset gap |

## Invariants asserted
- `asset_allocation` weights ∈ [0,1] and sum to 1.000 ✅
- `net_flows` = gross_inflows + gross_outflows: 648,148,543 + (−2,320,157,552) = **−1,672,009,009** ✅
- `time_weighted_return` ∈ a sane range (+10.15%) ✅; `effective_fee_bps` ≥ 0 (52.34) ✅
- **AUM ≠ Σ positions** here (account_value $60.37B vs positions $38.53B). This is *expected* and
  **confirms `notes/grain.md`**: governed AUM comes from `account_value`, not summed positions
  (positions exclude cash / held-away). A reconciliation gap is a data-quality signal, not a metric.
- `concentration(issuer) == concentration(position)` on this dataset because `dim_security` has no
  issuer grain (`issuer_id := security_id`) — documented limitation, not a bug.

## Portability note
Float division uses the universal `* 1.0` idiom (works on Redshift, Spark/Databricks, DuckDB,
BigQuery) — superseding an earlier `CAST(x AS DOUBLE)` pass that was Spark/DuckDB-only. The
concentration threshold uses `CAST(${threshold} AS DECIMAL(18,6))`: a **bare `DECIMAL` is
`DECIMAL(10,0)` on Spark**, which rounded `0.10`→`0` and counted every holding (the original
303,448) — fixed to 201,120. Same `* 1.0` idiom now standard across all four sibling starters.

# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated (synthetic commercial warehouse on Databricks, 2026-06-23).** All 9 surfaces
> run with sane, internally-consistent values (below) and the invariants hold. Mapping +
> deterministic generation in `schema-mapping.md`; horizon **2024-12-31**, window **2024**. The
> shipped `schema.tql` stays on the generic `commercial.*` template.
>
> ⚠️ On a real deployment, pin the **Rx data vintage** with every value (licensed Rx restates —
> `notes/grain.md`).

| # | Surface | Call (params) | Expected (synthetic warehouse) | Status |
|---|---|---|---|---|
| 1 | `rx_volume` | own, 2024 | trx **2,020,564** · nrx **708,364** · nbrx **355,060** · units 60,616,920 | ✅ verified |
| 2 | `market_share` | `metric="trx"` | per-market own/market ≈ **0.16** (e.g. MKT005 own 255,797 / 1,528,690 = 0.1673) | ✅ verified |
| 3 | `decile_coverage` | `min_decile=8` | 1,055 writers / 1,489 high-decile = **0.7085** | ✅ verified |
| 4 | `sales_revenue` | 2024 | units 1,728,745 · gross **$515,488,723** · net **$285,580,744** | ✅ verified |
| 5 | `gross_to_net` | 2024 | net/gross **0.554** · erosion **0.446** | ✅ verified |
| 6 | `reach_frequency` | 2024 | 2,612 reached / 3,742 targets = **0.6980** · frequency **42.86** | ✅ verified |
| 7 | `rx_per_call` | 2024 | trx 2,020,564 / 19,903 own-product calls = **101.52** | ✅ verified |
| 8 | `sample_to_script` | 2024 | 150,367 samples / 708,364 nrx = **0.2123** | ✅ verified |
| 9 | `formulary_access` | all channels | 326,605,993 / 773,100,035 favorable = **0.4225** | ✅ verified |

## Invariants asserted
- `nbrx ≤ nrx ≤ trx` → 355,060 ≤ 708,364 ≤ 2,020,564 ✅
- `net_sales ≤ gross_sales` → 285.6M ≤ 515.5M ✅; `gtn_erosion ∈ [0,1)` → 0.446 ✅
- **Cross-surface tie-out:** `sales_revenue` gross/net == `gross_to_net` gross/net (515.5M / 285.6M) ✅
- `market_share`, `decile_coverage`, `reach`, `favorable_access_pct` all ∈ [0,1] ✅; `own_vol ≤ market_vol` ✅
- `frequency ≥ 1` for reached HCPs ✅

## Confirmed mappings (from the run)
See `schema-mapping.md` (`wealth_advisory_demo.biopharma_demo.*`). A real commercial warehouse with a
licensed IQVIA/Symphony Rx feed is the production target; this synthetic run validates the surfaces
end-to-end.

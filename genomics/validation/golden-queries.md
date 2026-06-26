# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated (synthetic genomics warehouse on Databricks, 2026-06-23).** All 9 surfaces
> run with realistic, internally-consistent values (below) and the invariants hold. Mapping +
> deterministic generation in `schema-mapping.md`; horizon **2024-12-31**. The shipped `schema.tql`
> stays on the generic `genomics.*` template.
>
> ⚠️ On a real deployment, pin the **genome build + ClinVar version** with every value (`notes/coding-tuple.md`).

| # | Surface | Call (params) | Expected (synthetic warehouse) | Status |
|---|---|---|---|---|
| 1 | `sample_throughput` | all | 20,000 received · 16,929 reported · 1,028 failed | ✅ verified |
| 2 | `qc_pass_rate` | all | 17,552 / 20,000 = **0.8776** | ✅ verified |
| 3 | `turnaround_time` | all | avg **20.06 days** · p90 **26 days** | ✅ verified |
| 4 | `variant_yield` | PASS-only | 254,775 PASS / 18,972 sequenced = **13.43**/sample | ✅ verified |
| 5 | `pathogenic_variant_rate` | all | 6,145 / 18,972 = **0.3239** (diagnostic yield) | ✅ verified |
| 6 | `coverage_adequacy` | `min_coverage=30` | 18,243 / 20,000 = **0.9122** · avg 74.6x | ✅ verified |
| 7 | `call_rate` | `min_call_rate="0.95"` | avg **0.9491** · 9,877 / 20,000 = **0.4939** meeting | ✅ verified |
| 8 | `qc_fail_rerun_rate` | all | 1,621 / 20,000 = **0.0810** | ✅ verified |
| 9 | `assay_mix` | all | panel **0.397** · WGS 0.206 · WES 0.200 · RNA 0.197 (Σ=1.0) | ✅ verified |

## Invariants asserted
- `assay_mix` shares sum to **1.000** ✅
- `qc_pass_rate + qc_fail_rate + warn ≈ 1` → 0.8776 + 0.0810 + ~0.041 ✅
- `samples_with_pathogenic ≤ sequenced_samples` → 6,145 ≤ 18,972 ✅; rate ∈ [0,1] ✅
- `coverage_adequacy_rate`, `pct_meeting_call_rate` ∈ [0,1] ✅
- `p90_tat_days ≥ avg_tat_days` → 26 ≥ 20.06 ✅; `variants_per_sample ≥ 0` (PASS-only) ✅
- **No surface emits a subject-linked variant call** (privacy invariant — `notes/governance-genomic-pii.md`) ✅

## Fix applied during validation
Renamed `pathogenic_variant_rate`'s optional param `gene` → `gene_symbol` (latent shadow of the
`gene` backing). See `schema-mapping.md`. A real genomics-lab LIMS + variant warehouse (with pinned
genome build + ClinVar release) is the production target; this synthetic run validates the surfaces
end-to-end.

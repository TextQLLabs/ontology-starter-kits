# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated (synthetic P&C carrier warehouse on Databricks, 2026-06-18).** All 9 surfaces
> run with sane, internally-consistent values (below) and the invariants hold. Mapping +
> deterministic generation in `schema-mapping.md`; horizon **2024-12-31**, window **2024-01-01 …
> 2024-12-31**. The shipped `schema.tql` stays on the generic `policy.*` template.

| # | Surface | Call (params) | Expected (synthetic P&C warehouse) | Status |
|---|---|---|---|---|
| 1 | `earned_premium` | window 2024 | earned **$173,458,746** · policies_earning **47,884** | ✅ verified |
| 2 | `loss_ratio` | `basis="incurred"`, AY2024 | losses **$94,860,400** / earned **$173,458,746** = **0.5469** | ✅ verified |
| 3 | `loss_ratio` | `basis="paid"` | < #2 (paid only excludes case reserves) | ✅ runs (invariant) |
| 4 | `combined_ratio` | window 2024 | loss **0.5469** + expense **0.2500** = **0.7969** | ✅ verified |
| 5 | `claim_frequency` | window 2024 | 13,000 claims / 24,944 PIF = **521.17 / 1,000** | ✅ verified |
| 6 | `claim_severity` | `basis="incurred"` | $94,860,400 / 13,000 = **$7,296.95** | ✅ verified |
| 7 | `reserve_position` | `scope="open"` | case **$32,340,903** · paid **$12,936,361** · incurred **$45,277,264** · ratio **0.7143** | ✅ verified |
| 8 | `retention_rate` | `basis="policy"`, window 2024 | renewed 10,021 / up_for_renewal 20,024 = **0.5004** | ✅ verified |
| 9 | `new_business_premium` | window 2024 | 4,883 new policies · **$33,786,828** | ✅ verified |
| 10 | `policies_in_force` | horizon 2024-12-31 | **24,944** PIF · in-force written **$172,553,893** | ✅ verified |

## Invariants asserted
- `combined_ratio == loss_ratio + expense_ratio` → 0.5469 + 0.2500 = **0.7969** ✅
- `incurred ≥ paid` → reserve_position incurred 45.28M ≥ paid 12.94M ✅; severity total (94.86M, all claims) ≥ open-only incurred ✅
- **Cross-surface tie-out:** PIF = **24,944** in both `claim_frequency` and `policies_in_force` ✅
- `retention_rate ∈ [0, 1]` → 0.5004 ✅; `loss_ratio ∈ sane range` → 0.5469 ✅
- `reserve_position.incurred == paid_to_date + case_reserves` → 12.94M + 32.34M = 45.28M ✅

## Issue found & fixed
`earned_premium` previously summed `written_premium` off the monthly earned series → ~12× inflated.
Fixed to report earned + distinct policies; written premium comes from the policy grain. See
`schema-mapping.md`.

> A real carrier warehouse (with actuarial ultimate/IBNR, reinsurance, exposure units) remains the
> target for the loss-development and net-of-reinsurance extensions. This synthetic run validates
> the governed surfaces end-to-end.

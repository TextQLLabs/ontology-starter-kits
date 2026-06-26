# Golden queries — pinned values & drift alerts

Each governed surface gets a golden query: a fixed call with a known-correct result, pinned and
re-checked so drift triggers an alert.

> **Status: validated (synthetic CTMS/EDC warehouse on Databricks, 2026-06-23).** All 9 surfaces
> run with sane, internally-consistent values (below) and the invariants hold. Mapping +
> deterministic generation in `schema-mapping.md`; data-cut **2024-12-31**. The shipped `schema.tql`
> stays on the generic `ctms.*` template.
>
> ⚠️ On a real deployment, pin the **data-cut + MedDRA/CTCAE version** with every value (`notes/coding-tuple.md`).

| # | Surface | Call (params) | Expected (synthetic warehouse) | Status |
|---|---|---|---|---|
| 1 | `enrollment_vs_target` | all studies | 20 studies · 10,337 planned · 6,363 enrolled · overall **0.6156** (e.g. STU015 318/796 = 0.3995) | ✅ verified |
| 2 | `screen_fail_rate` | all | 8,000 screened · 1,637 failures · **0.2046** | ✅ verified |
| 3 | `enrollment_rate` | all | 6,363 enrolled / 330 activated sites / 11.5 mo = **1.6743** subj/site/mo | ✅ verified |
| 4 | `site_activation` | all | 400 sites · 330 activated · **0.825** · slip **7.48 days** | ✅ verified |
| 5 | `ae_rate` | all (arm-agnostic) | 6,363 enrolled · 3,668 with AE · **0.5765** · 0.8725 AEs/subj | ✅ verified |
| 6 | `sae_rate` | all (arm-agnostic) | 1,000 with SAE · **0.1572** | ✅ verified |
| 7 | `discontinuation_rate` | all | 983 / 6,363 = **0.1545** | ✅ verified |
| 8 | `protocol_deviation_rate` | all | 2,500 dev · 751 major · **0.3929**/subj · major share **0.3004** | ✅ verified |
| 9 | `query_aging` | all | 5,024 open / 20,000 · open rate **0.2512** · avg open age **159.7 days** | ✅ verified |

## Invariants asserted
- `sae_rate ≤ ae_rate` → 0.1572 ≤ 0.5765 ✅; `subjects_with_sae ≤ subjects_with_ae` → 1,000 ≤ 3,668 ✅
- `enrolled ≤ screened` → 6,363 ≤ 8,000 ✅; `activated_sites ≤ sites` → 330 ≤ 400 ✅
- All rates ∈ [0,1] ✅; `major_share ∈ [0,1]` → 0.3004 ✅; `avg_open_age_days ≥ 0` → 159.7 ✅
- **No surface returns an arm-level breakdown** (blinding invariant — `notes/governance-blinding-pii.md`) ✅

## Fix applied during validation
Renamed the optional filter param `study` → `study_id` (it shadowed the `study` table backing →
`FROM 'None'`). See `schema-mapping.md`. A real sponsor/CRO CTMS+EDC warehouse is the production
target; this synthetic run validates the surfaces end-to-end.

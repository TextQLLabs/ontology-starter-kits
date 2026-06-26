# Schema mapping — validated against a synthetic CTMS/EDC warehouse

The clinical-trials ontology was validated **2026-06-23** against a synthetic CTMS/EDC warehouse on
Databricks (`wealth_advisory_demo.clinical_trials_demo`), generated server-side with deterministic
SQL. The shipped `schema.tql` keeps the generic `ctms.*` template; this is the validation overlay.

## Backing mapping
Column names match the ontology contract exactly → pure schema-prefix swap
(`ctms.*` → `wealth_advisory_demo.clinical_trials_demo.*`):

| Logical backing | Physical | Notes |
|---|---|---|
| `study` | `study` (20) | phase/TA/indication; planned_enrollment 300–800; FSI early 2024 |
| `site` | `site` (400) | ~85% activated; planned vs actual activation (slip) |
| `subject` | `subject` (8,000) | status: 20% screen_failed, ~60% enrolled, ~12% discontinued, ~8% completed |
| `adverse_event` | `adverse_event` (7,000) | CTCAE severity 1-5; ~20% serious; AEs touch ~58% of subjects |
| `protocol_deviation` | `protocol_deviation` (2,500) | ~30% major |
| `edc_query` | `edc_query` (20,000) | ~25% open; open/answered/closed |
| `analysis_end_date` | — | `DATE '2024-12-31'` (data-cut) |

`visit` is referenced in schema.tql but not touched by any surface, so it was not generated.
Generation: `/tmp/gen_clinical.py` (deterministic; rerun to rebuild).

## Bug found & fixed during validation (important)
The enrollment surfaces had a **param-shadows-backing collision**: a `study` *param* (optional
filter) shadowed the `study` *table backing*, so `FROM ${study}` resolved to the param (rendering
`FROM 'None'`) instead of the table. **Fix:** renamed the optional filter param `study` → `study_id`
across all surfaces (the `${study}` table backing is now unambiguous). General lesson: **never name a
filter param the same as a table backing it references.** (Latent-only elsewhere — biopharma `market`
and genomics `gene` params don't reference their same-named table backings, so they don't collide.)

## Result — 9/9 surfaces validated (see golden-queries.md)
All ran live with internally-consistent values and the invariants held (SAE ⊆ AE; enrolled ≤
screened; activated ≤ sites; rates ∈ [0,1]; no surface emits an arm-level breakdown — blinding).

## Validator note
`validate_tql.py`'s column manifest parses 2-part `schema.table`, not 3-part Databricks
`catalog.schema.table` (static `${ref}` resolution still passes). The live SQL run validated
columns/compilation.

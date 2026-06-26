# Grain — study → site → subject → event, and the fan-out trap

**Status:** Adopted · **Read before counting subjects or events**

The hierarchy is **study → site → subject → {visit, AE, deviation, query}**. Different grains;
joining them naively fans out and double-counts.

| Table | Grain | Count this for… |
|---|---|---|
| `study` | 1 / protocol | enrollment-vs-target denominator (planned) |
| `site` | 1 / site | activation, per-site velocity |
| `subject` | 1 / participant | enrollment, screen-fail, discontinuation, the **denominator** for rates |
| `visit` / `adverse_event` / `deviation` / `query` | 1 / event | counts/rates of those events |

## Traps
- **Subjects are the rate denominator; events are the numerator.** "% subjects with an AE" needs
  `COUNT(DISTINCT subject_id)` on the event side, not `COUNT(*)` of events. The surfaces keep
  subject counts and event counts in separate scalar subqueries to avoid fan-out.
- **One subject has many AEs/visits/queries** — joining subject↔AE and counting subjects multiplies
  by AE count. Use DISTINCT or pre-aggregate.
- **Enrolled vs screened** — most rate denominators are *enrolled* (`enrollment_date IS NOT NULL`),
  except screen-fail (denominator = screened). Pick deliberately (`notes/enrollment.md`).
- **Data-cut, not wall clock** — ages/durations (query aging, enrollment months) anchor on
  `analysis_end_date`. A stale cut date distorts every duration.
- **Never split by `arm`** in a blinded trial (`notes/governance-blinding-pii.md`).

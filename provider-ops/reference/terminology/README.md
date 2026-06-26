# reference/terminology — public classification seeds

Seeds that turn raw operational attributes into analyzable concepts. The `.tql` dimensions/filters
join to them. **Only free / public classification ships here**; licensed clinical content
(see `../../LICENSING.md`) is structural-only.

## Two ways to use these seeds
**Path 1 — Federated join in Ana (recommended; ZERO warehouse writes).** Ana loads the CSV into its
Python sandbox and joins it to a read-only warehouse pull in-memory. Default
(`../../ontology/notes/terminology-join-pattern.md`).
**Path 2 — Materialize in the warehouse (optional).** Only for BI tools; needs write access.
`load_terminology.py` is the loader.

| Seed | What | Source (free) | Key columns |
|---|---|---|---|
| `terminology.ms_drg` | DRG → description, MDC, relative weight, GMLOS | CMS MS-DRG (public, abbreviated seed) | drg_code, description, mdc, weight, geometric_mean_los |
| `terminology.service_line` | specialty/department → service-line rollup | public convention (override per system) | key, service_line, description |
| `terminology.discharge_disposition` | UB-04 disposition → grouping | NUBC/UB-04 dispositions (public) | disposition, grouping, description |

> The `ms_drg` seed here is a **small illustrative slice** of the full CMS MS-DRG table (~760 DRGs,
> released annually). Hydrate the complete, current fiscal-year table from the CMS public file before
> trusting CMI against published benchmarks — pin the fiscal year (the weights re-base each year).

## Licensed — source from the customer's feed (DO NOT bundle)
- **Full clinical groupers / coded content** beyond public DRG/disposition (e.g. CPT, SNOMED) are
  licensed; model them structurally and hydrate from the customer's licensed feed. See `../../LICENSING.md`.

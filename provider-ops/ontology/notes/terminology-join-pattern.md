# Terminology join pattern — federated, zero warehouse writes

**Status:** Adopted · **Default for all classification seeds**

The public seeds (`reference/terminology/*.csv` — `ms_drg`, `service_line`, `discharge_disposition`)
are **not** written to the customer's warehouse. Ana loads the CSV into its Python sandbox and joins
it to a read-only warehouse pull in memory. Nothing is created or loaded in the customer's database.

```
warehouse (read-only)  ─pull→  Ana Python sandbox  ←load─  repo CSV seed
                                      │
                                      join in pandas → grouped result
```

**Why:** EHR/clinical connectors (Epic Clarity/Caboodle, Oracle Health/Cerner, MEDITECH) and
revenue-cycle/ADT extracts are typically read-only, and health systems do not want analytics
artifacts written into the clinical book of record. Federation keeps it pristine and the grouping
logic versioned in git — and keeps PHI out of the seed entirely (the seeds are public classification
only).

## What each seed adds (the rollups, not the facts)
| Seed (`schema.tql` backing) | Join | Adds |
|---|---|---|
| `drg_ref` (`terminology.ms_drg`) | `drg.drg_code = e.drg_code` | `description`, `mdc`, `weight` (relative weight), `geometric_mean_los` (GMLOS) — DRG context for CMI and LOS benchmarking (`notes/case-mix-index.md`, `notes/los-definition.md`) |
| `service_line_ref` (`terminology.service_line`) | `sl.key = d.service_line` | the curated `service_line` rollup + `description` — the department/specialty → service-line bridge (`notes/service-line.md`) |
| `disposition_ref` (`terminology.discharge_disposition`) | `dr.disposition = e.discharge_disposition` | `grouping` (Home / Post-acute / Transfer / AMA / Mortality / LWBS / Hospice) — UB-04 disposition rollup |

**Note on the default surfaces:** the shipped surfaces filter on attributes **on the fact**
(`encounter.encounter_type`, `encounter.discharge_disposition`, `department.service_line`,
`encounter.drg_weight`, `charge.payer_type`), so they run with **zero terminology dependency**. The
seeds add the *rollups* — the DRG description/MDC/GMLOS, the service-line grouping, the disposition
grouping — which you join federated only when a question needs them. Mirrors the real-estate, payer,
and insurance starters' seed-free path.

## When to materialize instead (Path 2)
Only if the customer wants a seed as a real table for BI tools — run the loader
(`reference/terminology/load_terminology.py`) with write access. Default stays federated.

## The MS-DRG seed is a slice — hydrate before benchmarking
The bundled `ms_drg.csv` is a small illustrative slice (~14 rows) of the full CMS MS-DRG table
(~760 DRGs, released annually). The `weight` and `geometric_mean_los` columns **re-base every fiscal
year**. Before trusting CMI or LOS-vs-GMLOS against published benchmarks, hydrate the complete,
current-fiscal-year table from the CMS public file and **pin the fiscal year**
(`notes/case-mix-index.md`).

## Licensed clinical content is NOT a seed
Full clinical groupers and coded content beyond public DRG/disposition (CPT, SNOMED, ICD groupers,
APR-DRG weights) are vendor-licensed — modeled **structurally** (e.g. `encounter.drg_code` /
`drg_weight` can be fed from the customer's licensed grouper output) but never bundled
(`reference/terminology/README.md`, `LICENSING.md`).

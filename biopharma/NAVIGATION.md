# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against `databases/<schema>/`; verify HCP identity (`notes/identity-resolution.md`).
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **Name the Rx metric** (TRx/NRx/NBRx) and the market basket for share (`notes/rx-metrics.md`).
   **Revenue = net** (gross shown alongside) (`notes/gross-to-net.md`).
4. **Mind the grain** — Rx (prescriber×product×month), sales (product×territory×month), calls
   (events); don't join row-to-row (`notes/grain.md`). Licensed Rx is restated — pin the vintage.
5. **Governance.** Small-cell suppression (< `min_cell_size`); identifiers are join-keys-only;
   prescriber-level Rx, samples, HCP spend are persona-gated (`notes/governance-hcp-pii.md`).
6. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Prescription volume (TRx/NRx/NBRx)** | `queries/rx_volume.tql` · `notes/rx-metrics.md` |
| **Market share** | `queries/market_share.tql` · `notes/rx-metrics.md` |
| **High-value prescriber coverage / deciles** | `queries/decile_coverage.tql` · `notes/targeting.md` |
| **Sales / revenue** | `queries/sales_revenue.tql` · `notes/gross-to-net.md` |
| **Gross-to-net / rebates / net price** | `queries/gross_to_net.tql` · `notes/gross-to-net.md` |
| **Field reach & frequency** | `queries/reach_frequency.tql` · `notes/targeting.md` |
| **Call effectiveness / Rx per call** | `queries/rx_per_call.tql` · `notes/targeting.md` |
| **Sampling efficiency** | `queries/sample_to_script.tql` · `notes/targeting.md` |
| **Payer / formulary access** | `queries/formulary_access.tql` |
| **Product / molecule / therapeutic-area rollups** | `dimensions/product.tql` · `reference/terminology/` |
| **HCP specialty / decile / targeting tier** | `dimensions/hcp.tql` · `notes/governance-hcp-pii.md` |
| **Counting prescribers / NPI vs vendor id** | `relations/hcp.tql` · `notes/identity-resolution.md` |
| **What a term means (TRx vs NBRx, gross vs net…)** | `notes/glossary.md` |
| **Why an Rx/sales number looks off / doubled / restated** | `notes/grain.md` |
| **Setting up against a new warehouse / renaming tables** | `MIGRATION.md` · `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which systems are licensed vs public** | `LICENSING.md` · `notes/coding-tuple.md` |
| **Where a definition came from / cite a source** | `SOURCES.md` · `STANDARDS.md` |
| **How context is organized (org / persona / personal)** | `ana.md` |

## Repo map
```
ana.md                      context routing: org / persona / personal layers (read first)
config/org_context.md       agent instructions, per-deployment CONFIG, governance
SOURCES.md                  citation index — every standard/seed with URL
STANDARDS.md                data-model alignment (NDC/RxNorm/ATC/IDMP/OMOP) + sibling convergence
MIGRATION.md                re-point the starter at a new warehouse (+ field lessons)
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns
  dimensions/               grouping expressions (product, hcp, geography, time)
  filters/                  reusable predicates (compare + product/hcp)
  queries/                  governed query surfaces (the metrics)
  notes/                    decision records, glossary, rx-metrics/gtn/targeting/grain/identity
reference/terminology/      public classification seeds (therapeutic area, ATC, specialty, NDC)
databases/commercial_core/  the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · dry-run prompt · golden-query fixtures
```

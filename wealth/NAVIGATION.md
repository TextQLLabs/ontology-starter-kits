# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the user's intent on the
left; open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   column names against `databases/<schema>/`; verify joins/identity (`notes/identity-resolution.md`).
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **Positions are a snapshot** — filter to one `as_of_date` before summing market_value
   (`notes/grain.md`). `account_value` is a series for trends/returns.
4. **Return = time-weighted by default**; money-weighted is separate and named
   (`notes/return-definition.md`). Name the benchmark + as-of date.
5. **Governance.** Small-cell suppression (< `min_cell_size`), identifiers are join-keys-only, MNPI
   / position-level detail gated by persona (`notes/governance-mnpi-pii.md`).
6. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files

| If the user asks about… | Open |
|---|---|
| **AUM / assets under management** | `queries/aum.tql` · `notes/aum-definition.md` |
| **Net flows / net new money** | `queries/net_flows.tql` · `notes/aum-definition.md` |
| **Performance / return** | `queries/time_weighted_return.tql` · `notes/return-definition.md` |
| **Benchmark-relative / active return / alpha** | `queries/benchmark_relative_return.tql` · `notes/return-definition.md` |
| **Asset allocation / sector exposure** | `queries/asset_allocation.tql` · `dimensions/asset_class.tql` · `dimensions/sector.tql` |
| **Concentration / single-name risk** | `queries/concentration_risk.tql` · `notes/concentration-definition.md` |
| **Advisor / PM book of business** | `queries/advisor_book.tql` |
| **Fees / effective fee rate** | `queries/effective_fee_rate.tql` · `notes/fee-definition.md` |
| **Client / account attrition** | `queries/client_attrition.tql` |
| **What a security is / how to identify it** | `notes/coding-tuple.md` · `relations/security.tql` · `reference/terminology/` |
| **Clients / households / multi-custodian counting** | `relations/client.tql` · `notes/identity-resolution.md` |
| **What a business term means (AUM vs AUA, TWR vs MWR…)** | `notes/glossary.md` |
| **Why an AUM/allocation number looks doubled** | `notes/grain.md` |
| **Setting up against a new warehouse / renaming tables** | `MIGRATION.md` · `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which systems are licensed vs public** | `LICENSING.md` · `notes/coding-tuple.md` |
| **Where a definition came from / cite a source** | `SOURCES.md` · `STANDARDS.md` |
| **How context is organized (org / persona / personal)** | `ana.md` |

## Repo map
```
ana.md                      context routing: org / persona / personal layers (read first)
config/org_context.md       agent instructions, per-deployment CONFIG, governance
SOURCES.md                  citation index — every standard/seed with URL + version
STANDARDS.md                data-model alignment (FIBO/ISO 20022/OpenFIGI/GICS) + siblings
MIGRATION.md                re-point the starter at a new warehouse (+ field lessons)
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns
  dimensions/               grouping expressions (asset class, sector, time, client)
  filters/                  reusable predicates (compare + security)
  queries/                  governed query surfaces (the metrics)
  notes/                    decision records, glossary, grain/identity/coding/governance
reference/terminology/      public classification seeds (asset class, GICS structure, FIGI)
databases/custody_core/     the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · dry-run prompt · golden-query fixtures
```

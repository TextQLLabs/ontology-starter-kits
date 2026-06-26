# NAVIGATION — read this first

Routing table for Ana. **Start here before answering any question.** Find the intent on the left;
open the files on the right; never guess classifications or metric definitions — they're here.

## Operating rules (always)
1. **Discovery first.** On a new connector, pull `information_schema` before writing SQL. Confirm
   columns against `databases/<schema>/`; verify identity (`notes/identity-resolution.md`).
2. **Physical names live ONLY in `ontology/schema.tql`.** Surfaces reference `${logical}` backings.
3. **Ratios use EARNED premium + INCURRED losses, default accident-year** — name the basis
   (`notes/loss-ratio-definition.md`). Incurred = case-incurred, not ultimate (no IBNR in raw claims).
4. **Know the grain** — policy vs coverage (many per policy) vs claim vs transaction; don't fan-out
   counts (`notes/grain.md`).
5. **Governance.** Small-cell suppression (< `min_cell_size`); identifiers are join-keys-only;
   fair-pricing + medical-claim + reserve detail are persona-gated (`notes/governance-pii.md`).
6. **Prefer a governed `.tql` surface over raw SQL.** Render → inspect → execute.

## Intent → files
| If the user asks about… | Open |
|---|---|
| **Premium / top line** | `queries/earned_premium.tql` · `notes/premium-definition.md` |
| **Loss ratio** | `queries/loss_ratio.tql` · `notes/loss-ratio-definition.md` |
| **Combined ratio / underwriting profit** | `queries/combined_ratio.tql` · `notes/loss-ratio-definition.md` |
| **Claim frequency** | `queries/claim_frequency.tql` · `notes/frequency-severity.md` |
| **Claim severity / average claim size** | `queries/claim_severity.tql` · `notes/frequency-severity.md` |
| **Reserves / incurred / IBNR** | `queries/reserve_position.tql` · `notes/reserve-definition.md` |
| **Retention / renewals / persistency** | `queries/retention_rate.tql` |
| **New business** | `queries/new_business_premium.tql` |
| **Policies in force / book size** | `queries/policies_in_force.tql` |
| **Line of business rollups** | `dimensions/line_of_business.tql` · `reference/terminology/` |
| **Peril / cause of loss / catastrophe** | `dimensions/peril.tql` · `notes/coding-tuple.md` |
| **Multi-policy insureds / counting insureds** | `relations/policyholder.tql` · `notes/identity-resolution.md` |
| **What a business term means (written vs earned, incurred vs paid…)** | `notes/glossary.md` |
| **Why a policy/premium count looks doubled** | `notes/grain.md` |
| **Setting up against a new warehouse / renaming tables** | `MIGRATION.md` · `ontology/schema.tql` · `validation/validate_tql.py` |
| **Which systems are licensed vs public** | `LICENSING.md` · `notes/coding-tuple.md` |
| **Where a definition came from / cite a source** | `SOURCES.md` · `STANDARDS.md` |
| **How context is organized (org / persona / personal)** | `ana.md` |

## Repo map
```
ana.md                      context routing: org / persona / personal layers (read first)
config/org_context.md       agent instructions, per-deployment CONFIG, governance
SOURCES.md                  citation index — every standard/seed with URL + version
STANDARDS.md                data-model alignment (ACORD / NAIC / FIBO) + sibling convergence
MIGRATION.md                re-point the starter at a new warehouse (+ field lessons)
ontology/
  schema.tql                THE physical mapping layer — the only file naming real tables
  relations/                per-source modules: logical backing + key columns
  dimensions/               grouping expressions (line of business, peril, geography, time)
  filters/                  reusable predicates (compare + policy/claim)
  queries/                  governed query surfaces (the metrics)
  notes/                    decision records, glossary, grain/identity/coding/governance
reference/terminology/      public classification seeds (NAIC lines, peril taxonomy)
databases/policy_core/      the REFERENCE model's docs — copy the shape for yours
validation/                 validate_tql.py · dry-run prompt · golden-query fixtures
```
